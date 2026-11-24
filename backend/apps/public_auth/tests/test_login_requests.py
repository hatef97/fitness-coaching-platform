import io
import uuid

import pytest
from django.core.management import call_command

from apps.accounts.models import User
from .test_requests import private_request_configuration
from tests.test_security import gateway_client
from apps.accounts.services import create_phone_demo_account
from .phone_helpers import canonical_test_phone, transient_code


def login_request(phone, client=None, **values):
    client = client or gateway_client()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    return client.post("/api/v1/auth/login/request/", {"phone": phone, **values}, content_type="application/json", HTTP_X_CSRFTOKEN=token)


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_eligible_public_user_receives_real_transient_demo_code_without_new_identity(role):
    from apps.public_auth.models import OTPChallenge
    phone = canonical_test_phone()
    user = create_phone_demo_account(phone, role)
    client = gateway_client()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = client.post("/api/v1/auth/login/request/", {"phone": phone}, content_type="application/json", HTTP_X_CSRFTOKEN=token)
    assert response.status_code == 202
    challenge = OTPChallenge.objects.get(pk=response.json()["challenge_id"])
    assert challenge.purpose == "LOGIN"
    assert challenge.subject_user_id == user.pk
    assert challenge.selected_category is None
    transient_code(response)
    assert challenge.channel == "PHONE_DEMO" and challenge.email is None
    assert challenge.delivery_status == "SUPPRESSED" and challenge.mail_payload_ciphertext is None
    assert User.objects.count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize("state", ["athlete", "coach", "missing", "administrator", "inactive_athlete", "inactive_coach"])
def test_login_account_state_matrix_is_generic_and_binds_only_eligible_public_subjects(state):
    import secrets
    from apps.public_auth.models import OTPChallenge
    phone = canonical_test_phone()
    if state == "administrator":
        User.objects.create_user(f"admin-{uuid.uuid4().hex}@example.test", account_category="ADMINISTRATOR",
            is_staff=True, password=secrets.token_urlsafe(32))
    elif state != "missing":
        user = create_phone_demo_account(phone, "COACH" if "coach" in state else "ATHLETE")
        if state.startswith("inactive"): User.objects.filter(pk=user.pk).update(is_active=False)
    response = login_request(phone)
    assert response.status_code == 202
    assert response.json()["message"] == "اگر درخواست واجد شرایط باشد، می‌توانید مرحلهٔ تأیید را ادامه دهید."
    transient_code(response)
    assert set(response.json()) == {"message", "challenge_id", "expires_in", "demo_mode", "demo_otp", "resend_after"}
    challenge = OTPChallenge.objects.get(pk=response.json()["challenge_id"])
    eligible = state in {"athlete", "coach"}
    assert challenge.eligible is eligible
    assert (challenge.subject_user_id is not None) is eligible
    call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    challenge.refresh_from_db()
    assert challenge.delivery_status == "SUPPRESSED"
    assert challenge.mail_payload_ciphertext is None
    assert User.objects.count() == (0 if state == "missing" else 1)


@pytest.mark.django_db
def test_login_rejects_role_override_and_requires_csrf():
    phone = canonical_test_phone()
    assert login_request(phone, role="ADMINISTRATOR").status_code == 400
    assert gateway_client().post("/api/v1/auth/login/request/", {"phone": phone}, content_type="application/json").status_code == 403


@pytest.mark.django_db
def test_registration_and_login_have_distinct_bound_purposes_and_cooldowns():
    from apps.public_auth.models import OTPChallenge
    from .test_requests import request_code
    phone = canonical_test_phone()
    user = create_phone_demo_account(phone, "COACH")
    registration = request_code(phone=phone, role="ATHLETE")
    login = login_request("0" + phone[3:])
    assert registration.status_code == login.status_code == 202
    registration_state = OTPChallenge.objects.get(pk=registration.json()["challenge_id"])
    login_state = OTPChallenge.objects.get(pk=login.json()["challenge_id"])
    assert registration_state.purpose == "REGISTRATION" and not registration_state.eligible
    assert registration_state.selected_category == "ATHLETE"
    assert login_state.purpose == "LOGIN" and login_state.eligible
    assert login_state.subject_user_id == user.pk
    assert login_state.selected_category is None
    assert login_request(phone).status_code == 429


@pytest.mark.django_db
def test_mapped_ipv4_and_ipv4_gateway_representations_share_one_real_limiter_subject(settings):
    # This is a trusted-gateway normalization fixture, not evidence of distinct
    # network peers. The separate Docker gateway probes establish that boundary.
    from dataclasses import replace
    settings.PHONE_DEMO = replace(settings.PHONE_DEMO, request_limits=replace(settings.PHONE_DEMO.request_limits, ip_15m=4))
    for index in range(4):
        address = "::ffff:127.0.0.1" if index % 2 else "127.0.0.1"
        client = gateway_client()
        client.defaults["HTTP_X_FCP_CLIENT_IP"] = address
        assert login_request(canonical_test_phone(), client=client).status_code == 202
    client = gateway_client()
    client.defaults["HTTP_X_FCP_CLIENT_IP"] = "::ffff:7f00:1"
    assert login_request(canonical_test_phone(), client=client).status_code == 429

import pytest
from django.test import Client

from config.phone_demo import PhoneDemo
from apps.accounts.models import User, AthleteProfile, CoachProfile
from apps.public_auth.models import OTPChallenge, PublicSession
from .test_registration_verification import private_verification_configuration


PHONE = "+989000000001"


@pytest.fixture(autouse=True)
def phone_context(private_verification_configuration, settings):
    settings.PHONE_DEMO = PhoneDemo(True, frozenset({PHONE, "+989000000002"}))


def browser():
    client = Client(enforce_csrf_checks=True, HTTP_HOST="localhost:8080",
        HTTP_X_FCP_CLIENT_IP="127.0.0.1", HTTP_X_FORWARDED_PROTO="http")
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    return client, csrf


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_real_allowlisted_phone_registration_is_atomic_and_not_phone_ownership(role):
    client, csrf = browser()
    accepted = client.post("/api/v1/auth/registration/request/", {"phone": "09000000001", "role": role},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert accepted.status_code == 202
    assert not User.objects.exists()
    body = accepted.json()
    code = body.get("demo_otp")
    valid_code = isinstance(code, str) and len(code) == 8 and code.isascii() and code.isdecimal()
    assert valid_code, "A real transient demo challenge code is required"
    challenge = OTPChallenge.objects.get(pk=body["challenge_id"])
    assert challenge.channel == "PHONE_DEMO" and challenge.phone == PHONE
    assert challenge.mail_payload_ciphertext is None and challenge.delivery_status == "SUPPRESSED"
    protected_code = len(challenge.code_digest) == 64 and challenge.code_digest != code
    assert protected_code, "Only a protected digest may be stored"
    issued = client.post("/api/v1/auth/session/registration/verify/",
        {"challenge_id": str(challenge.pk), "code": code}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert issued.status_code == 201
    user = User.objects.get(phone=PHONE)
    assert user.email is None and user.email_verified_at is None and user.phone_verified_at is None
    assert user.identity_kind == "PHONE_DEMO" and user.demo_otp_confirmed_at is not None
    assert user.account_category == role and not user.has_usable_password()
    assert AthleteProfile.objects.filter(user=user).exists() is (role == "ATHLETE")
    assert CoachProfile.objects.filter(user=user).exists() is (role == "COACH")
    assert PublicSession.objects.filter(user=user).count() == 1
    account = issued.json()["account"]
    assert account["phone"] == PHONE and account["phone_verified"] is False
    assert account["verification_method"] == "DEMO_OTP" and account["email"] is None
    assert issued.cookies["fcp_refresh"]["path"] == "/api/v1/auth/session/"
    assert issued.cookies["fcp_refresh"]["httponly"]
    assert "demo_otp" not in issued.json()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    replay = client.post("/api/v1/auth/session/registration/verify/",
        {"challenge_id": str(challenge.pk), "code": code}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert replay.status_code == 400 and User.objects.count() == 1


@pytest.mark.django_db
def test_nonallowlisted_phone_is_a_generic_decoy_without_code_disclosure_or_account():
    client, csrf = browser()
    response = client.post("/api/v1/auth/registration/request/", {"phone": "+989000000099", "role": "ATHLETE"},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert response.status_code == 202 and response.json().get("demo_otp") is None
    assert not OTPChallenge.objects.get(pk=response.json()["challenge_id"]).eligible
    assert not User.objects.exists() and not PublicSession.objects.exists()


@pytest.mark.django_db
def test_phone_request_without_csrf_or_enabled_demo_cannot_create_or_disclose(settings):
    client, csrf = browser()
    payload = {"phone": PHONE, "role": "ATHLETE"}
    assert client.post("/api/v1/auth/registration/request/", payload, content_type="application/json").status_code == 403
    assert not OTPChallenge.objects.exists()
    settings.PHONE_DEMO = PhoneDemo()
    response = client.post("/api/v1/auth/registration/request/", payload,
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert response.status_code == 503 and response.json().get("demo_otp") is None
    assert not OTPChallenge.objects.exists()


@pytest.mark.django_db
def test_disabled_demo_verification_is_unavailable_without_consuming_a_challenge(settings):
    client, csrf = browser()
    response = client.post("/api/v1/auth/registration/request/", {"phone": PHONE, "role": "ATHLETE"},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    pending = response.json()
    settings.PHONE_DEMO = PhoneDemo()
    issued = client.post("/api/v1/auth/session/registration/verify/",
        {"challenge_id": pending["challenge_id"], "code": pending["demo_otp"]},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert issued.status_code == 503
    assert not User.objects.exists() and not PublicSession.objects.exists()
    assert OTPChallenge.objects.get(pk=pending["challenge_id"]).consumed_at is None


def test_request_result_representation_omits_sensitive_disclosed_code():
    import uuid
    from apps.public_auth.otp import RequestAccepted
    result = RequestAccepted(uuid.uuid4(), demo_otp="private-representation-test")
    if "demo_otp" in repr(result):
        raise AssertionError("Request result representation must omit the disclosed code field")

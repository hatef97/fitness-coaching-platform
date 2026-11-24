import uuid
import secrets
import io
import json
from urllib.request import urlopen
from urllib.parse import urlencode
from cryptography.fernet import Fernet
from django.core.management import call_command
from freezegun import freeze_time

import pytest

from apps.accounts.models import User
from tests.test_security import gateway_client
from config.phone_demo import PhoneDemo
from .phone_helpers import allow_phone, transient_code
from .legacy_mail_helpers import legacy_mail_challenge


@pytest.fixture(autouse=True)
def private_request_configuration(tmp_path, monkeypatch, settings):
    settings.FCP_LIMITER_PREFIX = f"test:p1004:{uuid.uuid4().hex}"
    settings.PHONE_DEMO = PhoneDemo(True, frozenset())
    settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    for variable, value in [("LIMITER_PEPPER_FILE", secrets.token_bytes(64)),
                            ("OTP_PEPPER_FILE", secrets.token_bytes(64)),
                            ("OTP_MAIL_KEY_FILE", Fernet.generate_key())]:
        path = tmp_path / variable.lower()
        path.write_bytes(value)
        monkeypatch.setenv(variable, str(path))


@pytest.mark.django_db
def test_registration_request_returns_generic_acceptance_without_creating_a_user():
    client = gateway_client()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = client.post("/api/v1/auth/registration/request/", {
        "phone": allow_phone(), "role": "ATHLETE",
    }, content_type="application/json", HTTP_X_CSRFTOKEN=token)
    assert response.status_code == 202
    assert set(response.json()) == {"message", "challenge_id", "expires_in", "demo_mode", "demo_otp", "resend_after"}
    assert response.json()["expires_in"] == 300
    assert User.objects.count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_real_demo_challenge_for_both_roles_never_enters_email_outbox(role):
    from apps.public_auth.models import OTPChallenge
    response = request_code(role=role)
    assert response.status_code == 202
    transient_code(response)
    challenge = OTPChallenge.objects.get(pk=response.json()["challenge_id"])
    assert challenge.selected_category == role and challenge.channel == "PHONE_DEMO"
    assert challenge.email is None and challenge.mail_payload_ciphertext is None
    call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    challenge.refresh_from_db()
    assert challenge.delivery_status == "SUPPRESSED" and challenge.delivery_attempts == 0
    assert User.objects.count() == 0


def request_code(client=None, **values):
    client = client or gateway_client()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    data = {"phone": allow_phone(), "role": "ATHLETE", **values}
    return client.post("/api/v1/auth/registration/request/", data, content_type="application/json", HTTP_X_CSRFTOKEN=token)


@pytest.mark.django_db
@pytest.mark.parametrize("state", ["missing", "athlete", "coach", "administrator", "inactive"])
def test_account_state_changes_only_internal_eligibility_and_never_public_response(state):
    from apps.public_auth.models import OTPChallenge
    phone = allow_phone()
    if state == "administrator":
        User.objects.create_user(f"admin-{uuid.uuid4().hex}@example.test", account_category="ADMINISTRATOR",
            is_staff=True, password=secrets.token_urlsafe(32))
    elif state != "missing":
        from apps.accounts.services import create_phone_demo_account
        user = create_phone_demo_account(phone, "COACH" if state == "coach" else "ATHLETE")
        if state == "inactive": User.objects.filter(pk=user.pk).update(is_active=False)
    before = User.objects.count()
    response = request_code(phone=phone)
    assert response.status_code == 202
    assert set(response.json()) == {"challenge_id", "message", "expires_in", "demo_mode", "demo_otp", "resend_after"}
    assert response.json()["message"] == "اگر درخواست واجد شرایط باشد، می‌توانید مرحلهٔ تأیید را ادامه دهید."
    transient_code(response)  # Eligible and ineligible allowlisted states have the same code shape.
    challenge = OTPChallenge.objects.get(pk=response.json()["challenge_id"])
    assert challenge.eligible is (state in {"missing", "administrator"})
    assert User.objects.count() == before
    call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    challenge.refresh_from_db()
    assert challenge.delivery_status == "SUPPRESSED"
    assert challenge.mail_payload_ciphertext is None


@pytest.mark.django_db
@pytest.mark.parametrize("values", [
    {"phone": "0912 3456789"}, {"phone": "+98912345678\n"},
    {"phone": "0912\x01345678"}, {"phone": "bad"}, {"email": "old@example.test"},
    {"role": "ADMINISTRATOR"}, {"role": ["ATHLETE", "COACH"]}, {"is_staff": True},
])
def test_invalid_registration_inputs_leave_no_pending_or_persistent_identity(values):
    from apps.public_auth.models import OTPChallenge
    response = request_code(**values)
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_FAILED"
    assert response.json()["request_id"]
    assert OTPChallenge.objects.count() == 0
    assert User.objects.count() == 0


@pytest.mark.django_db
def test_request_canonicalizes_phone_and_rejects_resend_inside_real_redis_cooldown():
    from apps.public_auth.models import OTPChallenge
    allow_phone("+989000000001")
    response = request_code(phone=" ۰۹۰۰۰۰۰۰۰۰۱ ", role="COACH")
    assert response.status_code == 202
    challenge = OTPChallenge.objects.get(pk=response.json()["challenge_id"])
    assert challenge.phone == "+989000000001" and challenge.email is None
    assert challenge.selected_category == "COACH"
    assert (challenge.expires_at - challenge.created_at).total_seconds() == 300
    assert request_code(phone="+989000000001", role="ATHLETE").status_code == 429
    challenge.refresh_from_db()
    assert challenge.selected_category == "COACH"
    assert OTPChallenge.objects.count() == 1


@pytest.mark.django_db
def test_registration_requires_csrf_and_enforces_small_json_body():
    from apps.public_auth.models import OTPChallenge
    client = gateway_client()
    assert client.post("/api/v1/auth/registration/request/", {}, content_type="application/json").status_code == 403
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert client.post("/api/v1/auth/registration/request/", {"padding": "a" * 16384}, content_type="application/json", HTTP_X_CSRFTOKEN=token).status_code == 413
    assert OTPChallenge.objects.count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize("dependency", ["redis", "pepper", "limiter_pepper", "database"])
def test_required_dependency_failure_denies_request_uniformly(dependency, settings, monkeypatch):
    from django.db import connection, DatabaseError
    from contextlib import nullcontext
    if dependency == "redis":
        settings.REDIS_URL = "redis://127.0.0.1:1/0"
    if dependency == "pepper":
        monkeypatch.delenv("OTP_PEPPER_FILE")
    if dependency == "limiter_pepper":
        monkeypatch.delenv("LIMITER_PEPPER_FILE")
    def fail_database(execute, sql, params, many, context):
        raise DatabaseError("Synthetic unavailable storage")
    with connection.execute_wrapper(fail_database) if dependency == "database" else nullcontext():
        response = request_code()
    assert response.status_code == 503
    assert response.json()["code"] == "SERVICE_UNAVAILABLE"
    assert "Synthetic" not in response.content.decode()


@pytest.mark.django_db
def test_expired_outbox_erases_payload_and_never_delivers():
    from apps.public_auth.models import OTPChallenge
    with freeze_time("2026-11-22 10:00:00") as clock:
        challenge = legacy_mail_challenge()
        clock.tick(300)
        call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    challenge.refresh_from_db()
    assert challenge.delivery_status == "EXPIRED"
    assert challenge.mail_payload_ciphertext is None
    assert challenge.delivery_attempts == 0


@pytest.mark.django_db
def test_legacy_email_worker_failure_is_bounded(settings):
    from apps.public_auth.models import OTPChallenge
    settings.EMAIL_HOST = "127.0.0.1"
    settings.EMAIL_PORT = 1
    with freeze_time("2026-11-22 11:00:00") as clock:
        challenge = legacy_mail_challenge()
        for delay in [0, 15, 60]:
            clock.tick(delay)
            call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    challenge.refresh_from_db()
    assert challenge.delivery_status == "FAILED"
    assert challenge.delivery_attempts == 3
    assert challenge.mail_payload_ciphertext is None


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_preserved_historical_email_outbox_delivers_both_roles_and_erases_ciphertext(role):
    challenge = legacy_mail_challenge(role)
    assert challenge.channel == "EMAIL" and challenge.selected_category == role
    call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    with urlopen("http://mailpit_test:8025/api/v1/search?" + urlencode({"query": "to:" + challenge.email}), timeout=5) as received:
        messages = json.load(received)
    assert len(messages["messages"]) == 1
    challenge.refresh_from_db()
    assert challenge.delivery_status == "SENT" and challenge.mail_payload_ciphertext is None
    assert User.objects.count() == 0


@pytest.mark.django_db
def test_phone_request_does_not_depend_on_smtp_or_legacy_mail_key(settings, monkeypatch):
    settings.EMAIL_HOST, settings.EMAIL_PORT = "127.0.0.1", 1
    monkeypatch.delenv("OTP_MAIL_KEY_FILE")
    accepted = request_code()
    assert accepted.status_code == 202
    transient_code(accepted)


@pytest.mark.django_db
def test_legacy_leading_zero_code_is_only_in_real_mail_and_not_persisted_plaintext(monkeypatch):
    import re
    from apps.public_auth.models import OTPChallenge
    # Randomness is a system boundary; no universal test/demo OTP is in production.
    monkeypatch.setattr("apps.public_auth.otp.secrets.randbelow", lambda maximum: 1)
    challenge = legacy_mail_challenge()
    secret_hidden = "00000001" not in challenge.code_digest and "00000001" not in challenge.mail_payload_ciphertext
    assert secret_hidden
    call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    with urlopen("http://mailpit_test:8025/api/v1/search?" + urlencode({"query": "to:" + challenge.email}), timeout=5) as received:
        message_id = json.load(received)["messages"][0]["ID"]
    with urlopen("http://mailpit_test:8025/api/v1/message/" + message_id, timeout=5) as received:
        text = json.load(received)["Text"]
    correct_code_received = bool(re.search(r"(?<![0-9])00000001(?![0-9])", text))
    assert correct_code_received


@pytest.mark.django_db(transaction=True)
def test_concurrent_workers_do_not_claim_one_message_twice():
    from apps.public_auth.delivery import deliver_one
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import close_old_connections, connections
    legacy_mail_challenge()
    barrier = Barrier(2, timeout=10)
    def send():
        close_old_connections()
        try:
            barrier.wait()
            return deliver_one()
        finally:
            connections["default"].close()
    with ThreadPoolExecutor(max_workers=2) as executor:
        attempts = [executor.submit(send) for _ in range(2)]
        assert sorted(attempt.result(timeout=20) for attempt in attempts) == ["idle", "sent"]


@pytest.mark.django_db
def test_successful_resend_after_real_cooldown_preserves_original_role_and_invalidates_old_challenge(settings):
    import time
    from apps.public_auth.models import OTPChallenge
    phone = allow_phone()
    first = request_code(phone=phone, role="ATHLETE")
    assert first.status_code == 202
    # Real Redis time governs this boundary; no fake limiter or demo bypass.
    for _ in range(settings.PHONE_DEMO.request_limits.cooldown + 1):
        time.sleep(1)
    second = request_code(phone=phone, role="COACH")
    assert second.status_code == 202
    old = OTPChallenge.objects.get(pk=first.json()["challenge_id"])
    new = OTPChallenge.objects.get(pk=second.json()["challenge_id"])
    assert old.selected_category == "ATHLETE"
    assert old.invalidated_at is not None
    assert old.mail_payload_ciphertext is None
    assert new.selected_category == "COACH"
    assert new.invalidated_at is None
    assert User.objects.count() == 0

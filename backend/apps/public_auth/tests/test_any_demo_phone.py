import pytest

from config.phone_demo import PhoneDemo
from apps.accounts.models import User
from apps.public_auth.models import PublicSession
from tests.test_security import gateway_client
from .test_registration_verification import private_verification_configuration


@pytest.mark.django_db
@pytest.mark.parametrize("phone", ["09009999901", "+989009999901", "۰۹۰۰۹۹۹۹۹۰۱", "+۹۸۹۰۰۹۹۹۹۹۰۱"])
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_number_outside_old_samples_requires_entered_otp_before_registration(settings, phone, role):
    settings.PHONE_DEMO = PhoneDemo(True)
    client = gateway_client()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = client.post("/api/v1/auth/registration/request/", {"phone": phone, "role": role},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert response.status_code == 202
    body = response.json()
    code = body.get("demo_otp")
    valid_code = isinstance(code, str) and len(code) == 8 and code.isascii() and code.isdecimal()
    assert valid_code, "A real transient demo code must be disclosed for every valid demo phone; value omitted"
    assert not User.objects.exists() and not PublicSession.objects.exists()
    assert client.get("/api/v1/me/").status_code == 401
    verify = "/api/v1/auth/session/registration/verify/"
    blank = client.post(verify, {"challenge_id": body["challenge_id"], "code": ""},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert blank.status_code == 400 and not User.objects.exists() and not PublicSession.objects.exists()
    issued = client.post(verify, {"challenge_id": body["challenge_id"], "code": code},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert issued.status_code == 201
    assert User.objects.get().phone == "+989009999901"
    assert User.objects.get().phone_verified_at is None
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    replay = client.post(verify, {"challenge_id": body["challenge_id"], "code": code},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert replay.status_code == 400 and User.objects.count() == PublicSession.objects.count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_existing_demo_user_outside_old_samples_requires_entered_otp_for_login(settings, role):
    from apps.accounts.services import create_phone_demo_account
    settings.PHONE_DEMO = PhoneDemo(True)
    user = create_phone_demo_account("+989009999902", role)
    client = gateway_client()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    accepted = client.post("/api/v1/auth/login/request/", {"phone": "۰۹۰۰۹۹۹۹۹۰۲"},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert accepted.status_code == 202 and not PublicSession.objects.exists()
    assert client.get("/api/v1/me/").status_code == 401
    code = accepted.json().get("demo_otp")
    valid_code = isinstance(code, str) and len(code) == 8 and code.isascii() and code.isdecimal()
    assert valid_code, "Real demo code required; value omitted"
    verify = "/api/v1/auth/session/login/verify/"
    for submitted in ["", str((int(code[0]) + 1) % 10) + code[1:]]:
        response = client.post(verify, {"challenge_id": accepted.json()["challenge_id"], "code": submitted},
            content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
        assert response.status_code == 400 and not PublicSession.objects.exists()
    response = client.post(verify, {"challenge_id": accepted.json()["challenge_id"], "code": code},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert response.status_code == 200 and User.objects.count() == 1
    assert response.json()["account"]["id"] == str(user.pk)
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    replay = client.post(verify, {"challenge_id": accepted.json()["challenge_id"], "code": code},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert replay.status_code == 400 and PublicSession.objects.count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize("phone", ["0912 3456789", "0912345678", "+441234567890", "02123456789", "invalid", "۰۹۱۲۳۴۵۶۷۸۹\n"])
@pytest.mark.parametrize("purpose", ["registration", "login"])
def test_invalid_numbers_never_receive_demo_codes_or_pending_challenges(phone, purpose):
    from apps.public_auth.models import OTPChallenge
    client = gateway_client()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    body = {"phone": phone, **({"role": "ATHLETE"} if purpose == "registration" else {})}
    response = client.post(f"/api/v1/auth/{purpose}/request/", body,
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert response.status_code == 400 and "demo_otp" not in response.json()
    assert not OTPChallenge.objects.exists() and not User.objects.exists() and not PublicSession.objects.exists()

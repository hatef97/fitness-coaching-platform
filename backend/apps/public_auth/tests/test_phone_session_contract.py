"""Real phone/session authorization regressions; credential values never logged."""
from datetime import timedelta

import pytest
from django.conf import settings
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.services import create_public_account
from apps.public_auth.models import OTPChallenge, PublicSession
from apps.public_auth.sessions import create_session
from config.phone_demo import PhoneDemo
from .test_phone_registration import browser, phone_context, private_verification_configuration


FIRST = "+989000000001"
SECOND = "+989000000002"


def request_code(client, phone, purpose="registration"):
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    data = {"phone": phone}
    if purpose == "registration":
        data["role"] = "ATHLETE"
    response = client.post(f"/api/v1/auth/{purpose}/request/", data,
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert response.status_code == 202
    return csrf, response.json()


def verify_code(client, csrf, pending, purpose="registration", code=None):
    return client.post(f"/api/v1/auth/session/{purpose}/verify/",
        {"challenge_id": pending["challenge_id"], "code": pending["demo_otp"] if code is None else code},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)


def authorized(client, response):
    return client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + response.json()["access_token"])


@pytest.mark.django_db(transaction=True)
def test_phone_replacement_revokes_old_access_refresh_and_stale_cookie_without_affecting_independent_session():
    original, _ = browser()
    csrf, pending = request_code(original, FIRST)
    first = verify_code(original, csrf, pending)
    assert first.status_code == 201
    old_refresh = first.cookies["fcp_refresh"].value
    independent, _ = browser()
    csrf, pending = request_code(independent, FIRST, "login")
    peer = verify_code(independent, csrf, pending, "login")
    assert peer.status_code == 200
    csrf, replacement = request_code(original, SECOND)
    wrong = "00000000" if replacement["demo_otp"] != "00000000" else "11111111"
    assert verify_code(original, csrf, replacement, code=wrong).status_code == 400
    assert authorized(original, first).status_code == 200
    changed = verify_code(original, csrf, replacement)
    assert changed.status_code == 201
    assert authorized(original, first).status_code == 401
    assert authorized(independent, peer).status_code == 200
    assert authorized(original, changed).status_code == 200
    original.cookies["fcp_refresh"] = old_refresh
    csrf = original.get("/api/v1/auth/csrf/").json()["csrfToken"]
    denied = original.post("/api/v1/auth/session/refresh/", {}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert denied.status_code == 401 and "fcp_refresh" not in denied.cookies
    csrf, late = request_code(original, SECOND, "login")
    sessions = PublicSession.objects.count()
    rejected = verify_code(original, csrf, late, "login")
    assert rejected.status_code == 400 and "fcp_refresh" not in rejected.cookies
    assert OTPChallenge.objects.get(pk=late["challenge_id"]).consumed_at is None
    assert PublicSession.objects.count() == sessions
    assert authorized(original, changed).status_code == 200
    assert authorized(independent, peer).status_code == 200


@pytest.mark.django_db(transaction=True)
def test_phone_attempt_exhaustion_and_expiry_preserve_the_existing_session():
    client, _ = browser()
    csrf, pending = request_code(client, FIRST)
    existing = verify_code(client, csrf, pending)
    assert existing.status_code == 201
    csrf, login = request_code(client, FIRST, "login")
    wrong = "00000000" if login["demo_otp"] != "00000000" else "11111111"
    for attempt in range(1, 6):
        assert verify_code(client, csrf, login, "login", wrong).status_code == 400
        assert OTPChallenge.objects.get(pk=login["challenge_id"]).failed_attempts == attempt
    assert verify_code(client, csrf, login, "login").status_code == 400
    assert authorized(client, existing).status_code == 200
    csrf, expired = request_code(client, SECOND)
    now = timezone.now()
    OTPChallenge.objects.filter(pk=expired["challenge_id"]).update(
        created_at=now - timedelta(minutes=6), expires_at=now - timedelta(seconds=1))
    assert verify_code(client, csrf, expired).status_code == 400
    assert not User.objects.filter(phone=SECOND).exists()
    assert authorized(client, existing).status_code == 200


@pytest.mark.django_db(transaction=True)
def test_disabled_deployed_policy_rejects_valid_demo_access_and_refresh_but_keeps_valid_legacy_session():
    client, _ = browser()
    csrf, pending = request_code(client, FIRST)
    issued = verify_code(client, csrf, pending)
    assert issued.status_code == 201
    legacy = create_public_account("preserved-legacy@example.test", "ATHLETE")
    legacy_session = create_session(legacy)
    settings.PHONE_DEMO = PhoneDemo()
    assert authorized(client, issued).status_code == 401
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert client.post("/api/v1/auth/session/refresh/", {}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf).status_code == 401
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + legacy_session.access_token).status_code == 200
    assert not PublicSession.objects.get(pk=legacy_session.session.pk).revoked_at

"""Returning phone-demo authentication through real registration and public APIs."""

import pytest

from apps.public_auth.tests.test_registration_verification import (
    private_verification_configuration, issue_registration, verify,
)
from tests.test_security import gateway_client
from .phone_helpers import canonical_test_phone, transient_code


def issue_login(phone, client=None):
    client = client or gateway_client()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    phone = canonical_test_phone(phone)
    response = client.post("/api/v1/auth/login/request/", {"phone": phone},
                           content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert response.status_code == 202
    return client, csrf, {"challenge_id": response.json()["challenge_id"], "code": transient_code(response)}


def login(client, csrf, payload, **changes):
    return client.post("/api/v1/auth/session/login/verify/", {**payload, **changes},
                       content_type="application/json", HTTP_X_CSRFTOKEN=csrf)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_fresh_browser_login_preserves_registered_identity_and_updated_profile(role):
    original, csrf, registration = issue_registration(role)
    registered = verify(original, csrf, registration)
    assert registered.status_code == 201
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + registered.json()["access_token"]}
    csrf = original.get("/api/v1/auth/csrf/").json()["csrfToken"]
    updated = original.patch("/api/v1/me/profile/", {"display_name": "Returning athlete"},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **bearer)
    assert updated.status_code == 200
    fresh, csrf, payload = issue_login(registration["phone"])
    result = login(fresh, csrf, payload)
    assert result.status_code == 200
    assert result.json()["account"] == updated.json()
    new_bearer = {"HTTP_AUTHORIZATION": "Bearer " + result.json()["access_token"]}
    assert fresh.get(f"/api/v1/dashboards/{role.lower()}/", **new_bearer).status_code == 200
    assert original.get("/api/v1/me/", **bearer).status_code == 200
    assert result.cookies["fcp_refresh"]["path"] == "/api/v1/auth/session/"
    assert result.cookies["fcp_refresh"]["httponly"]
    assert result.cookies["fcp_refresh"]["samesite"] == "Strict"


@pytest.mark.django_db(transaction=True)
def test_login_replaces_only_browser_session_and_rejects_its_old_credentials():
    from django.db import transaction
    from apps.public_auth.sessions import lock_refresh_session, refresh_session_active
    original, csrf, registration = issue_registration()
    old = verify(original, csrf, registration)
    fresh, csrf, pending = issue_login(registration["phone"])
    independent = login(fresh, csrf, pending)
    # Each phone/purpose has a real cooldown. A distinct registered identity
    # supplies the replacement without clearing or bypassing that limiter.
    other, csrf, other_registration = issue_registration("COACH")
    assert verify(other, csrf, other_registration).status_code == 201
    original, csrf, replacement = issue_login(other_registration["phone"], original)
    wrong = "00000000" if replacement["code"] != "00000000" else "11111111"
    assert login(original, csrf, replacement, code=wrong).status_code == 400
    assert original.post("/api/v1/auth/session/login/verify/", replacement, content_type="application/json").status_code == 403
    old_bearer = {"HTTP_AUTHORIZATION": "Bearer " + old.json()["access_token"]}
    assert original.get("/api/v1/me/", **old_bearer).status_code == 200
    result = login(original, csrf, replacement)
    assert result.status_code == 200
    assert original.get("/api/v1/me/", **old_bearer).status_code == 401
    assert fresh.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + independent.json()["access_token"]).status_code == 200
    with transaction.atomic():
        assert not refresh_session_active(lock_refresh_session(old.cookies["fcp_refresh"].value))
        assert refresh_session_active(lock_refresh_session(independent.cookies["fcp_refresh"].value))
    # Late Set-Cookie from the original response never revives that session.
    original.cookies["fcp_refresh"] = old.cookies["fcp_refresh"].value
    assert original.get("/api/v1/me/", **old_bearer).status_code == 401


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_incomplete_login_remains_restricted_and_code_is_single_use(role):
    original, csrf, registration = issue_registration(role)
    assert verify(original, csrf, registration).status_code == 201
    client, csrf, pending = issue_login(registration["phone"])
    result = login(client, csrf, pending)
    assert result.status_code == 200 and result.json()["account"]["profile_complete"] is False
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + result.json()["access_token"]}
    assert client.get("/api/v1/me/", **bearer).status_code == 200
    assert client.get(f"/api/v1/dashboards/{role.lower()}/", **bearer).json()["code"] == "PROFILE_INCOMPLETE"
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert login(client, csrf, pending).status_code == 400
    assert client.get("/api/v1/me/", **bearer).status_code == 200


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("state", ["inactive", "missing-profile", "deleted", "changed-phone", "administrator"])
def test_login_rechecks_bound_current_account_after_challenge_issuance(state):
    import secrets
    from django.contrib.auth.hashers import make_password
    from apps.accounts.models import User, AthleteProfile
    from apps.public_auth.models import PublicSession
    original, csrf, registration = issue_registration()
    assert verify(original, csrf, registration).status_code == 201
    client, csrf, pending = issue_login(registration["phone"])
    user = User.objects.get(phone=registration["phone"])
    if state == "inactive":
        User.objects.filter(pk=user.pk).update(is_active=False)
    elif state == "missing-profile":
        AthleteProfile.objects.filter(user=user).delete()
    elif state == "deleted":
        user.delete()  # Guarded disposable test database only.
    elif state == "changed-phone":
        User.objects.filter(pk=user.pk).update(phone=canonical_test_phone())
    else:
        AthleteProfile.objects.filter(user=user).delete()
        User.objects.filter(pk=user.pk).update(account_category="ADMINISTRATOR", is_staff=True,
                                               identity_kind="EMAIL", phone=None, demo_otp_confirmed_at=None,
                                               email=f"converted-{user.pk}@example.test",
                                               password=make_password(secrets.token_urlsafe(32)))
    before = PublicSession.objects.count()
    denied = login(client, csrf, pending)
    assert denied.status_code == 400 and denied.json()["code"] == "OTP_INVALID_OR_EXPIRED"
    assert "fcp_refresh" not in denied.cookies
    assert PublicSession.objects.count() == before


@pytest.mark.django_db(transaction=True)
def test_wrong_purpose_context_expiry_and_exhausted_codes_never_authenticate():
    from datetime import timedelta
    from django.utils import timezone
    from apps.public_auth.models import OTPChallenge
    original, csrf, registration = issue_registration()
    assert login(original, csrf, {k: registration[k] for k in ["challenge_id", "code"]}).status_code == 400
    assert verify(original, csrf, registration).status_code == 201
    client, csrf, pending = issue_login(registration["phone"])
    assert verify(client, csrf, pending).status_code == 400
    assert login(client, csrf, pending, challenge_id=registration["challenge_id"]).status_code == 400
    wrong = "00000000" if pending["code"] != "00000000" else "11111111"
    for attempt in range(1, 6):
        assert login(client, csrf, pending, code=wrong).status_code == 400
        assert OTPChallenge.objects.get(pk=pending["challenge_id"]).failed_attempts == attempt
    assert login(client, csrf, pending).status_code == 400
    _, _, another = issue_registration("COACH")
    assert verify(original, original.get("/api/v1/auth/csrf/").json()["csrfToken"], another).status_code == 201
    fresh, proof, expiring = issue_login(another["phone"])
    OTPChallenge.objects.filter(pk=expiring["challenge_id"]).update(
        created_at=timezone.now()-timedelta(minutes=6), expires_at=timezone.now()-timedelta(seconds=1))
    assert login(fresh, proof, expiring).status_code == 400


@pytest.mark.django_db(transaction=True)
def test_malformed_login_verifications_share_the_ip_ceiling():
    client = gateway_client()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    for _ in range(30):
        assert client.post("/api/v1/auth/session/login/verify/", "{", content_type="application/json", HTTP_X_CSRFTOKEN=csrf).status_code == 400
    assert login(client, csrf, {}).status_code == 429


@pytest.mark.django_db(transaction=True)
def test_concurrent_same_login_challenge_has_one_session_winner():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.public_auth.models import PublicSession
    original, csrf, registration = issue_registration()
    assert verify(original, csrf, registration).status_code == 201
    _, _, pending = issue_login(registration["phone"])
    barrier = Barrier(2)
    def attempt():
        peer = gateway_client()
        proof = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
        try:
            barrier.wait(timeout=15)
            return login(peer, proof, pending).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: attempt(), range(2)))
    assert sorted(results) == [200, 400]
    assert PublicSession.objects.count() == 2


@pytest.mark.django_db(transaction=True)
def test_postgresql_session_failure_preserves_prior_session_and_unconsumed_code():
    from django.db import connection
    from apps.public_auth.models import OTPChallenge
    original, csrf, registration = issue_registration()
    registered = verify(original, csrf, registration)
    client, csrf, pending = issue_login(registration["phone"], original)
    assert connection.settings_dict["NAME"] == "test_fcp_identity"
    with connection.cursor() as cursor:
        cursor.execute("CREATE FUNCTION p1008_reject() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'controlled session failure'; END $$")
        cursor.execute("CREATE TRIGGER p1008_reject BEFORE INSERT ON public_auth_publicsession FOR EACH ROW EXECUTE FUNCTION p1008_reject()")
    try:
        result = login(client, csrf, pending)
        assert result.status_code == 503 and "fcp_refresh" not in result.cookies
        assert OTPChallenge.objects.get(pk=pending["challenge_id"]).consumed_at is None
        assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + registered.json()["access_token"]).status_code == 200
    finally:
        with connection.cursor() as cursor:
            cursor.execute("DROP TRIGGER p1008_reject ON public_auth_publicsession")
            cursor.execute("DROP FUNCTION p1008_reject()")
    assert login(client, csrf, pending).status_code == 200


@pytest.mark.django_db(transaction=True)
def test_two_login_challenges_sharing_one_browser_cookie_have_one_replacement():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.public_auth.models import OTPChallenge, PublicSession
    original, csrf, registration = issue_registration()
    old = verify(original, csrf, registration)
    other, proof, other_registration = issue_registration("COACH")
    assert verify(other, proof, other_registration).status_code == 201
    pending = [issue_login(registration["phone"])[2], issue_login(other_registration["phone"])[2]]
    barrier = Barrier(2)
    def attempt(payload):
        peer = gateway_client()
        token = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
        peer.cookies["fcp_refresh"] = old.cookies["fcp_refresh"].value
        try:
            barrier.wait(timeout=15)
            return login(peer, token, payload).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, pending))
    assert sorted(results) == [200, 400]
    assert PublicSession.objects.count() == 3
    loser = pending[results.index(400)]
    assert OTPChallenge.objects.get(pk=loser["challenge_id"]).consumed_at is None
    peer = gateway_client()
    proof = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
    peer.cookies["fcp_refresh"] = old.cookies["fcp_refresh"].value
    assert login(peer, proof, loser).status_code == 400
    assert OTPChallenge.objects.get(pk=loser["challenge_id"]).consumed_at is None
    # An independent context may still use the unconsumed valid challenge.
    peer.cookies.pop("fcp_refresh")
    assert login(peer, proof, loser).status_code == 200


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("state", ["missing", "inactive", "administrator"])
def test_decoy_login_verification_is_generic_without_account_or_session_creation(state):
    import secrets
    import uuid
    from django.utils import timezone
    from apps.accounts.models import User
    from apps.public_auth.models import PublicSession
    phone = canonical_test_phone()
    if state != "missing":
        admin = state == "administrator"
        if admin:
            User.objects.create_user(f"decoy-{uuid.uuid4().hex}@example.test", account_category="ADMINISTRATOR",
                is_staff=True, password=secrets.token_urlsafe(32))
        else:
            from apps.accounts.services import create_phone_demo_account
            user = create_phone_demo_account(phone, "ATHLETE")
            User.objects.filter(pk=user.pk).update(is_active=False)
    peer = gateway_client()
    csrf = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
    requested = peer.post("/api/v1/auth/login/request/", {"phone": phone}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert requested.status_code == 202
    denied = login(peer, csrf, {"challenge_id": requested.json()["challenge_id"], "code": transient_code(requested)})
    assert denied.status_code == 400 and denied.json()["code"] == "OTP_INVALID_OR_EXPIRED"
    assert "fcp_refresh" not in denied.cookies and PublicSession.objects.count() == 0
    assert User.objects.count() == (0 if state == "missing" else 1)


@pytest.mark.django_db(transaction=True)
def test_login_rejects_client_identity_overrides_and_cross_origin_then_accepts_persian_digits():
    original, csrf, registration = issue_registration("COACH")
    assert verify(original, csrf, registration).status_code == 201
    peer, proof, pending = issue_login(registration["phone"])
    for field in ["role", "email", "phone", "user_id", "is_staff"]:
        assert login(peer, proof, pending, **{field: "ADMINISTRATOR"}).status_code == 400
    assert peer.post("/api/v1/auth/session/login/verify/", pending, content_type="application/json",
        HTTP_X_CSRFTOKEN=proof, HTTP_ORIGIN="https://attacker.example").status_code == 403
    assert peer.post("/api/v1/auth/login/verify/", pending, content_type="application/json", HTTP_X_CSRFTOKEN=proof).status_code == 404
    persian = pending["code"].translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
    assert login(peer, proof, pending, code=persian).status_code == 200


@pytest.mark.django_db(transaction=True)
def test_local_demo_https_login_preserves_secure_cookie_contract(settings):
    original, csrf, registration = issue_registration()
    assert verify(original, csrf, registration).status_code == 201
    peer, _, pending = issue_login(registration["phone"])
    settings.CSRF_COOKIE_SECURE = True
    settings.PUBLIC_REFRESH_COOKIE_NAME = "__Secure-fcp_refresh"
    settings.CSRF_TRUSTED_ORIGINS = ["https://localhost:8080"]
    bootstrap = peer.get("/api/v1/auth/csrf/", HTTP_X_FORWARDED_PROTO="https")
    result = peer.post("/api/v1/auth/session/login/verify/", pending, content_type="application/json",
        HTTP_X_CSRFTOKEN=bootstrap.json()["csrfToken"], HTTP_X_FORWARDED_PROTO="https",
        HTTP_ORIGIN="https://localhost:8080")
    assert result.status_code == 200
    cookie = result.cookies["__Secure-fcp_refresh"]
    assert cookie["secure"] and cookie["httponly"] and cookie["samesite"] == "Strict"
    assert cookie["path"] == "/api/v1/auth/session/" and cookie["domain"] == ""
    assert "fcp_refresh" not in result.cookies
    assert "no-store" in result["Cache-Control"]
    assert bootstrap.cookies["fcp_csrf"]["secure"] and bootstrap.cookies["fcp_csrf"]["httponly"]
    assert set(result.json()) == {"access_token", "token_type", "expires_in", "account"}

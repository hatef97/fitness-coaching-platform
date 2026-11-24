"""Cookie-only restoration through the supported session API."""
import pytest

from apps.public_auth.tests.test_registration_verification import (
    private_verification_configuration, issue_registration, verify,
)
from tests.test_security import gateway_client
from freezegun import freeze_time
from datetime import timedelta
from django.utils import timezone
import jwt


def refresh(client, csrf):
    return client.post("/api/v1/auth/session/refresh/", {}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_cookie_restores_same_account_without_rotation_or_expiry_extension(role):
    from apps.public_auth.models import PublicSession
    original, csrf, pending = issue_registration(role)
    created = verify(original, csrf, pending)
    assert created.status_code == 201
    before = PublicSession.objects.values().get()
    csrf = original.get("/api/v1/auth/csrf/").json()["csrfToken"]
    updated = original.patch("/api/v1/me/profile/", {"display_name": "Returning profile"},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf,
        HTTP_AUTHORIZATION="Bearer " + created.json()["access_token"])
    assert updated.status_code == 200
    reloaded = gateway_client()
    reloaded.cookies["fcp_refresh"] = created.cookies["fcp_refresh"].value
    csrf = reloaded.get("/api/v1/auth/csrf/").json()["csrfToken"]
    restored = refresh(reloaded, csrf)
    assert restored.status_code == 200
    assert set(restored.json()) == {"access_token", "token_type", "expires_in"}
    assert restored.json()["token_type"] == "Bearer" and restored.json()["expires_in"] == 300
    assert "fcp_refresh" not in restored.cookies
    assert "no-store" in restored["Cache-Control"]
    assert PublicSession.objects.values().get() == before
    me = reloaded.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + restored.json()["access_token"])
    assert me.status_code == 200 and me.json() == updated.json()


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("state", ["missing", "malformed", "unknown", "expired", "revoked", "inactive", "missing-profile", "admin"])
def test_invalid_cookie_or_current_identity_never_restores(state):
    from apps.accounts.models import User, AthleteProfile
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    registered = verify(client, csrf, pending)
    session = PublicSession.objects.get()
    user = User.objects.get(pk=session.user_id)
    if state == "missing": del client.cookies["fcp_refresh"]
    elif state == "malformed": client.cookies["fcp_refresh"] = "invalid"
    elif state == "unknown": client.cookies["fcp_refresh"] = "A" * 43
    elif state == "expired":
        # Preserve the database's ordered lifetime constraint.
        PublicSession.objects.filter(pk=session.pk).update(created_at=timezone.now()-timedelta(days=2), expires_at=timezone.now()-timedelta(days=1))
    elif state == "revoked": PublicSession.objects.filter(pk=session.pk).update(revoked_at=timezone.now())
    elif state == "inactive": User.objects.filter(pk=user.pk).update(is_active=False)
    elif state == "missing-profile": AthleteProfile.objects.filter(user=user).delete()
    elif state == "admin":
        from django.contrib.auth.hashers import make_password
        import secrets
        User.objects.filter(pk=user.pk).update(account_category="ADMINISTRATOR", is_staff=True,
            identity_kind="EMAIL", phone=None, demo_otp_confirmed_at=None,
            email=f"converted-{user.pk}@example.test",
            password=make_password(secrets.token_urlsafe(32)))
    before = list(PublicSession.objects.values())
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = refresh(client, csrf)
    assert response.status_code == 401 and response.json()["code"] == "SESSION_INVALID"
    assert "access_token" not in response.json() and "fcp_refresh" not in response.cookies
    assert list(PublicSession.objects.values()) == before


@pytest.mark.django_db(transaction=True)
def test_refresh_caps_jwt_at_absolute_expiry_without_sliding_or_rotation():
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    assert verify(client, csrf, pending).status_code == 201
    before = PublicSession.objects.values().get()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    with freeze_time(before["expires_at"] - timedelta(seconds=19)):
        first, second = refresh(client, csrf), refresh(client, csrf)
        assert first.status_code == second.status_code == 200
        assert first.json()["expires_in"] == second.json()["expires_in"] == 19
        claims = jwt.decode(first.json()["access_token"], options={"verify_signature": False})
        assert claims["exp"] == int(before["expires_at"].timestamp())
        assert claims["exp"] - claims["iat"] == 19
        assert "fcp_refresh" not in first.cookies and "fcp_refresh" not in second.cookies
    with freeze_time(before["expires_at"]):
        assert refresh(client, csrf).status_code == 401
    assert PublicSession.objects.values().get() == before


@pytest.mark.django_db(transaction=True)
def test_refresh_requires_csrf_cookie_proof_and_rejects_client_token_fields():
    client, csrf, pending = issue_registration()
    created = verify(client, csrf, pending)
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert client.post("/api/v1/auth/session/refresh/", {}, content_type="application/json").json()["code"] == "CSRF_FAILED"
    assert client.post("/api/v1/auth/session/refresh/", {}, content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf, HTTP_ORIGIN="https://untrusted.example").status_code == 403
    for field in ["refresh_token", "access_token", "session_id"]:
        response = client.post("/api/v1/auth/session/refresh/", {field: "untrusted"},
            content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
        assert response.status_code == 400
    fresh = gateway_client()
    csrf = fresh.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = fresh.post("/api/v1/auth/session/refresh/", {}, content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf, HTTP_AUTHORIZATION="Bearer " + created.json()["access_token"])
    assert response.status_code == 401 and response.json()["code"] == "SESSION_INVALID"


@pytest.mark.django_db(transaction=True)
def test_refresh_storage_and_key_failure_fail_closed(monkeypatch):
    from django.db import connection
    from django.db.utils import OperationalError
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    assert verify(client, csrf, pending).status_code == 201
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    before = PublicSession.objects.values().get()
    def unavailable(execute, sql, params, many, context):
        raise OperationalError("controlled database outage")
    with connection.execute_wrapper(unavailable):
        response = refresh(client, csrf)
    assert response.status_code == 503 and response.json()["code"] == "SERVICE_UNAVAILABLE"
    monkeypatch.setenv("PUBLIC_JWT_KEY_FILE", "/absent-test-only-key")
    response = refresh(client, csrf)
    assert response.status_code == 503 and response.json()["code"] == "SERVICE_UNAVAILABLE"
    assert "access_token" not in response.json() and "fcp_refresh" not in response.cookies
    assert PublicSession.objects.values().get() == before


@pytest.mark.django_db(transaction=True)
def test_d18_replacement_rejects_old_refresh_and_preserves_independent_session():
    from apps.public_auth.tests.test_login_verification import issue_login, login
    original, csrf, pending = issue_registration()
    old = verify(original, csrf, pending)
    independent, csrf, challenge = issue_login(pending["phone"])
    independent_auth = login(independent, csrf, challenge)
    _, _, other = issue_registration("COACH")
    csrf = original.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert verify(original, csrf, other).status_code == 201
    original.cookies["fcp_refresh"] = old.cookies["fcp_refresh"].value
    csrf = original.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert refresh(original, csrf).status_code == 401
    assert original.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + old.json()["access_token"]).status_code == 401
    csrf = independent.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert refresh(independent, csrf).status_code == 200
    assert independent.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + independent_auth.json()["access_token"]).status_code == 200


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("refresh_first", [True, False])
def test_refresh_and_replacement_serialize_on_same_postgresql_row(refresh_first):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from django.db import close_old_connections, transaction
    from apps.public_auth.models import PublicSession
    original, csrf, pending = issue_registration()
    old = verify(original, csrf, pending)
    old_cookie = old.cookies["fcp_refresh"].value
    _, _, replacement = issue_registration("COACH")
    session = PublicSession.objects.get()
    original_expiry = session.expires_at
    csrf = original.get("/api/v1/auth/csrf/").json()["csrfToken"]
    entered = Event()
    def operation(is_refresh):
        close_old_connections()
        try:
            client = gateway_client()
            client.cookies["fcp_refresh"] = old_cookie
            proof = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
            entered.set()
            response = refresh(client, proof) if is_refresh else verify(client, proof, replacement)
            return response.status_code, response.json().get("access_token"), "fcp_refresh" in response.cookies
        finally: close_old_connections()
    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            PublicSession.objects.select_for_update().get(pk=session.pk)
            future = pool.submit(operation, not refresh_first)
            assert entered.wait(5)
            # Hold the shared row while the competing HTTP operation starts.
            response = refresh(original, csrf) if refresh_first else verify(original, csrf, replacement)
            first = response.status_code, response.json().get("access_token"), "fcp_refresh" in response.cookies
        second = future.result(timeout=15)
    assert first[0] == (200 if refresh_first else 201)
    assert second[0] == (201 if refresh_first else 401)
    if refresh_first:
        assert first[2] is False
        # A response minted before replacement can arrive late. PostgreSQL
        # denies it after replacement regardless of its unexpired JWT.
        assert original.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + first[1]).status_code == 401
    session.refresh_from_db()
    assert session.revoked_at is not None
    assert session.expires_at == original_expiry

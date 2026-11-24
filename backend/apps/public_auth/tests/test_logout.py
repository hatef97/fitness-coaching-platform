"""Current-session revocation through CSRF-protected HTTP with real PostgreSQL."""
import pytest

from apps.public_auth.tests.test_registration_verification import (
    private_verification_configuration, issue_registration, verify,
)
from apps.public_auth.tests.test_login_verification import issue_login, login
from apps.public_auth.tests.test_refresh import refresh
from tests.test_security import gateway_client


def logout(client, csrf, bearer=None, body=None):
    headers = {"HTTP_X_CSRFTOKEN": csrf}
    if bearer is not None: headers["HTTP_AUTHORIZATION"] = "Bearer " + bearer
    return client.post("/api/v1/auth/session/logout/", body or {}, content_type="application/json", **headers)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("proof", ["cookie", "bearer", "both"])
def test_current_logout_revokes_access_and_refresh_preserves_independent_and_is_idempotent(proof):
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    auth = verify(client, csrf, pending)
    independent, csrf, challenge = issue_login(pending["phone"])
    other = login(independent, csrf, challenge)
    old_cookie = auth.cookies["fcp_refresh"].value
    old_access = auth.json()["access_token"]
    before = list(PublicSession.objects.order_by("id").values())
    if proof == "bearer": del client.cookies["fcp_refresh"]
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = logout(client, csrf, old_access if proof != "cookie" else None)
    assert response.status_code == 204 and response.content == b""
    cleared = response.cookies["fcp_refresh"]
    assert cleared["path"] == "/api/v1/auth/session/" and cleared["max-age"] == 0
    assert cleared["httponly"] and cleared["samesite"] == "Strict" and not cleared["domain"]
    assert "no-store" in response["Cache-Control"]
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + old_access).status_code == 401
    client.cookies["fcp_refresh"] = old_cookie
    assert refresh(client, csrf).status_code == 401
    after = list(PublicSession.objects.order_by("id").values())
    assert len(before) == len(after) == 2
    assert sum(s["revoked_at"] is not None for s in after) == 1
    for original, current in zip(before, after):
        assert {k:v for k,v in original.items() if k != "revoked_at"} == {k:v for k,v in current.items() if k != "revoked_at"}
    assert logout(client, csrf).status_code == 204
    assert list(PublicSession.objects.order_by("id").values()) == after
    csrf = independent.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert refresh(independent, csrf).status_code == 200
    assert independent.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + other.json()["access_token"]).status_code == 200


@pytest.mark.django_db(transaction=True)
def test_conflicting_known_proofs_preserve_both_sessions_without_cookie_deletion():
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    own = verify(client, csrf, pending)
    other, csrf, challenge = issue_login(pending["phone"])
    other_auth = login(other, csrf, challenge)
    before = list(PublicSession.objects.order_by("id").values())
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = logout(client, csrf, other_auth.json()["access_token"])
    assert response.status_code == 403 and response.json()["code"] == "SESSION_PROOF_CONFLICT"
    assert "fcp_refresh" not in response.cookies
    assert list(PublicSession.objects.order_by("id").values()) == before
    for account, credential in [(client, own), (other, other_auth)]:
        assert account.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + credential.json()["access_token"]).status_code == 200


@pytest.mark.django_db(transaction=True)
def test_logout_rejects_csrf_origin_and_client_session_identity_without_side_effects():
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    auth = verify(client, csrf, pending)
    before = PublicSession.objects.values().get()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = client.post("/api/v1/auth/session/logout/", {}, content_type="application/json")
    assert response.status_code == 403 and response.json()["code"] == "CSRF_FAILED"
    assert client.post("/api/v1/auth/session/logout/", {}, content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf, HTTP_ORIGIN="https://attacker.example").status_code == 403
    for field in ["session_id", "user_id", "refresh_token", "access_token"]:
        assert logout(client, csrf, body={field: str(before["id"])}).status_code == 400
    assert PublicSession.objects.values().get() == before
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + auth.json()["access_token"]).status_code == 200


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("proof", ["missing", "bad-cookie", "unknown-cookie", "bad-signature", "wrong-type", "expired-access"])
def test_invalid_logout_proof_never_revokes_or_clears_cookie(proof):
    from datetime import timedelta
    from django.utils import timezone
    from freezegun import freeze_time
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    auth = verify(client, csrf, pending)
    before = PublicSession.objects.values().get()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    bearer = None
    if proof == "missing": del client.cookies["fcp_refresh"]
    elif proof == "bad-cookie": client.cookies["fcp_refresh"] = "invalid"
    elif proof == "unknown-cookie": client.cookies["fcp_refresh"] = "A" * 43
    elif proof == "bad-signature":
        token = auth.json()["access_token"]
        bearer = ("A" if token[0] != "A" else "B") + token[1:]
    elif proof == "wrong-type": bearer = "not-a-token"
    elif proof == "expired-access": bearer = auth.json()["access_token"]
    with freeze_time(timezone.now() + timedelta(minutes=6) if proof == "expired-access" else timezone.now()):
        response = logout(client, csrf, bearer)
    assert response.status_code == 401
    assert "fcp_refresh" not in response.cookies
    assert PublicSession.objects.values().get() == before


@pytest.mark.django_db(transaction=True)
def test_ended_session_bearer_is_idempotent_but_still_cannot_authorize_account_reads():
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    auth = verify(client, csrf, pending)
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    bearer = auth.json()["access_token"]
    assert logout(client, csrf, bearer).status_code == 204
    before = PublicSession.objects.values().get()
    assert logout(client, csrf, bearer).status_code == 204
    assert PublicSession.objects.values().get() == before
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + bearer).status_code == 401


@pytest.mark.django_db(transaction=True)
def test_logout_update_failure_rolls_back_and_key_failure_never_claims_success(monkeypatch):
    from django.db import connection
    from django.db.utils import OperationalError
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    auth = verify(client, csrf, pending)
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    before = PublicSession.objects.values().get()
    def cannot_write(execute, sql, params, many, context):
        if sql.startswith('UPDATE "public_auth_publicsession"'):
            raise OperationalError("controlled revocation failure")
        return execute(sql, params, many, context)
    with connection.execute_wrapper(cannot_write):
        failed = logout(client, csrf)
    assert failed.status_code == 503 and failed.json()["code"] == "SERVICE_UNAVAILABLE"
    assert "fcp_refresh" not in failed.cookies
    assert PublicSession.objects.values().get() == before
    monkeypatch.setenv("PUBLIC_JWT_KEY_FILE", "/missing-logout-test-key")
    failed = logout(client, csrf, auth.json()["access_token"])
    assert failed.status_code == 503 and "fcp_refresh" not in failed.cookies
    assert PublicSession.objects.values().get() == before


@pytest.mark.django_db(transaction=True)
def test_secure_cookie_deletion_preserves_all_security_attributes(settings):
    client, csrf, pending = issue_registration()
    auth = verify(client, csrf, pending)
    settings.CSRF_COOKIE_SECURE = True
    settings.PUBLIC_REFRESH_COOKIE_NAME = "__Secure-fcp_refresh"
    settings.CSRF_TRUSTED_ORIGINS = ["https://localhost:8080"]
    client.cookies["__Secure-fcp_refresh"] = auth.cookies["fcp_refresh"].value
    proof = client.get("/api/v1/auth/csrf/", HTTP_X_FORWARDED_PROTO="https").json()["csrfToken"]
    response = client.post("/api/v1/auth/session/logout/", {}, content_type="application/json",
        HTTP_X_CSRFTOKEN=proof, HTTP_X_FORWARDED_PROTO="https", HTTP_ORIGIN="https://localhost:8080")
    assert response.status_code == 204
    cookie = response.cookies["__Secure-fcp_refresh"]
    assert cookie["max-age"] == 0 and cookie["secure"] and cookie["httponly"]
    assert cookie["samesite"] == "Strict" and cookie["path"] == "/api/v1/auth/session/" and not cookie["domain"]


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("refresh_first", [True, False])
def test_http_refresh_and_logout_serialize_without_reviving_access(refresh_first):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from django.db import close_old_connections, transaction
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    auth = verify(client, csrf, pending)
    credential = auth.cookies["fcp_refresh"].value
    session = PublicSession.objects.get()
    original_expiry = session.expires_at
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    entered = Event()
    def competing():
        close_old_connections()
        try:
            peer = gateway_client()
            peer.cookies["fcp_refresh"] = credential
            proof = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
            entered.set()
            response = logout(peer, proof) if refresh_first else refresh(peer, proof)
            return response.status_code, response.json().get("access_token") if response.content else None
        finally: close_old_connections()
    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            PublicSession.objects.select_for_update().get(pk=session.pk)
            future = pool.submit(competing)
            assert entered.wait(5)
            first = refresh(client, csrf) if refresh_first else logout(client, csrf)
        second_status, _ = future.result(timeout=15)
    assert first.status_code == (200 if refresh_first else 204)
    assert second_status == (204 if refresh_first else 401)
    if refresh_first:
        assert "fcp_refresh" not in first.cookies
        assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + first.json()["access_token"]).status_code == 401
    session.refresh_from_db()
    assert session.revoked_at is not None and session.expires_at == original_expiry


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("mutation_first", [True, False])
def test_profile_mutation_and_http_logout_follow_approved_commit_order(mutation_first):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from django.db import close_old_connections, transaction
    from apps.public_auth.models import PublicSession
    from apps.accounts.models import User
    client, csrf, pending = issue_registration()
    auth = verify(client, csrf, pending)
    credential = auth.cookies["fcp_refresh"].value
    bearer = auth.json()["access_token"]
    session = PublicSession.objects.get()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    entered = Event()
    def mutate(target, proof):
        return target.patch("/api/v1/me/profile/", {"display_name": "Ordered mutation"},
            content_type="application/json", HTTP_X_CSRFTOKEN=proof, HTTP_AUTHORIZATION="Bearer " + bearer)
    def competing():
        close_old_connections()
        try:
            peer = gateway_client()
            peer.cookies["fcp_refresh"] = credential
            proof = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
            entered.set()
            return (logout(peer, proof) if mutation_first else mutate(peer, proof)).status_code
        finally: close_old_connections()
    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            PublicSession.objects.select_for_update().get(pk=session.pk)
            future = pool.submit(competing)
            assert entered.wait(5)
            first = mutate(client, csrf) if mutation_first else logout(client, csrf)
        second = future.result(timeout=15)
    assert first.status_code == (200 if mutation_first else 204)
    assert second == (204 if mutation_first else 401)
    assert User.objects.get(pk=session.user_id).display_name == ("Ordered mutation" if mutation_first else "")
    session.refresh_from_db()
    assert session.revoked_at is not None


@pytest.mark.django_db(transaction=True)
def test_reversed_conflicting_proofs_do_not_deadlock_or_revoke_either_session():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import close_old_connections
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    first = verify(client, csrf, pending)
    peer, csrf, challenge = issue_login(pending["phone"])
    second = login(peer, csrf, challenge)
    before = list(PublicSession.objects.order_by("id").values())
    barrier = Barrier(2)
    def attempt(cookie, token):
        close_old_connections()
        try:
            target = gateway_client()
            target.cookies["fcp_refresh"] = cookie
            proof = target.get("/api/v1/auth/csrf/").json()["csrfToken"]
            barrier.wait(timeout=5)
            return logout(target, proof, token).status_code
        finally: close_old_connections()
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(attempt, first.cookies["fcp_refresh"].value, second.json()["access_token"]),
                pool.submit(attempt, second.cookies["fcp_refresh"].value, first.json()["access_token"])]
        assert [job.result(timeout=15) for job in jobs] == [403, 403]
    assert list(PublicSession.objects.order_by("id").values()) == before

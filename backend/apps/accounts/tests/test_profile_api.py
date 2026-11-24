import pytest
from .test_display_name import CASES

from apps.public_auth.tests.test_registration_verification import (
    issue_registration, verify, private_verification_configuration,
)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_owned_name_completion_persists_and_opens_only_matching_dashboard(role):
    client, csrf, pending = issue_registration(role)
    issued = verify(client, csrf, pending)
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + issued.json()["access_token"]}
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = client.patch("/api/v1/me/profile/", {"display_name": "  Sara ورزشکار  "},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **bearer)
    assert response.status_code == 200
    assert response.json()["profile"]["display_name"] == "Sara ورزشکار"
    assert response.json()["profile_complete"] is True
    assert client.get("/api/v1/me/", **bearer).json()["profile"]["display_name"] == "Sara ورزشکار"
    correct, wrong = ("athlete", "coach") if role == "ATHLETE" else ("coach", "athlete")
    assert client.get(f"/api/v1/dashboards/{correct}/", **bearer).json() == {"account": response.json()}
    denied = client.get(f"/api/v1/dashboards/{wrong}/", **bearer)
    assert denied.status_code == 403 and denied.json()["code"] == "ROLE_FORBIDDEN"


@pytest.mark.django_db(transaction=True)
def test_http_name_validation_matches_shared_corpus_and_preserves_previous_value_on_failure():
    client, csrf, pending = issue_registration("COACH")
    issued = verify(client, csrf, pending)
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + issued.json()["access_token"]}
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    stored = ""
    for case in CASES:
        response = client.patch("/api/v1/me/profile/", {"display_name": case["input"]},
            content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **bearer)
        if case["expected"] is None:
            assert response.status_code == 400, case["case"]
        else:
            assert response.status_code == 200, case["case"]
            stored = case["expected"]
        account = client.get("/api/v1/me/", **bearer).json()
        assert account["profile"]["display_name"] == stored
        assert account["coach_verification_status"] == "UNVERIFIED"


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("extra", [
    {"id": "00000000-0000-0000-0000-000000000001"}, {"user_id": "other"},
    {"profile_id": "other"}, {"email": "other@example.test"}, {"role": "COACH"},
    {"email_verified": False}, {"profile_complete": True}, {"is_staff": True},
    {"is_superuser": True}, {"coach_verification_status": "VERIFIED"},
])
def test_profile_update_rejects_protected_owner_and_status_inputs(extra):
    client, csrf, pending = issue_registration()
    issued = verify(client, csrf, pending)
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + issued.json()["access_token"]}
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = client.patch("/api/v1/me/profile/", {"display_name": "Sara", **extra},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **bearer)
    assert response.status_code == 400
    assert client.get("/api/v1/me/", **bearer).json()["profile"]["display_name"] == ""


@pytest.mark.django_db(transaction=True)
def test_profile_requires_csrf_and_live_authority_and_missing_or_typed_name_fails():
    from tests.test_security import gateway_client
    from apps.public_auth.models import PublicSession
    from django.utils import timezone
    client, csrf, pending = issue_registration()
    issued = verify(client, csrf, pending)
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + issued.json()["access_token"]}
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert client.patch("/api/v1/me/profile/", {"display_name": "Sara"}, content_type="application/json", **bearer).status_code == 403
    peer = gateway_client()
    token = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert peer.patch("/api/v1/me/profile/", {"display_name": "Sara"}, content_type="application/json", HTTP_X_CSRFTOKEN=token).status_code == 401
    for payload in [{}, {"display_name": 42}, {"display_name": None}, {"display_name": []}]:
        assert client.patch("/api/v1/me/profile/", payload, content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **bearer).status_code == 400
    PublicSession.objects.update(revoked_at=timezone.now())
    assert client.patch("/api/v1/me/profile/", {"display_name": "Sara"}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **bearer).status_code == 401


@pytest.mark.django_db(transaction=True)
def test_actual_other_account_is_not_selected_or_mutated_and_duplicate_names_are_allowed():
    from apps.accounts.models import User
    from tests.test_security import gateway_client
    first, csrf, pending = issue_registration()
    a = verify(first, csrf, pending).json()
    second, csrf, other = issue_registration("COACH")
    b = verify(second, csrf, other).json()
    for client, issued in [(first, a), (second, b)]:
        token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
        bearer = {"HTTP_AUTHORIZATION": "Bearer " + issued["access_token"]}
        assert client.patch("/api/v1/me/profile/", {"display_name": "Same name"}, content_type="application/json", HTTP_X_CSRFTOKEN=token, **bearer).status_code == 200
    token = first.get("/api/v1/auth/csrf/").json()["csrfToken"]
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + a["access_token"]}
    assert first.patch("/api/v1/me/profile/", {"display_name": "Attacked", "id": b["account"]["id"]}, content_type="application/json", HTTP_X_CSRFTOKEN=token, **bearer).status_code == 400
    assert first.get("/api/v1/me/?id=" + b["account"]["id"], **bearer).json()["id"] == a["account"]["id"]
    assert first.get("/api/v1/users/" + b["account"]["id"] + "/", **bearer).status_code == 404
    assert User.objects.get(pk=b["account"]["id"]).display_name == "Same name"


@pytest.mark.django_db(transaction=True)
def test_waiting_profile_mutation_rechecks_session_after_revocation_commits():
    import time
    from concurrent.futures import ThreadPoolExecutor
    from django.db import transaction, connections, connection
    from django.utils import timezone
    from apps.accounts.models import User
    from apps.public_auth.models import PublicSession
    from tests.test_security import gateway_client
    client, csrf, pending = issue_registration()
    issued = verify(client, csrf, pending).json()
    def update():
        peer = gateway_client()
        token = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
        try:
            return peer.patch("/api/v1/me/profile/", {"display_name": "Should not persist"}, content_type="application/json", HTTP_X_CSRFTOKEN=token, HTTP_AUTHORIZATION="Bearer " + issued["access_token"]).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            session = PublicSession.objects.select_for_update().get()
            future = pool.submit(update)
            blocked = False
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_stat_clear_snapshot()")
                    cursor.execute("SELECT EXISTS (SELECT 1 FROM pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid() AND cardinality(pg_blocking_pids(pid))>0 AND query LIKE '%%public_auth_publicsession%%')")
                    blocked = cursor.fetchone()[0]
                if blocked:
                    break
                time.sleep(0.02)
            assert blocked, "mutation must reach the real PostgreSQL row lock"
            session.revoked_at = timezone.now()
            session.save(update_fields=["revoked_at"])
        assert future.result(timeout=15) == 401
    assert User.objects.get().display_name == ""


@pytest.mark.django_db(transaction=True)
def test_database_update_failure_is_unavailable_without_losing_the_persisted_name():
    from django.db import connection
    client, csrf, pending = issue_registration()
    issued = verify(client, csrf, pending).json()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    headers = {"HTTP_AUTHORIZATION": "Bearer " + issued["access_token"], "HTTP_X_CSRFTOKEN": token}
    assert client.patch("/api/v1/me/profile/", {"display_name": "Sara"}, content_type="application/json", **headers).status_code == 200
    assert connection.settings_dict["NAME"] == "test_fcp_identity"
    with connection.cursor() as cursor:
        cursor.execute("CREATE FUNCTION p1007_reject_update() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'controlled profile failure'; END $$")
        cursor.execute("CREATE TRIGGER p1007_reject BEFORE UPDATE ON accounts_user FOR EACH ROW EXECUTE FUNCTION p1007_reject_update()")
    try:
        response = client.patch("/api/v1/me/profile/", {"display_name": "New name"}, content_type="application/json", **headers)
        assert response.status_code == 503 and response.json()["code"] == "SERVICE_UNAVAILABLE"
        assert client.get("/api/v1/me/", HTTP_AUTHORIZATION=headers["HTTP_AUTHORIZATION"]).json()["profile"]["display_name"] == "Sara"
    finally:
        with connection.cursor() as cursor:
            cursor.execute("DROP TRIGGER p1007_reject ON accounts_user")
            cursor.execute("DROP FUNCTION p1007_reject_update()")


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("invalid_stored", ["--", "  ", "A\u202eB"])
def test_invalid_persisted_data_does_not_enable_dashboard_completion(invalid_stored):
    from apps.accounts.models import User
    client, csrf, pending = issue_registration()
    issued = verify(client, csrf, pending).json()
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + issued["access_token"]}
    User.objects.filter(pk=issued["account"]["id"]).update(display_name=invalid_stored)
    assert client.get("/api/v1/me/", **bearer).json()["profile_complete"] is False
    response = client.get("/api/v1/dashboards/athlete/", **bearer)
    assert response.status_code == 403 and response.json()["code"] == "PROFILE_INCOMPLETE"

import json
import secrets
import uuid

import pytest
from cryptography.fernet import Fernet

from apps.accounts.models import User
from apps.public_auth.models import OTPChallenge
from tests.test_security import gateway_client
from config.phone_demo import PhoneDemo
from .phone_helpers import canonical_test_phone, transient_code


@pytest.fixture(autouse=True)
def private_verification_configuration(tmp_path, monkeypatch, settings):
    settings.FCP_LIMITER_PREFIX = f"test:p1006:{uuid.uuid4().hex}"
    settings.PHONE_DEMO = PhoneDemo(True)
    settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    for variable, value in [("LIMITER_PEPPER_FILE", secrets.token_bytes(64)),
                            ("OTP_PEPPER_FILE", secrets.token_bytes(64)),
                            ("PUBLIC_JWT_KEY_FILE", secrets.token_bytes(64)),
                            ("OTP_MAIL_KEY_FILE", Fernet.generate_key())]:
        path = tmp_path / variable.lower()
        path.write_bytes(value)
        monkeypatch.setenv(variable, str(path))


def issue_registration(role="ATHLETE", phone=None):
    client = gateway_client()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    phone = canonical_test_phone(phone)
    accepted = client.post("/api/v1/auth/registration/request/", {"phone": phone, "role": role},
                           content_type="application/json", HTTP_X_CSRFTOKEN=token)
    assert accepted.status_code == 202
    return client, token, {"challenge_id": accepted.json()["challenge_id"], "phone": phone,
                           "code": transient_code(accepted)}


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_verification_atomically_creates_one_restricted_account_and_session(role):
    client, token, payload = issue_registration(role)
    response = client.post("/api/v1/auth/session/registration/verify/", {k: v for k, v in payload.items() if k != "phone"},
                           content_type="application/json", HTTP_X_CSRFTOKEN=token)
    assert response.status_code == 201
    from apps.accounts.models import AthleteProfile, CoachProfile
    from apps.public_auth.models import PublicSession
    user = User.objects.get(phone=payload["phone"])
    assert user.account_category == role and not user.has_usable_password()
    assert AthleteProfile.objects.filter(user=user).exists() is (role == "ATHLETE")
    assert CoachProfile.objects.filter(user=user).exists() is (role == "COACH")
    if role == "COACH":
        assert not CoachProfile.objects.get(user=user).credential_verified
    assert PublicSession.objects.filter(user=user).count() == 1
    assert OTPChallenge.objects.get(pk=payload["challenge_id"]).consumed_at is not None
    assert set(response.json()) == {"access_token", "token_type", "expires_in", "account"}
    assert response.json()["account"]["profile_complete"] is False
    assert "refresh" not in json.dumps(response.json()).lower()
    assert response.cookies["fcp_refresh"]["httponly"]
    assert response.cookies["fcp_refresh"]["path"] == "/api/v1/auth/session/"
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + response.json()["access_token"]}
    assert client.get("/api/v1/me/", **bearer).json()["id"] == str(user.pk)
    assert client.get("/api/v1/dashboards/athlete/", **bearer).json()["code"] == "PROFILE_INCOMPLETE"
    # Authentication rotates the CSRF secret; a stale proof cannot replay.
    assert client.post("/api/v1/auth/session/registration/verify/", {k: v for k, v in payload.items() if k != "phone"},
                       content_type="application/json", HTTP_X_CSRFTOKEN=token).status_code == 403


def verify(client, token, payload, **overrides):
    return client.post("/api/v1/auth/session/registration/verify/",
                       {"challenge_id": payload["challenge_id"], "code": payload["code"], **overrides},
                       content_type="application/json", HTTP_X_CSRFTOKEN=token)


@pytest.mark.django_db(transaction=True)
def test_browser_cookie_replacement_revokes_previous_access_and_preserves_independent_session():
    client, token, first = issue_registration()
    original = verify(client, token, first)
    assert original.status_code == 201
    from apps.public_auth.sessions import create_session
    from apps.public_auth.models import PublicSession
    independent = create_session(User.objects.get(phone=first["phone"]))
    _, _, replacement = issue_registration("COACH")
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert verify(client, token, replacement).status_code == 201
    old_access = client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + original.json()["access_token"])
    assert old_access.status_code == 401
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + independent.access_token).status_code == 200
    assert PublicSession.objects.filter(revoked_at__isnull=True).count() == 2
    from django.db import transaction
    from apps.public_auth.sessions import lock_refresh_session, refresh_session_active
    with transaction.atomic():
        assert not refresh_session_active(lock_refresh_session(original.cookies["fcp_refresh"].value))
        assert refresh_session_active(lock_refresh_session(independent.refresh))


@pytest.mark.django_db(transaction=True)
def test_failed_otp_and_missing_csrf_preserve_existing_browser_session():
    client, token, first = issue_registration()
    original = verify(client, token, first)
    _, _, replacement = issue_registration()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    wrong = "00000000" if replacement["code"] != "00000000" else "11111111"
    assert verify(client, token, replacement, code=wrong).status_code == 400
    assert client.post("/api/v1/auth/session/registration/verify/",
        {"challenge_id": replacement["challenge_id"], "code": replacement["code"]},
        content_type="application/json").status_code == 403
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + original.json()["access_token"]).status_code == 200
    from apps.public_auth.models import PublicSession
    assert PublicSession.objects.count() == 1
    assert PublicSession.objects.get().revoked_at is None
    assert OTPChallenge.objects.get(pk=replacement["challenge_id"]).consumed_at is None


@pytest.mark.django_db(transaction=True)
def test_stale_revoked_cookie_cannot_create_another_replacement_or_reactivate_session():
    client, token, first = issue_registration()
    original = verify(client, token, first)
    old_cookie = original.cookies["fcp_refresh"].value
    _, _, second = issue_registration()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    latest = verify(client, token, second)
    assert latest.status_code == 201
    # Model a late successful response overwriting the browser cookie. Its old
    # access/refresh credentials stay revoked; neither can revive that row.
    client.cookies["fcp_refresh"] = old_cookie
    _, _, third = issue_registration()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    denied = verify(client, token, third)
    assert denied.status_code == 400 and "fcp_refresh" not in denied.cookies
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + original.json()["access_token"]).status_code == 401
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + latest.json()["access_token"]).status_code == 200
    assert OTPChallenge.objects.get(pk=third["challenge_id"]).consumed_at is None
    from apps.public_auth.models import PublicSession
    assert PublicSession.objects.count() == 2


@pytest.mark.django_db(transaction=True)
def test_concurrent_distinct_verifications_with_one_cookie_have_one_replacement():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.public_auth.models import PublicSession
    client, token, first = issue_registration()
    original = verify(client, token, first)
    payloads = [issue_registration()[2], issue_registration("COACH")[2]]
    barrier = Barrier(2)
    def attempt(payload):
        peer = gateway_client()
        token = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
        peer.cookies["fcp_refresh"] = original.cookies["fcp_refresh"].value
        try:
            barrier.wait(timeout=10)
            return verify(peer, token, payload).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, payloads))
    assert sorted(results) == [201, 400]
    assert PublicSession.objects.count() == 2
    assert PublicSession.objects.filter(revoked_at__isnull=True).count() == 1
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + original.json()["access_token"]).status_code == 401


@pytest.mark.django_db(transaction=True)
def test_replacement_database_failure_keeps_prior_credentials_and_challenge_valid():
    from django.db import connection
    client, token, first = issue_registration()
    original = verify(client, token, first)
    _, _, replacement = issue_registration()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert connection.settings_dict["NAME"] == "test_fcp_identity"
    with connection.cursor() as cursor:
        cursor.execute("CREATE FUNCTION d18_reject_revoke() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'controlled revocation failure'; END $$")
        cursor.execute("CREATE TRIGGER d18_reject BEFORE UPDATE ON public_auth_publicsession FOR EACH ROW EXECUTE FUNCTION d18_reject_revoke()")
    try:
        assert verify(client, token, replacement).status_code == 503
        assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + original.json()["access_token"]).status_code == 200
        assert not User.objects.filter(phone=replacement["phone"]).exists()
        assert OTPChallenge.objects.get(pk=replacement["challenge_id"]).consumed_at is None
    finally:
        with connection.cursor() as cursor:
            cursor.execute("DROP TRIGGER d18_reject ON public_auth_publicsession")
            cursor.execute("DROP FUNCTION d18_reject_revoke()")
    assert verify(client, token, replacement).status_code == 201


@pytest.mark.django_db(transaction=True)
def test_old_verification_route_is_not_a_mutating_alias():
    client, token, payload = issue_registration()
    assert client.post("/api/v1/auth/registration/verify/",
        {"challenge_id": payload["challenge_id"], "code": payload["code"]},
        content_type="application/json", HTTP_X_CSRFTOKEN=token).status_code == 404
    assert User.objects.count() == 0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("operation", ["refresh", "logout"])
@pytest.mark.parametrize("other_wins", [True, False])
def test_session_lock_orders_replacement_against_refresh_and_logout(operation, other_wins):
    """PostgreSQL seam for future009/010 actors, not nonexistent HTTP endpoints."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from django.db import connections, transaction
    from django.utils import timezone
    from apps.public_auth.sessions import lock_refresh_session, refresh_session_active, issue_access
    client, token, first = issue_registration()
    original = verify(client, token, first)
    credential = original.cookies["fcp_refresh"].value
    _, _, replacement = issue_registration()
    locked, release, verifying = Event(), Event(), Event()
    def other_actor():
        try:
            with transaction.atomic():
                session = lock_refresh_session(credential)
                active = refresh_session_active(session)
                locked.set()
                if other_wins:
                    assert release.wait(15)
                if active and operation == "logout":
                    session.revoked_at = timezone.now()
                    session.save(update_fields=["revoked_at"])
                return issue_access(session) if active and operation == "refresh" else None
        finally:
            connections.close_all()
    def replace_actor():
        peer = gateway_client()
        token = peer.get("/api/v1/auth/csrf/").json()["csrfToken"]
        peer.cookies["fcp_refresh"] = credential
        try:
            verifying.set()
            return verify(peer, token, replacement).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        if other_wins:
            other = pool.submit(other_actor)
            assert locked.wait(15)
            replaced = pool.submit(replace_actor)
            assert verifying.wait(15)
            release.set()
            access, status = other.result(timeout=20), replaced.result(timeout=20)
        else:
            status = replace_actor()
            access = pool.submit(other_actor).result(timeout=20)
    assert status == (400 if other_wins and operation == "logout" else 201)
    if access is not None:
        assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + access).status_code == 401
    with transaction.atomic():
        assert not refresh_session_active(lock_refresh_session(credential))
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + original.json()["access_token"]).status_code == 401


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("table", ["accounts_athleteprofile", "public_auth_publicsession"])
def test_database_creation_failure_rolls_back_entire_verification_then_allows_retry(table):
    from django.db import connection
    from apps.accounts.models import AthleteProfile, CoachProfile
    from apps.public_auth.models import PublicSession
    client, token, payload = issue_registration()
    # Real PostgreSQL failure injection, scoped to the guarded disposable DB.
    assert connection.settings_dict["NAME"] == "test_fcp_identity"
    with connection.cursor() as cursor:
        cursor.execute("CREATE FUNCTION p1006_reject_insert() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'controlled creation failure'; END $$")
        cursor.execute(f"CREATE TRIGGER p1006_reject BEFORE INSERT ON {table} FOR EACH ROW EXECUTE FUNCTION p1006_reject_insert()")
    try:
        response = verify(client, token, payload)
        assert response.status_code == 503
        assert response.json()["code"] == "SERVICE_UNAVAILABLE"
        assert User.objects.count() == AthleteProfile.objects.count() == CoachProfile.objects.count() == PublicSession.objects.count() == 0
        assert OTPChallenge.objects.get(pk=payload["challenge_id"]).consumed_at is None
        assert "fcp_refresh" not in response.cookies
    finally:
        with connection.cursor() as cursor:
            cursor.execute(f"DROP TRIGGER p1006_reject ON {table}")
            cursor.execute("DROP FUNCTION p1006_reject_insert()")
    assert verify(client, token, payload).status_code == 201


@pytest.mark.django_db(transaction=True)
def test_five_wrong_attempts_commit_and_exhaust_challenge():
    client, token, payload = issue_registration()
    wrong = "00000000" if payload["code"] != "00000000" else "11111111"
    for count in range(1, 6):
        response = verify(client, token, payload, code=wrong)
        assert response.status_code == 400
        assert response.json()["code"] == "OTP_INVALID_OR_EXPIRED"
        assert OTPChallenge.objects.get(pk=payload["challenge_id"]).failed_attempts == count
    assert verify(client, token, payload).status_code == 400
    assert User.objects.count() == 0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("category", ["ATHLETE", "COACH"])
def test_existing_identity_winning_after_request_is_never_changed_or_authenticated(category):
    from apps.accounts.services import create_phone_demo_account
    from apps.public_auth.models import PublicSession
    client, token, payload = issue_registration()
    user = create_phone_demo_account(payload["phone"], category)
    before = User.objects.filter(pk=user.pk).values().get()
    response = verify(client, token, payload)
    assert response.status_code == 400 and response.json()["code"] == "OTP_INVALID_OR_EXPIRED"
    assert User.objects.filter(pk=user.pk).values().get() == before
    assert User.objects.count() == 1 and PublicSession.objects.count() == 0
    assert "fcp_refresh" not in response.cookies


@pytest.mark.django_db(transaction=True)
def test_administrator_cannot_claim_public_phone_identity_or_be_merged_by_registration():
    from django.db import IntegrityError, transaction
    from django.utils import timezone
    client, token, payload = issue_registration()
    admin = User.objects.create_user(f"admin-{uuid.uuid4().hex}@example.test",
        account_category="ADMINISTRATOR", is_staff=True, password=secrets.token_urlsafe(32))
    before = User.objects.filter(pk=admin.pk).values().get()
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.filter(pk=admin.pk).update(phone=payload["phone"],
            identity_kind="PHONE_DEMO", demo_otp_confirmed_at=timezone.now())
    response = verify(client, token, payload)
    assert response.status_code == 201
    assert response.json()["account"]["id"] != str(admin.pk)
    assert User.objects.filter(pk=admin.pk).values().get() == before


@pytest.mark.django_db(transaction=True)
def test_concurrent_same_challenge_consumption_has_exactly_one_winner():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.accounts.models import AthleteProfile
    from apps.public_auth.models import PublicSession
    _, _, payload = issue_registration()
    barrier = Barrier(2)
    def attempt():
        client = gateway_client()
        token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
        try:
            barrier.wait(timeout=10)
            return verify(client, token, payload).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: attempt(), range(2)))
    assert sorted(results) == [201, 400]
    assert User.objects.count() == AthleteProfile.objects.count() == PublicSession.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_malformed_verifications_share_real_ip_ceiling_before_parsing():
    client = gateway_client()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    for _ in range(30):
        assert client.post("/api/v1/auth/session/registration/verify/", "{", content_type="application/json", HTTP_X_CSRFTOKEN=token).status_code == 400
    response = client.post("/api/v1/auth/session/registration/verify/", "{", content_type="application/json", HTTP_X_CSRFTOKEN=token)
    assert response.status_code == 429
    assert User.objects.count() == 0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("terminal", ["expired", "invalidated", "consumed", "wrong_purpose", "context_tampered"])
def test_terminal_or_unbound_context_never_creates_account(terminal):
    from datetime import timedelta
    from django.utils import timezone
    client, token, payload = issue_registration()
    challenge = OTPChallenge.objects.get(pk=payload["challenge_id"])
    now = timezone.now()
    updates = {
        "expired": {"created_at": now - timedelta(minutes=6), "expires_at": now},
        "invalidated": {"invalidated_at": now},
        "consumed": {"consumed_at": now},
        "wrong_purpose": {"purpose": "LOGIN", "selected_category": None},
        "context_tampered": {"selected_category": "COACH"},
    }[terminal]
    OTPChallenge.objects.filter(pk=challenge.pk).update(**updates)
    response = verify(client, token, payload)
    assert response.status_code == 400 and response.json()["code"] == "OTP_INVALID_OR_EXPIRED"
    assert User.objects.count() == 0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("extra", [{"role": "COACH"}, {"is_staff": True}, {"email_verified": True}, {"credential_verified": True}, {"email": "replacement@example.test"}])
def test_verification_rejects_identity_and_privilege_overrides(extra):
    client, token, payload = issue_registration()
    assert verify(client, token, payload, **extra).status_code == 400
    assert User.objects.count() == 0
    assert verify(client, token, payload).status_code == 201


@pytest.mark.django_db(transaction=True)
def test_two_independently_bound_challenges_for_one_phone_race_without_partial_accounts():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.accounts.models import AthleteProfile, CoachProfile
    from apps.public_auth.models import PublicSession
    from apps.public_auth.otp import challenge_digest
    _, _, first = issue_registration()
    original = OTPChallenge.objects.get(pk=first["challenge_id"])
    # Trusted PostgreSQL fixture simulates distinct eligible contexts that raced
    # issuance; ordinary request rate limits/invalidation stay enabled.
    other = OTPChallenge(id=uuid.uuid4(), purpose="REGISTRATION", email=None, phone=original.phone,
        channel="PHONE_DEMO", delivery_status="SUPPRESSED",
        selected_category="COACH", eligible=True, created_at=original.created_at,
        expires_at=original.expires_at, mail_payload_ciphertext=None)
    other.code_digest = challenge_digest(other, first["code"])
    other.save()
    payloads = [first, {**first, "challenge_id": str(other.pk)}]
    barrier = Barrier(2)
    def attempt(payload):
        client = gateway_client()
        token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
        try:
            barrier.wait(timeout=10)
            return verify(client, token, payload).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, payloads))
    assert sorted(results) == [201, 400]
    assert User.objects.count() == PublicSession.objects.count() == 1
    assert AthleteProfile.objects.count() + CoachProfile.objects.count() == 1
    user = User.objects.get()
    assert AthleteProfile.objects.exists() is (user.account_category == "ATHLETE")


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("mutation", ["revoked", "expired", "inactive", "missing_demo_proof", "wrong_profile", "dual_profile", "missing_session", "missing_profile"])
def test_live_database_authority_denies_changed_session_or_identity(mutation):
    from datetime import timedelta
    from django.utils import timezone
    from django.db import connection
    from apps.accounts.models import AthleteProfile, CoachProfile
    from apps.public_auth.models import PublicSession
    client, token, payload = issue_registration()
    result = verify(client, token, payload).json()
    user = User.objects.get(phone=payload["phone"])
    session = PublicSession.objects.get(user=user)
    if mutation == "revoked":
        PublicSession.objects.filter(pk=session.pk).update(revoked_at=timezone.now())
    elif mutation == "expired":
        PublicSession.objects.filter(pk=session.pk).update(created_at=timezone.now()-timedelta(hours=25), expires_at=timezone.now())
    elif mutation == "inactive":
        User.objects.filter(pk=user.pk).update(is_active=False)
    elif mutation == "missing_demo_proof":
        # Row CHECK makes this corrupt public state impossible even to a trusted writer.
        from django.db import IntegrityError, transaction
        with pytest.raises(IntegrityError), transaction.atomic():
            User.objects.filter(pk=user.pk).update(demo_otp_confirmed_at=None)
        return
    elif mutation in {"wrong_profile", "dual_profile"}:
        CoachProfile.objects.create(user=user)
        if mutation == "wrong_profile": AthleteProfile.objects.filter(user=user).delete()
    elif mutation == "missing_profile":
        AthleteProfile.objects.filter(user=user).delete()
    else:
        PublicSession.objects.filter(pk=session.pk).delete()
    denied = client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + result["access_token"])
    assert denied.status_code == 401 and denied.json()["code"] == "SESSION_INVALID"
    assert "email" not in denied.json()


@pytest.mark.django_db(transaction=True)
def test_jwt_claims_cookie_digest_normalized_leading_zero_and_replay():
    import hashlib
    import jwt
    from shared.secrets import mounted_secret
    from apps.public_auth.otp import challenge_digest
    from apps.public_auth.models import PublicSession
    client, token, payload = issue_registration()
    challenge = OTPChallenge.objects.get(pk=payload["challenge_id"])
    challenge.code_digest = challenge_digest(challenge, "00123456")
    challenge.save(update_fields=["code_digest"])
    response = verify(client, token, payload, code="٠٠۱۲۳۴۵۶")
    assert response.status_code == 201
    claims = jwt.decode(response.json()["access_token"], mounted_secret("PUBLIC_JWT_KEY_FILE"),
        algorithms=["HS256"], issuer="fitness-platform", audience="fitness-public-api")
    assert set(claims) == {"iss", "aud", "sub", "sid", "iat", "exp", "jti", "type"}
    assert claims["exp"] - claims["iat"] == 300 and claims["type"] == "access"
    session = PublicSession.objects.get(pk=claims["sid"])
    assert (session.expires_at - session.created_at).total_seconds() == 86400
    cookie = response.cookies["fcp_refresh"]
    assert cookie["samesite"] == "Strict" and cookie["domain"] == ""
    assert len(cookie.value) == 43
    assert session.refresh_digest == hashlib.sha256(cookie.value.encode("ascii")).hexdigest()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert verify(client, token, payload, code="00123456").json()["code"] == "OTP_INVALID_OR_EXPIRED"


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("claim", ["iss", "aud", "sub", "sid", "iat", "exp", "jti", "type", "signature", "algorithm"])
def test_invalid_or_missing_jwt_claims_never_reveal_protected_account(claim):
    import jwt
    from shared.secrets import mounted_secret
    client, token, payload = issue_registration()
    result = verify(client, token, payload).json()
    key = mounted_secret("PUBLIC_JWT_KEY_FILE")
    claims = jwt.decode(result["access_token"], key, algorithms=["HS256"], audience="fitness-public-api")
    if claim in {"signature", "algorithm"}:
        access = jwt.encode(claims, secrets.token_bytes(64) if claim == "signature" else key,
                            algorithm="HS256" if claim == "signature" else "HS384")
    else:
        claims.pop(claim)
        access = jwt.encode(claims, key, algorithm="HS256")
    response = client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + access)
    assert response.status_code == 401 and "email" not in response.json()


@pytest.mark.django_db(transaction=True)
def test_database_authorization_failure_is_retryable_without_protected_content():
    from django.db import connection
    client, token, payload = issue_registration()
    result = verify(client, token, payload).json()
    # Real connection failure at the supported HTTP seam, then restore config.
    original = connection.settings_dict["HOST"]
    connection.close()
    connection.settings_dict["HOST"] = "127.0.0.1"
    try:
        response = client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + result["access_token"])
        assert response.status_code == 503 and response.json()["code"] == "SERVICE_UNAVAILABLE"
        assert "email" not in response.json()
    finally:
        connection.close()
        connection.settings_dict["HOST"] = original


@pytest.mark.django_db(transaction=True)
def test_registration_response_matches_approved_authentication_and_account_contract():
    client, token, payload = issue_registration("COACH")
    response = verify(client, token, payload)
    assert response.status_code == 201
    assert set(response.json()) == {"access_token", "token_type", "expires_in", "account"}
    assert response.json()["token_type"] == "Bearer" and response.json()["expires_in"] == 300
    assert set(response.json()["account"]) == {"id", "email", "phone", "identity_kind", "verification_method", "phone_verified", "role", "email_verified", "profile", "profile_complete", "coach_verification_status"}
    assert response.json()["account"]["profile"] == {"display_name": ""}
    assert response.json()["account"]["coach_verification_status"] == "UNVERIFIED"

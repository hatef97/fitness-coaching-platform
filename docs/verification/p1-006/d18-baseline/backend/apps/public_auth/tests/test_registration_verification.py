import io
import json
import re
import secrets
import uuid
from urllib.parse import urlencode
from urllib.request import urlopen

import pytest
from cryptography.fernet import Fernet
from django.core.management import call_command

from apps.accounts.models import User
from apps.public_auth.models import OTPChallenge
from tests.test_security import gateway_client


@pytest.fixture(autouse=True)
def private_verification_configuration(tmp_path, monkeypatch, settings):
    settings.FCP_LIMITER_PREFIX = f"test:p1006:{uuid.uuid4().hex}"
    settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    for variable, value in [("LIMITER_PEPPER_FILE", secrets.token_bytes(64)),
                            ("OTP_PEPPER_FILE", secrets.token_bytes(64)),
                            ("PUBLIC_JWT_KEY_FILE", secrets.token_bytes(64)),
                            ("OTP_MAIL_KEY_FILE", Fernet.generate_key())]:
        path = tmp_path / variable.lower()
        path.write_bytes(value)
        monkeypatch.setenv(variable, str(path))


def issue_registration(role="ATHLETE", email=None):
    client = gateway_client()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    email = email or f"verify-{uuid.uuid4().hex}@example.test"
    accepted = client.post("/api/v1/auth/registration/request/", {"email": email, "role": role},
                           content_type="application/json", HTTP_X_CSRFTOKEN=token)
    assert accepted.status_code == 202
    call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    with urlopen("http://mailpit_test:8025/api/v1/search?" + urlencode({"query": "to:" + email}), timeout=5) as received:
        messages = json.load(received)
    with urlopen("http://mailpit_test:8025/api/v1/message/" + messages["messages"][0]["ID"], timeout=5) as received:
        message = json.load(received)
    match = re.search(r"(?<![0-9])[0-9]{8}(?![0-9])", message["Text"])
    assert match is not None
    return client, token, {"challenge_id": accepted.json()["challenge_id"], "email": email, "code": match.group()}


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("role", ["ATHLETE", "COACH"])
def test_verification_atomically_creates_one_restricted_account_and_session(role):
    client, token, payload = issue_registration(role)
    response = client.post("/api/v1/auth/registration/verify/", {k: v for k, v in payload.items() if k != "email"},
                           content_type="application/json", HTTP_X_CSRFTOKEN=token)
    assert response.status_code == 201
    from apps.accounts.models import AthleteProfile, CoachProfile
    from apps.public_auth.models import PublicSession
    user = User.objects.get(email=payload["email"])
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
    assert client.post("/api/v1/auth/registration/verify/", {k: v for k, v in payload.items() if k != "email"},
                       content_type="application/json", HTTP_X_CSRFTOKEN=token).status_code == 403


def verify(client, token, payload, **overrides):
    return client.post("/api/v1/auth/registration/verify/",
                       {"challenge_id": payload["challenge_id"], "code": payload["code"], **overrides},
                       content_type="application/json", HTTP_X_CSRFTOKEN=token)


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
@pytest.mark.parametrize("category", ["ATHLETE", "COACH", "ADMINISTRATOR"])
def test_existing_identity_winning_after_request_is_never_changed_or_authenticated(category):
    from django.utils import timezone
    from apps.public_auth.models import PublicSession
    client, token, payload = issue_registration()
    user = User.objects.create_user(payload["email"], account_category=category,
        email_verified_at=timezone.now(), is_staff=category == "ADMINISTRATOR",
        password=secrets.token_urlsafe(32) if category == "ADMINISTRATOR" else None)
    before = User.objects.filter(pk=user.pk).values().get()
    response = verify(client, token, payload)
    assert response.status_code == 400 and response.json()["code"] == "OTP_INVALID_OR_EXPIRED"
    assert User.objects.filter(pk=user.pk).values().get() == before
    assert User.objects.count() == 1 and PublicSession.objects.count() == 0
    assert "fcp_refresh" not in response.cookies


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
        assert client.post("/api/v1/auth/registration/verify/", "{", content_type="application/json", HTTP_X_CSRFTOKEN=token).status_code == 400
    response = client.post("/api/v1/auth/registration/verify/", "{", content_type="application/json", HTTP_X_CSRFTOKEN=token)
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
def test_two_independently_bound_challenges_for_one_email_race_without_partial_accounts():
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
    other = OTPChallenge(id=uuid.uuid4(), purpose="REGISTRATION", email=original.email,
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
@pytest.mark.parametrize("mutation", ["revoked", "expired", "inactive", "unverified_email", "wrong_profile", "dual_profile", "missing_session", "missing_profile"])
def test_live_database_authority_denies_changed_session_or_identity(mutation):
    from datetime import timedelta
    from django.utils import timezone
    from django.db import connection
    from apps.accounts.models import AthleteProfile, CoachProfile
    from apps.public_auth.models import PublicSession
    client, token, payload = issue_registration()
    result = verify(client, token, payload).json()
    user = User.objects.get(email=payload["email"])
    session = PublicSession.objects.get(user=user)
    if mutation == "revoked":
        PublicSession.objects.filter(pk=session.pk).update(revoked_at=timezone.now())
    elif mutation == "expired":
        PublicSession.objects.filter(pk=session.pk).update(created_at=timezone.now()-timedelta(hours=25), expires_at=timezone.now())
    elif mutation == "inactive":
        User.objects.filter(pk=user.pk).update(is_active=False)
    elif mutation == "unverified_email":
        # Row CHECK makes this corrupt public state impossible even to a trusted writer.
        from django.db import IntegrityError, transaction
        with pytest.raises(IntegrityError), transaction.atomic():
            User.objects.filter(pk=user.pk).update(email_verified_at=None)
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
    assert set(response.json()["account"]) == {"id", "email", "role", "email_verified", "profile", "profile_complete", "coach_verification_status"}
    assert response.json()["account"]["profile"] == {"display_name": ""}
    assert response.json()["account"]["coach_verification_status"] == "UNVERIFIED"

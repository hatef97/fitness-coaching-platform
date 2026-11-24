"""Private fixture URLConf; no fixture login/provisioning route is deployed."""
import pytest
import secrets
import re
import uuid
import time

from cryptography.fernet import Fernet
from django.contrib.auth.models import Permission
from django.utils import timezone
from django_otp.oath import totp
from django.test import override_settings
from freezegun import freeze_time

from tests.test_security import gateway_client


@pytest.mark.django_db
@override_settings(ROOT_URLCONF="apps.admin_security.urls", FCP_ADMIN_LOGIN_ENABLED=True)
def test_real_password_login_screen_is_available_without_granting_privilege():
    client = gateway_client()
    response = client.get("/admin/login/")
    assert response.status_code == 200
    assert b"csrfmiddlewaretoken" in response.content
    assert client.get("/admin/").status_code in {302, 403}


@pytest.fixture
def admin_context(tmp_path, monkeypatch, settings):
    from apps.accounts.models import User
    settings.ROOT_URLCONF = "apps.admin_security.urls"
    settings.FCP_ADMIN_LOGIN_ENABLED = True
    settings.FCP_LIMITER_PREFIX = f"test:p1003:{uuid.uuid4().hex}"
    key = Fernet.generate_key()
    path = tmp_path / "admin-key"
    path.write_bytes(key)
    monkeypatch.setenv("ADMIN_MFA_KEY_FILE", str(path))
    pepper = tmp_path / "limiter-pepper"
    pepper.write_bytes(secrets.token_bytes(64))
    monkeypatch.setenv("LIMITER_PEPPER_FILE", str(pepper))
    password = secrets.token_urlsafe(32)
    user = User.objects.create_user("private-admin@example.test", password=password,
                                    account_category="ADMINISTRATOR", is_staff=True, is_superuser=True)
    return user, password, key


def post_form(client, path, fields):
    page = client.get(path)
    match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page.content.decode())
    assert match is not None
    return client.post(path, fields, HTTP_X_CSRFTOKEN=match.group(1))


def password_login(client, context):
    user, password, _ = context
    response = post_form(client, "/admin/login/", {"username": user.email, "password": password})
    assert response.status_code == 302
    assert response.url == "/admin/security/verify/"


@pytest.mark.django_db
def test_password_plus_confirmed_encrypted_device_unlocks_real_admin(admin_context):
    from apps.admin_security.models import AdminTOTPDevice
    user, _, key = admin_context
    device = AdminTOTPDevice.generate(user)
    # Private synthetic enrollment fixture; never an application bypass route.
    device.confirmed = True
    device.save()
    client = gateway_client()
    password_login(client, admin_context)
    assert client.get("/admin/").status_code == 403
    code = f"{totp(Fernet(key).decrypt(device.secret_ciphertext.encode())):06d}"
    response = post_form(client, "/admin/security/verify/", {"code": code})
    assert response.status_code == 302
    assert client.get("/admin/").status_code == 200
    # Nothing sensitive is included in the resulting privileged HTML.
    factor_hidden = code.encode() not in client.get("/admin/").content
    assert factor_hidden


def confirmed_device(context):
    from apps.admin_security.models import AdminTOTPDevice
    user, _, key = context
    device = AdminTOTPDevice.generate(user)
    device.confirmed = True
    device.save()
    return device, Fernet(key).decrypt(device.secret_ciphertext.encode())


def verified_client(context):
    device, secret = confirmed_device(context)
    client = gateway_client()
    password_login(client, context)
    response = post_form(client, "/admin/security/verify/", {"code": f"{totp(secret):06d}"})
    assert response.status_code == 302
    assert client.get("/admin/").status_code == 200
    return client, device


@pytest.mark.django_db
def test_plaintext_is_absent_from_device_persistence(admin_context):
    from django.db import connection
    device, secret = confirmed_device(admin_context)
    with connection.cursor() as cursor:
        cursor.execute("SELECT row_to_json(d)::text FROM admin_security_admintotpdevice d WHERE id=%s", [device.pk])
        stored = cursor.fetchone()[0]
    import base64
    assert secret.hex() not in stored
    assert base64.b32encode(secret).decode() not in stored
    assert device.secret_ciphertext in stored
    assert len(secret) == 20


@pytest.mark.django_db
@pytest.mark.parametrize("path", ["/admin/", "/admin/jsi18n/", "/admin/autocomplete/", "/admin/api-docs/", "/admin/password_change/"])
def test_password_only_and_unenrolled_sessions_cannot_reach_any_privileged_route(admin_context, path):
    client = gateway_client()
    password_login(client, admin_context)
    assert client.get(path).status_code == 403
    assert post_form(client, "/admin/security/verify/", {"code": "000000"}).status_code == 200
    assert client.get(path).status_code == 403


@pytest.mark.django_db
def test_verified_session_obeys_permissions_on_index_and_auxiliary_routes(admin_context):
    client, _ = verified_client(admin_context)
    assert client.get("/admin/jsi18n/").status_code == 200
    user = admin_context[0]
    user.is_superuser = False
    user.save()
    assert client.get("/admin/").status_code == 302
    assert client.get("/admin/jsi18n/").status_code == 302
    user.user_permissions.add(Permission.objects.get(codename="view_user", content_type__app_label="accounts"))
    assert client.get("/admin/").status_code == 200
    assert client.get("/admin/password_change/").status_code == 404


@pytest.mark.django_db
def test_replay_is_rejected_across_independent_password_sessions(admin_context):
    device, secret = confirmed_device(admin_context)
    with freeze_time("2026-11-22 09:00:00"):
        first, second = gateway_client(), gateway_client()
        password_login(first, admin_context)
        password_login(second, admin_context)
        code = f"{totp(secret):06d}"
        assert post_form(first, "/admin/security/verify/", {"code": code}).status_code == 302
        assert post_form(second, "/admin/security/verify/", {"code": code}).status_code == 200
        assert second.get("/admin/").status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("offset,accepted", [(-60, False), (-30, True), (0, True), (30, True), (60, False)])
def test_fixed_totp_window_has_no_drift_learning(admin_context, offset, accepted):
    device, secret = confirmed_device(admin_context)
    with freeze_time("2026-11-22 09:00:00"):
        code = f"{totp(secret, drift=offset // 30):06d}"
        assert device.verify_token(code) is accepted
    # A +1 accepted code must not shift the window for the next request.
    if offset == 30:
        with freeze_time("2026-11-22 09:00:30"):
            assert device.verify_token(f"{totp(secret, drift=2):06d}") is False


@pytest.mark.django_db
@pytest.mark.parametrize("condition", ["missing", "wrong", "corrupt"])
def test_key_and_ciphertext_fail_closed_even_after_successful_mfa(admin_context, monkeypatch, tmp_path, condition):
    client, device = verified_client(admin_context)
    if condition == "missing":
        monkeypatch.delenv("ADMIN_MFA_KEY_FILE")
    elif condition == "wrong":
        path = tmp_path / "wrong-key"
        path.write_bytes(Fernet.generate_key())
        monkeypatch.setenv("ADMIN_MFA_KEY_FILE", str(path))
    else:
        device.secret_ciphertext = "invalid-envelope"
        device.save()
    assert client.get("/admin/").status_code == 503
    assert client.get("/admin/jsi18n/").status_code == 503


@pytest.mark.django_db
@pytest.mark.parametrize("field", ["admin_security_version", "mfa_version", "is_active"])
def test_changed_security_state_immediately_denies_existing_admin_session(admin_context, field):
    client, _ = verified_client(admin_context)
    user = admin_context[0]
    setattr(user, field, False if field == "is_active" else 1)
    user.save()
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db
def test_library_throttle_denies_valid_code_immediately_after_invalid_attempt(admin_context):
    device, secret = confirmed_device(admin_context)
    with freeze_time("2026-11-22 09:00:00"):
        assert device.verify_token("malformed") is False
        assert device.verify_token(f"{totp(secret):06d}") is False
    with freeze_time("2026-11-22 09:00:02"):
        assert device.verify_token(f"{totp(secret):06d}") is True


@pytest.mark.django_db
def test_real_redis_factor_limit_and_missing_limiter_fail_closed(admin_context, monkeypatch):
    client = gateway_client()
    password_login(client, admin_context)
    for _ in range(5):
        assert post_form(client, "/admin/security/verify/", {"code": "wrong"}).status_code == 200
    assert post_form(client, "/admin/security/verify/", {"code": "wrong"}).status_code == 429
    assert client.get("/admin/").status_code == 403
    monkeypatch.delenv("LIMITER_PEPPER_FILE")
    assert post_form(client, "/admin/security/verify/", {"code": "wrong"}).status_code == 503


@pytest.mark.django_db
def test_password_and_second_factor_posts_require_real_csrf(admin_context):
    client = gateway_client()
    assert client.post("/admin/login/", {"username": admin_context[0].email, "password": admin_context[1]}).status_code == 403
    password_login(client, admin_context)
    assert client.post("/admin/security/verify/", {"code": "000000"}).status_code == 403
    assert client.post("/admin/logout/").status_code == 403
    assert client.get("/admin/logout/").status_code == 405


@pytest.mark.django_db
@pytest.mark.parametrize("phase,seconds", [("partial", 300), ("idle", 1800), ("absolute", 28800)])
def test_session_time_limits_deny_access_at_the_boundary(admin_context, phase, seconds):
    with freeze_time("2026-11-22 09:00:00") as clock:
        if phase == "partial":
            client = gateway_client()
            password_login(client, admin_context)
        else:
            client, _ = verified_client(admin_context)
        clock.tick(seconds)
        assert client.get("/admin/").status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("identity", ["missing", "public", "inactive"])
def test_password_backend_rejects_ineligible_identity(admin_context, identity):
    from apps.accounts.models import User
    user, password, _ = admin_context
    email = "unknown@example.test"
    if identity == "public":
        email = "athlete@example.test"
        User.objects.create_user(email, account_category="ATHLETE", email_verified_at=timezone.now())
    elif identity == "inactive":
        user.is_active = False
        user.save()
        email = user.email
    response = post_form(gateway_client(), "/admin/login/", {"username": email, "password": password})
    assert response.status_code == 200


@pytest.mark.django_db
def test_public_bearer_and_refresh_proofs_do_not_authorize_admin(admin_context):
    client = gateway_client()
    client.cookies["fcp_refresh"] = secrets.token_urlsafe(32)
    assert client.get("/admin/", HTTP_AUTHORIZATION="Bearer forged-public-token").status_code == 403


@pytest.mark.django_db
def test_unconfirmed_and_stale_mfa_devices_cannot_verify(admin_context):
    from apps.admin_security.models import AdminTOTPDevice
    user, _, key = admin_context
    device = AdminTOTPDevice.generate(user)
    secret = Fernet(key).decrypt(device.secret_ciphertext.encode())
    code = f"{totp(secret):06d}"
    assert device.verify_token(code) is False
    device.confirmed = True
    device.save()
    user.mfa_version += 1
    user.save()
    assert device.verify_token(code) is False


@pytest.mark.django_db
def test_another_users_device_cannot_satisfy_otp_middleware(admin_context):
    from apps.accounts.models import User
    from django_otp import DEVICE_ID_SESSION_KEY
    client, device = verified_client(admin_context)
    other = User.objects.create_user("other-admin@example.test", password=secrets.token_urlsafe(32),
                                     account_category="ADMINISTRATOR", is_staff=True)
    # Trusted test injection emulates a stale/wrong persisted Device binding.
    device.user = other
    device.save()
    assert client.get("/admin/").status_code == 403
    assert DEVICE_ID_SESSION_KEY not in client.session


@pytest.mark.django_db
def test_cookie_otp_marker_without_password_state_never_authorizes(admin_context):
    from django_otp import DEVICE_ID_SESSION_KEY
    device, _ = confirmed_device(admin_context)
    client = gateway_client()
    client.force_login(admin_context[0], backend="apps.admin_security.backends.AdministratorBackend")
    session = client.session
    session[DEVICE_ID_SESSION_KEY] = device.persistent_id
    session.save()
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db
def test_redis_unavailable_prevents_password_authentication(admin_context, settings):
    settings.REDIS_URL = "redis://127.0.0.1:1/0"
    client = gateway_client()
    response = post_form(client, "/admin/login/", {"username": admin_context[0].email, "password": admin_context[1]})
    assert response.status_code == 503
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db
def test_exception_reporter_redacts_factor_post_and_decrypted_secret(admin_context):
    from django.db import connection
    from django.views.debug import ExceptionReporter
    device, secret = confirmed_device(admin_context)
    client = gateway_client()
    client.raise_request_exception = False
    password_login(client, admin_context)
    code = f"{totp(secret):06d}"
    def database_failure(execute, sql, params, many, context):
        if sql.startswith('UPDATE "admin_security_admintotpdevice"'):
            raise RuntimeError("Synthetic database failure after verification")
        return execute(sql, params, many, context)
    with connection.execute_wrapper(database_failure):
        response = post_form(client, "/admin/security/verify/", {"code": code})
    assert response.status_code == 500
    report = ExceptionReporter(response.wsgi_request, *response.exc_info).get_traceback_text()
    assert "Synthetic database failure after verification" in report
    factor_hidden = code not in report
    secret_hidden = repr(secret) not in report
    assert factor_hidden
    assert secret_hidden


def test_category_or_flags_alone_never_establish_admin_eligibility():
    from apps.accounts.models import User
    from apps.admin_security.backends import administrator_eligible
    for category, staff, active in [("ATHLETE", True, True), ("COACH", True, True),
                                     ("ADMINISTRATOR", False, True), ("ADMINISTRATOR", True, False)]:
        user = User(account_category=category, is_staff=staff, is_active=active, password="argon2$synthetic")
        assert administrator_eligible(user) is False


@pytest.mark.django_db(transaction=True)
def test_concurrent_totp_consumption_has_exactly_one_winner(admin_context):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import close_old_connections, connections
    from apps.admin_security.models import AdminTOTPDevice
    device, secret = confirmed_device(admin_context)
    barrier = Barrier(2, timeout=10)
    def verify():
        close_old_connections()
        try:
            current = AdminTOTPDevice.objects.get(pk=device.pk)
            barrier.wait()
            return current.verify_token(f"{totp(secret):06d}")
        finally:
            connections["default"].close()
    with ThreadPoolExecutor(max_workers=2) as executor:
        attempts = [executor.submit(verify) for _ in range(2)]
        assert sorted(attempt.result(timeout=20) for attempt in attempts) == [False, True]

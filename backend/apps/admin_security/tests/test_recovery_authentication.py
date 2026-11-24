"""Emergency factor through real password/CSRF/session and PostgreSQL interfaces."""
import pytest
from django.utils import timezone
from freezegun import freeze_time
from django_otp.oath import totp

from .test_enrollment import bootstrap, start_pending
from .test_provisioning import operator_context
from .test_gate import post_form
from tests.test_security import gateway_client


def enrolled_recovery(bootstrap):
    client, secret = start_pending(bootstrap)
    response = post_form(client, "/admin/security/enroll/", {"code": f"{totp(secret):06d}"})
    assert response.status_code == 200
    codes = tuple(response.context["recovery_codes"])
    assert len(codes) == 10
    assert client.post("/admin/logout/", {}, HTTP_X_CSRFTOKEN=client.cookies["fcp_csrf"].value).status_code == 302
    return codes


def recovery_password_client(bootstrap):
    client = gateway_client()
    assert post_form(client, "/admin/login/", {"username": "enroll@example.test", "password": bootstrap[0]}).status_code == 302
    return client


@pytest.mark.django_db(transaction=True)
def test_password_plus_unused_recovery_code_unlocks_the_same_privileged_gate(bootstrap):
    codes = enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    assert client.get("/admin/accounts/user/").status_code == 403
    response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]})
    assert response.status_code == 302
    assert client.session["admin_state"]["factor"] == "recovery"
    assert client.get("/admin/accounts/user/").status_code == 200
    content = client.get("/admin/").content.decode()
    assert all(code not in content for code in codes)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("password_state", ["missing", "wrong"])
def test_emergency_code_without_valid_password_never_consumes_or_grants_access(bootstrap, password_state):
    from apps.admin_security.models import RecoveryCode
    codes = enrolled_recovery(bootstrap)
    client = gateway_client()
    if password_state == "wrong":
        assert post_form(client, "/admin/login/", {"username": "enroll@example.test", "password": "incorrect-password"}).status_code == 200
    else:
        client.get("/admin/login/")
    response = client.post("/admin/security/verify/", {"factor": "recovery", "code": codes[0]},
        HTTP_X_CSRFTOKEN=client.cookies["fcp_csrf"].value)
    assert response.status_code == 403
    assert client.get("/admin/").status_code == 403
    assert not RecoveryCode.objects.filter(consumed_at__isnull=False).exists()


@pytest.mark.django_db(transaction=True)
def test_reused_code_fails_and_another_unused_code_remains_available(bootstrap):
    from apps.admin_security.models import RecoveryCode, AdminTOTPDevice
    from apps.security_audit.models import Event
    codes = enrolled_recovery(bootstrap)
    accepted_step = AdminTOTPDevice.objects.get().last_accepted_step
    client = recovery_password_client(bootstrap)
    assert post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]}).status_code == 302
    assert client.post("/admin/logout/", {}, HTTP_X_CSRFTOKEN=client.cookies["fcp_csrf"].value).status_code == 302
    client = recovery_password_client(bootstrap)
    with freeze_time(timezone.now()) as clock:
        assert post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]}).status_code == 200
        assert client.get("/admin/").status_code == 403
        clock.tick(2)  # Honor the existing library device backoff after rejection.
        assert post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[1]}).status_code == 302
    assert RecoveryCode.objects.filter(consumed_at__isnull=False).count() == 2
    assert AdminTOTPDevice.objects.get().last_accepted_step == accepted_step
    assert Event.objects.filter(action="ADMIN_RECOVERY_LOGIN", outcome="SUCCESS").count() == 2
    assert Event.objects.filter(action="ADMIN_RECOVERY_LOGIN", outcome="DENIED").count() == 1
    event = Event.objects.filter(action="ADMIN_RECOVERY_LOGIN", outcome="SUCCESS").first()
    assert event.administrator_actor_id == event.target_id
    assert not event.operator_id
    assert all(code not in str(list(Event.objects.values())) for code in codes)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("condition", ["invalid", "revoked", "old-version", "unconfirmed-device"])
def test_invalid_or_inapplicable_recovery_code_does_not_authorize(bootstrap, condition):
    from apps.accounts.models import User
    from apps.admin_security.models import RecoveryCode, AdminTOTPDevice
    codes = enrolled_recovery(bootstrap)
    code = codes[0]
    if condition == "invalid":
        code = "malformed"
    elif condition == "revoked":
        RecoveryCode.objects.update(revoked_at=timezone.now())
    elif condition == "old-version":
        User.objects.update(mfa_version=1)
        AdminTOTPDevice.objects.update(issued_mfa_version=1)
    else:
        AdminTOTPDevice.objects.update(confirmed=False)
    client = recovery_password_client(bootstrap)
    response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": code})
    assert response.status_code == 200
    assert client.get("/admin/accounts/user/").status_code == 403
    assert not RecoveryCode.objects.filter(consumed_at__isnull=False).exists()
    assert all(value not in response.content.decode() for value in codes)


@pytest.mark.django_db(transaction=True)
def test_recovery_mode_uses_csrf_and_shared_factor_limits(bootstrap):
    from apps.admin_security.models import RecoveryCode
    codes = enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    assert client.post("/admin/security/verify/", {"factor": "recovery", "code": codes[0]}).status_code == 403
    # Five further attempts plus enrollment's confirmation share the real
    # per-account factor budget. A different partial session is no bypass.
    for _ in range(4):
        assert post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": "invalid"}).status_code == 200
    client = recovery_password_client(bootstrap)
    assert post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]}).status_code == 429
    assert client.get("/admin/").status_code == 403
    assert not RecoveryCode.objects.filter(consumed_at__isnull=False).exists()


@pytest.mark.django_db(transaction=True)
def test_competing_password_sessions_can_consume_a_recovery_code_only_once(bootstrap):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import close_old_connections, connections
    from apps.admin_security.models import RecoveryCode
    from apps.security_audit.models import Event
    codes = enrolled_recovery(bootstrap)
    clients = [recovery_password_client(bootstrap) for _ in range(2)]
    barrier = Barrier(2, timeout=15)
    def verify(client):
        close_old_connections()
        try:
            barrier.wait()
            response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]})
            return response.status_code, client.get("/admin/accounts/user/").status_code
        finally:
            connections["default"].close()
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [pool.submit(verify, client) for client in clients]
        outcomes = sorted(attempt.result(timeout=30) for attempt in attempts)
    assert outcomes == [(200, 403), (302, 200)]
    assert RecoveryCode.objects.filter(consumed_at__isnull=False).count() == 1
    assert Event.objects.filter(action="ADMIN_RECOVERY_LOGIN", outcome="SUCCESS").count() == 1
    assert Event.objects.filter(action="ADMIN_RECOVERY_LOGIN", outcome="DENIED").count() == 1


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("dependency", ["audit", "recovery-store", "user-store", "mfa-key", "recovery-pepper", "limiter"])
def test_dependency_failure_does_not_consume_code_or_establish_privilege(bootstrap, dependency, monkeypatch, settings):
    from contextlib import nullcontext
    from django.db import connection, DatabaseError
    from apps.admin_security.models import RecoveryCode
    from apps.security_audit.models import Event
    codes = enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    def unavailable(execute, sql, params, many, context):
        if ((dependency == "audit" and sql.startswith('INSERT INTO "security_audit_event"'))
                or (dependency == "recovery-store" and '"admin_security_recoverycode"' in sql)
                or (dependency == "user-store" and '"accounts_user"' in sql)):
            raise DatabaseError("Synthetic unavailable security storage")
        return execute(sql, params, many, context)
    with monkeypatch.context() as fault:
        if dependency == "mfa-key":
            fault.delenv("ADMIN_MFA_KEY_FILE")
        elif dependency == "recovery-pepper":
            fault.delenv("ADMIN_RECOVERY_PEPPER_FILE")
        elif dependency == "limiter":
            settings.REDIS_URL = "redis://127.0.0.1:63999/0"
        wrapper = connection.execute_wrapper(unavailable) if dependency.endswith("store") or dependency == "audit" else nullcontext()
        # Prepare CSRF before storage failure: fault injection targets actual
        # authorization/consumption, not the test helper's preliminary GET.
        csrf = client.cookies["fcp_csrf"].value
        with wrapper:
            response = client.post("/admin/security/verify/", {"factor": "recovery", "code": codes[0]}, HTTP_X_CSRFTOKEN=csrf)
        assert response.status_code == 503
    assert not RecoveryCode.objects.filter(consumed_at__isnull=False).exists()
    assert not Event.objects.filter(action="ADMIN_RECOVERY_LOGIN", outcome="SUCCESS").exists()
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("state_change", ["partial-expired", "security-version", "mfa-version", "inactive", "permission", "idle", "absolute"])
def test_recovery_respects_the_existing_privileged_session_gate(bootstrap, state_change):
    from apps.accounts.models import User
    codes = enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    with freeze_time(timezone.now()) as clock:
        if state_change in {"idle", "absolute", "permission"}:
            assert post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]}).status_code == 302
        if state_change == "partial-expired":
            clock.tick(300)
        elif state_change == "idle":
            clock.tick(1800)
        elif state_change == "absolute":
            clock.tick(28800)
        elif state_change == "permission":
            # Controlled provisioning grants view_user directly; removing it
            # must deny the actual User surface even after successful recovery.
            user = User.objects.get(pk=bootstrap[1]["user_id"])
            user.user_permissions.clear()
        elif state_change == "inactive":
            User.objects.update(is_active=False)
        else:
            field = "admin_security_version" if state_change == "security-version" else "mfa_version"
            User.objects.update(**{field: 1})
        if state_change not in {"idle", "absolute", "permission"}:
            response = client.post("/admin/security/verify/", {"factor": "recovery", "code": codes[0]}, HTTP_X_CSRFTOKEN=client.cookies["fcp_csrf"].value)
            assert response.status_code == 403
        denied = client.get("/admin/accounts/user/")
        if state_change == "permission":
            assert denied.status_code == 302
            assert denied.url.startswith("/admin/login/")
        else:
            assert denied.status_code == 403


@pytest.mark.django_db(transaction=True)
def test_codes_remain_digests_and_later_screens_never_redisclose_them(bootstrap, settings):
    import json
    from apps.admin_security.models import RecoveryCode
    codes = enrolled_recovery(bootstrap)
    serialized = json.dumps(list(RecoveryCode.objects.values()), default=str)
    leaked = any(code in serialized for code in codes)
    assert leaked is False
    client = recovery_password_client(bootstrap)
    page = client.get("/admin/security/verify/?factor=recovery")
    assert page.status_code == 200
    assert b'type="password"' in page.content and b'maxlength="32"' in page.content
    assert post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]}).status_code == 302
    for path in ["/admin/", "/admin/accounts/user/", "/admin/security/verify/?factor=recovery", "/admin/security/enroll/"]:
        response = client.get(path)
        leaked = any(code in response.content.decode() for code in codes)
        assert leaked is False
        assert "no-store" in response.headers["Cache-Control"]
    settings.ROOT_URLCONF = "config.urls"
    assert client.get("/api/v1/me/").status_code == 401


@pytest.mark.django_db(transaction=True)
def test_recovery_post_and_view_frames_are_filtered_from_exception_reports(bootstrap, monkeypatch, caplog):
    from django.views.debug import ExceptionReporter
    from apps.admin_security import views
    codes = enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    client.raise_request_exception = False
    def broken_factor_login(request, device):
        raise RuntimeError("Synthetic factor-session failure")
    monkeypatch.setattr(views, "otp_login", broken_factor_login)
    response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]})
    assert response.status_code == 500
    reporter = ExceptionReporter(response.wsgi_request, *response.exc_info)
    report = reporter.get_traceback_text() + reporter.get_traceback_html() + caplog.text
    leaked = any(value in report for value in [bootstrap[0], *codes])
    assert leaked is False
    # Factor consumption has committed before Django's response/session save.
    # A later failure may spend one code, but must never grant partial privilege.
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
def test_recovery_error_is_programmatically_associated_with_its_input(bootstrap):
    from html.parser import HTMLParser
    class Form(HTMLParser):
        def __init__(self):
            super().__init__()
            self.code = {}
            self.alert_ids = set()
        def handle_starttag(self, tag, attributes):
            attributes = dict(attributes)
            if tag == "input" and attributes.get("name") == "code":
                self.code = attributes
            if attributes.get("role") == "alert" and attributes.get("id"):
                self.alert_ids.add(attributes["id"])
    enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": "invalid"})
    assert response.status_code == 200
    form = Form()
    form.feed(response.content.decode())
    assert form.code.get("aria-invalid") == "true"
    assert set(form.code.get("aria-describedby", "").split()) & form.alert_ids


@pytest.mark.django_db(transaction=True)
def test_session_storage_failure_after_consumption_spends_one_code_without_privilege(bootstrap):
    from django.db import connection, DatabaseError
    from apps.admin_security.models import RecoveryCode
    codes = enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    def unavailable_session(execute, sql, params, many, context):
        if sql.startswith('INSERT INTO "django_session"'):
            raise DatabaseError("Synthetic unavailable session storage")
        return execute(sql, params, many, context)
    with connection.execute_wrapper(unavailable_session):
        response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]})
    assert response.status_code == 503
    assert RecoveryCode.objects.filter(consumed_at__isnull=False).count() == 1
    assert client.get("/admin/accounts/user/").status_code == 403
    # A different unused code can complete authentication after storage recovers.
    assert post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[1]}).status_code == 302
    assert client.get("/admin/accounts/user/").status_code == 200

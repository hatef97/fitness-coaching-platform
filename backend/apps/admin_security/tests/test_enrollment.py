import base64
import io
import json
import secrets
import time

import pytest
from cryptography.fernet import Fernet
from django.core.management import call_command
from django_otp.oath import totp

from .test_provisioning import operator_context
from .test_gate import post_form
from tests.test_security import gateway_client


def password_client(bootstrap):
    client = gateway_client()
    password, _ = bootstrap
    assert post_form(client, "/admin/login/", {"username": "enroll@example.test", "password": password}).status_code == 302
    return client


def start_pending(bootstrap):
    client = password_client(bootstrap)
    response = post_form(client, "/admin/security/enroll/", {"grant": bootstrap[1]["grant"]})
    assert response.status_code == 200
    return client, base64.b32decode(response.context["manual_secret"])


@pytest.fixture
def bootstrap(operator_context, tmp_path, monkeypatch, settings):
    settings.ROOT_URLCONF = "apps.admin_security.urls"
    settings.FCP_ADMIN_LOGIN_ENABLED = True
    settings.FCP_LIMITER_PREFIX = "test:p1012:" + secrets.token_hex(16)
    for variable, value in [("ADMIN_MFA_KEY_FILE", Fernet.generate_key()),
                            ("ADMIN_RECOVERY_PEPPER_FILE", secrets.token_bytes(64)),
                            ("LIMITER_PEPPER_FILE", secrets.token_bytes(64))]:
        path = tmp_path / variable.lower()
        path.write_bytes(value)
        monkeypatch.setenv(variable, str(path))
    credential, directory = operator_context
    password = secrets.token_urlsafe(32)
    answers = iter([credential, password, password])
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: next(answers))
    monkeypatch.setattr("builtins.input", lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    output = directory / "enrollment-presentation.json"
    call_command("provision_admin", operator="private-owner", email="enroll@example.test",
        reason="synthetic enrollment test", grant_output=str(output), stdout=io.StringIO())
    return password, json.loads(output.read_text())


@pytest.mark.django_db(transaction=True)
def test_password_and_operator_grant_then_authenticator_confirmation_establishes_mfa(bootstrap):
    from apps.admin_security.models import AdminTOTPDevice, EnrollmentGrant, RecoveryCode
    password, presentation = bootstrap
    client = gateway_client()
    assert client.get("/admin/security/enroll/").status_code == 403
    assert post_form(client, "/admin/login/", {"username": "enroll@example.test", "password": password}).status_code == 302
    page = client.get("/admin/security/enroll/")
    assert page.status_code == 200
    assert not AdminTOTPDevice.objects.exists()
    pending = post_form(client, "/admin/security/enroll/", {"grant": presentation["grant"]})
    assert pending.status_code == 200
    assert EnrollmentGrant.objects.get().used_at is not None
    assert RecoveryCode.objects.count() == 0
    secret = base64.b32decode(pending.context["manual_secret"])
    assert len(secret) == 20
    assert client.get("/admin/").status_code in {302, 403}
    code = f"{totp(secret, step=30):06d}"
    confirmed = post_form(client, "/admin/security/enroll/", {"code": code})
    assert confirmed.status_code == 200
    codes = confirmed.context["recovery_codes"]
    assert len(codes) == len(set(codes)) == RecoveryCode.objects.count() == 10
    assert all(len(value) == 32 for value in codes)
    stored = list(RecoveryCode.objects.values_list("code_digest", flat=True))
    assert all(value not in stored for value in codes)
    assert all(len(value) == 64 for value in stored)
    assert base64.b32encode(secret).decode() not in AdminTOTPDevice.objects.get().secret_ciphertext
    assert AdminTOTPDevice.objects.get().confirmed
    assert client.get("/admin/").status_code == 200
    assert client.get("/admin/security/enroll/").status_code == 403
    assert client.session["admin_state"]["factor"] == "totp-enrollment"
    assert "no-store" in confirmed["Cache-Control"]


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("condition", ["incorrect", "expired", "revoked", "version", "used", "foreign"])
def test_invalid_grant_cannot_create_device_or_recovery_codes(bootstrap, condition):
    from datetime import timedelta
    from django.utils import timezone
    from apps.admin_security.models import AdminTOTPDevice, EnrollmentGrant, RecoveryCode
    from apps.accounts.models import User
    grant = EnrollmentGrant.objects.get()
    token = bootstrap[1]["grant"]
    client = password_client(bootstrap)
    if condition == "incorrect":
        token = secrets.token_urlsafe(32)
    elif condition == "expired":
        grant.expires_at = timezone.now() - timedelta(seconds=1)
    elif condition == "revoked":
        grant.revoked_at = timezone.now()
    elif condition == "used":
        grant.used_at = timezone.now()
    elif condition == "version":
        grant.issued_mfa_version += 1
    else:
        other = User.objects.create_user("foreign@example.test", password=secrets.token_urlsafe(32),
            account_category="ADMINISTRATOR", is_staff=True)
        grant.user = other
    grant.save()
    response = post_form(client, "/admin/security/enroll/", {"grant": token})
    assert response.status_code == 400
    assert not AdminTOTPDevice.objects.exists() and not RecoveryCode.objects.exists()
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
def test_enrollment_requires_csrf_and_grant_is_not_reusable_from_another_session(bootstrap):
    from apps.admin_security.models import AdminTOTPDevice, EnrollmentGrant
    first = password_client(bootstrap)
    assert first.post("/admin/security/enroll/", {"grant": bootstrap[1]["grant"]}).status_code == 403
    assert EnrollmentGrant.objects.get().used_at is None
    assert post_form(first, "/admin/security/enroll/", {"grant": bootstrap[1]["grant"]}).status_code == 200
    second = password_client(bootstrap)
    assert post_form(second, "/admin/security/enroll/", {"grant": bootstrap[1]["grant"]}).status_code == 400
    assert AdminTOTPDevice.objects.count() == 1
    assert second.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
def test_invalid_confirmation_preserves_pending_state_and_never_issues_codes(bootstrap):
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode
    client, _ = start_pending(bootstrap)
    assert client.post("/admin/security/enroll/", {"code": "invalid"}).status_code == 403
    response = post_form(client, "/admin/security/enroll/", {"code": "invalid"})
    assert response.status_code == 200
    assert not AdminTOTPDevice.objects.get().confirmed and not RecoveryCode.objects.exists()
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
def test_recovery_key_loss_rolls_back_confirmation_and_keeps_privilege_blocked(bootstrap, monkeypatch):
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode
    client, secret = start_pending(bootstrap)
    monkeypatch.delenv("ADMIN_RECOVERY_PEPPER_FILE")
    response = post_form(client, "/admin/security/enroll/", {"code": f"{totp(secret):06d}"})
    assert response.status_code == 503
    assert not AdminTOTPDevice.objects.get().confirmed and not RecoveryCode.objects.exists()
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
def test_pending_session_expiry_or_epoch_change_cannot_finish_enrollment(bootstrap):
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode
    from apps.accounts.models import User
    client, secret = start_pending(bootstrap)
    User.objects.filter(pk=bootstrap[1]["user_id"]).update(admin_security_version=2)
    assert client.post("/admin/security/enroll/", {"code": f"{totp(secret):06d}"}).status_code == 403
    assert not AdminTOTPDevice.objects.get().confirmed and not RecoveryCode.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_concurrent_enrollment_confirmation_has_one_initial_presentation(bootstrap):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import close_old_connections, connections
    from apps.admin_security.enrollment import confirm_enrollment
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode
    client, secret = start_pending(bootstrap)
    state, pending = client.session["admin_state"], client.session["admin_enrollment"]
    barrier = Barrier(2, timeout=15)
    code = f"{totp(secret):06d}"
    def confirm():
        close_old_connections()
        try:
            barrier.wait()
            return confirm_enrollment(bootstrap[1]["user_id"], state, pending, code) is not None
        finally:
            connections["default"].close()
    with ThreadPoolExecutor(max_workers=2) as executor:
        attempts = [executor.submit(confirm) for _ in range(2)]
        assert sorted(attempt.result(timeout=25) for attempt in attempts) == [False, True]
    assert AdminTOTPDevice.objects.get().confirmed and RecoveryCode.objects.count() == 10


@pytest.mark.django_db(transaction=True)
def test_audit_failure_rolls_back_factor_confirmation_and_recovery_issuance(bootstrap):
    from django.db import connection, DatabaseError
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode
    client, secret = start_pending(bootstrap)
    def unavailable_audit(execute, sql, params, many, context):
        if sql.startswith('INSERT INTO "security_audit_event"'):
            raise DatabaseError("Synthetic unavailable audit storage")
        return execute(sql, params, many, context)
    with connection.execute_wrapper(unavailable_audit):
        response = post_form(client, "/admin/security/enroll/", {"code": f"{totp(secret):06d}"})
    assert response.status_code == 503
    assert not AdminTOTPDevice.objects.get().confirmed and not RecoveryCode.objects.exists()
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("stage", ["pending", "initial_codes"])
def test_exception_reports_never_include_enrollment_or_initial_recovery_material(bootstrap, monkeypatch, stage):
    from django.views.debug import ExceptionReporter
    from apps.admin_security import views
    client, secret = start_pending(bootstrap)
    private_values = [bootstrap[0], bootstrap[1]["grant"], base64.b32encode(secret).decode()]
    client.raise_request_exception = False
    original_render = views.render
    def broken_render(request, template_name, context=None, **kwargs):
        if context and ("manual_secret" in context or "recovery_codes" in context):
            private_values.extend(context.get("recovery_codes", []))
            raise RuntimeError("Synthetic presentation failure")
        return original_render(request, template_name, context, **kwargs)
    monkeypatch.setattr(views, "render", broken_render)
    if stage == "pending":
        response = client.get("/admin/security/enroll/")
    else:
        page = client.get("/admin/security/verify/")
        import re
        token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page.content.decode()).group(1)
        code = f"{totp(secret):06d}"
        private_values.append(code)
        response = client.post("/admin/security/enroll/", {"code": code}, HTTP_X_CSRFTOKEN=token)
    assert response.status_code == 500
    reporter = ExceptionReporter(response.wsgi_request, *response.exc_info)
    report = reporter.get_traceback_text() + reporter.get_traceback_html()
    leaked = any(value in report for value in private_values)
    assert leaked is False

"""Authorized reset commands observed through actual privileged-session gates."""
import io
import json
import secrets

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.utils import timezone
from freezegun import freeze_time

from .test_provisioning import operator_context
from .test_enrollment import bootstrap
from .test_recovery_authentication import enrolled_recovery, recovery_password_client
from .test_gate import post_form


@pytest.fixture
def reset_context(bootstrap, operator_context):
    credential, directory = operator_context
    # This is a newly created isolated-test fixture, never an application store.
    path = directory / "operators.json"
    data = json.loads(path.read_text())
    data["operators"][0]["permissions"] += ["reset_admin_password", "reset_admin_mfa"]
    path.write_text(json.dumps(data))
    return bootstrap, credential, directory


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("factor", ["recovery", "totp"])
def test_authorized_password_reset_invalidates_sessions_but_preserves_second_factor(reset_context, monkeypatch, factor):
    from apps.accounts.models import User
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode
    bootstrap, credential, _ = reset_context
    codes = enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]})
    assert response.status_code == 302
    before_device = list(AdminTOTPDevice.objects.values())
    before_codes = list(RecoveryCode.objects.values())
    replacement = secrets.token_urlsafe(32)
    answers = iter([credential, replacement, replacement])
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: next(answers))
    monkeypatch.setattr("builtins.input", lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    stdout = io.StringIO()
    call_command("reset_admin_password", operator="private-owner", target=bootstrap[1]["user_id"],
        reason="synthetic authorized password recovery", stdout=stdout)
    user = User.objects.get(pk=bootstrap[1]["user_id"])
    assert user.check_password(replacement) and not user.check_password(bootstrap[0])
    assert user.admin_security_version == 1 and user.mfa_version == 0
    assert list(AdminTOTPDevice.objects.values()) == before_device
    assert list(RecoveryCode.objects.values()) == before_codes
    assert client.get("/admin/accounts/user/").status_code == 403
    current = recovery_password_client((replacement, bootstrap[1]))
    assert current.get("/admin/").status_code == 403
    if factor == "recovery":
        response = post_form(current, "/admin/security/verify/", {"factor": "recovery", "code": codes[1]})
        assert response.status_code == 302
        assert current.get("/admin/accounts/user/").status_code == 200
    else:
        from datetime import timedelta
        from django_otp.oath import totp
        from shared.secrets import decrypt_admin_secret
        secret = decrypt_admin_secret(AdminTOTPDevice.objects.get().secret_ciphertext)
        with freeze_time(timezone.now() + timedelta(seconds=31)):
            response = post_form(current, "/admin/security/verify/", {"code": f"{totp(secret):06d}"})
            assert response.status_code == 302
            assert current.get("/admin/accounts/user/").status_code == 200
    leaked = any(value in stdout.getvalue() for value in [credential, replacement, *codes])
    assert leaked is False


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("denial", ["wrong-credential", "missing-operator", "missing-permission", "web-profile", "missing-store"])
@pytest.mark.parametrize("command", ["reset_admin_password", "reset_admin_mfa"])
def test_denied_reset_preserves_account_and_attributes_actor_honestly(reset_context, monkeypatch, settings, denial, command):
    from apps.accounts.models import User
    from apps.security_audit.models import Event
    bootstrap, credential, directory = reset_context
    before = list(User.objects.values())
    if denial == "missing-permission":
        path = directory / "operators.json"
        data = json.loads(path.read_text())
        data["operators"][0]["permissions"] = ["provision_admin"]
        path.write_text(json.dumps(data))
    elif denial == "web-profile":
        settings.FCP_OPERATIONS_ENABLED = False
    elif denial == "missing-store":
        monkeypatch.setenv("OPERATOR_AUTHORIZATION_STORE_FILE", str(directory / "absent.json"))
    claim = "unknown-operator" if denial == "missing-operator" else "private-owner"
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: "incorrect-credential" if denial == "wrong-credential" else credential)
    arguments = {"grant_output": str(directory / "denied-reset-grant.json")} if command == "reset_admin_mfa" else {}
    with pytest.raises(CommandError):
        call_command(command, operator=claim, target=bootstrap[1]["user_id"], reason="synthetic denied reset", stdout=io.StringIO(), **arguments)
    assert list(User.objects.values()) == before
    event = Event.objects.get(action=command.upper())
    assert event.outcome == "DENIED" and str(event.target_reference) == bootstrap[1]["user_id"]
    assert event.operator_id == (claim if denial == "missing-permission" else "")
    assert event.unverified_operator_claim == ("" if denial == "missing-permission" else claim)
    assert not (directory / "denied-reset-grant.json").exists()


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("failure", ["weak-password", "mismatch", "confirmation", "reason", "public-target", "missing-target", "invalid-uuid"])
def test_failed_password_reset_has_no_partial_change_or_secret_output(reset_context, monkeypatch, failure, caplog):
    import uuid
    from apps.accounts.models import User
    from apps.accounts.services import create_public_account
    from apps.security_audit.models import Event
    bootstrap, credential, _ = reset_context
    target = bootstrap[1]["user_id"]
    if failure == "public-target":
        target = str(create_public_account("public-reset-target@example.test", "COACH").pk)
    elif failure == "missing-target":
        target = str(uuid.uuid4())
    elif failure == "invalid-uuid":
        target = "not-a-uuid"
    before = list(User.objects.values())
    replacement = "short" if failure == "weak-password" else secrets.token_urlsafe(32)
    answers = iter([credential, replacement, "different-private-password" if failure == "mismatch" else replacement])
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: next(answers))
    monkeypatch.setattr("builtins.input", lambda prompt: "incorrect" if failure == "confirmation" else prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    stdout = io.StringIO()
    with pytest.raises(CommandError) as error:
        call_command("reset_admin_password", operator="private-owner", target=target,
            reason="unsafe\nreason" if failure == "reason" else "synthetic failed reset", stdout=stdout)
    assert list(User.objects.values()) == before
    event = Event.objects.get(action="RESET_ADMIN_PASSWORD")
    assert event.outcome == "FAILED" and event.operator_id == "private-owner" and not event.unverified_operator_claim
    leaked = any(value in stdout.getvalue() + str(error.value) + caplog.text + str(list(Event.objects.values()))
                 for value in [credential, replacement] if value != "short")
    assert leaked is False


@pytest.mark.django_db(transaction=True)
def test_password_reset_and_audit_are_one_postgresql_transaction(reset_context, monkeypatch):
    from django.db import connection, DatabaseError
    from apps.accounts.models import User
    from apps.security_audit.models import Event
    bootstrap, credential, _ = reset_context
    before = list(User.objects.values())
    replacement = secrets.token_urlsafe(32)
    answers = iter([credential, replacement, replacement])
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: next(answers))
    monkeypatch.setattr("builtins.input", lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    def unavailable_audit(execute, sql, params, many, context):
        if sql.startswith('INSERT INTO "security_audit_event"'):
            raise DatabaseError("Synthetic unavailable audit storage")
        return execute(sql, params, many, context)
    with connection.execute_wrapper(unavailable_audit), pytest.raises(CommandError):
        call_command("reset_admin_password", operator="private-owner", target=bootstrap[1]["user_id"],
            reason="synthetic transactional reset", stdout=io.StringIO())
    assert list(User.objects.values()) == before
    assert not Event.objects.filter(action="RESET_ADMIN_PASSWORD").exists()


@pytest.mark.django_db(transaction=True)
def test_authorized_mfa_reset_ends_old_authority_and_requires_controlled_reenrollment(reset_context, monkeypatch):
    import base64
    from datetime import timedelta
    from django_otp.oath import totp
    from apps.accounts.models import User
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode, EnrollmentGrant
    from shared.secrets import decrypt_admin_secret
    bootstrap, credential, directory = reset_context
    codes = enrolled_recovery(bootstrap)
    old_device = AdminTOTPDevice.objects.get()
    old_secret = decrypt_admin_secret(old_device.secret_ciphertext)
    client = recovery_password_client(bootstrap)
    response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]})
    assert response.status_code == 302
    old_partial = recovery_password_client(bootstrap)
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: credential)
    monkeypatch.setattr("builtins.input", lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    output = directory / "mfa-reset-grant.json"
    stdout = io.StringIO()
    call_command("reset_admin_mfa", operator="private-owner", target=bootstrap[1]["user_id"],
        reason="synthetic controlled MFA recovery", grant_output=str(output), stdout=stdout)
    user = User.objects.get(pk=bootstrap[1]["user_id"])
    assert user.check_password(bootstrap[0]) and user.admin_security_version == user.mfa_version == 1
    assert not AdminTOTPDevice.objects.filter(pk=old_device.pk).exists()
    assert RecoveryCode.objects.filter(revoked_at__isnull=True).count() == 0
    assert EnrollmentGrant.objects.filter(issued_mfa_version=0, revoked_at__isnull=True).count() == 0
    assert client.get("/admin/accounts/user/").status_code == old_partial.get("/admin/").status_code == 403
    current = recovery_password_client(bootstrap)
    assert current.get("/admin/accounts/user/").status_code == 403
    # A genuinely fresh old-secret timestep would be accepted without reset;
    # exercise rejection beyond the already-consumed enrollment step.
    with freeze_time(timezone.now() + timedelta(seconds=31)):
        response = post_form(current, "/admin/security/verify/", {"code": f"{totp(old_secret):06d}"})
    assert response.status_code == 200
    assert current.get("/admin/").status_code == 403
    response = post_form(current, "/admin/security/verify/", {"factor": "recovery", "code": codes[1]})
    assert response.status_code == 200
    response = post_form(current, "/admin/security/enroll/", {"grant": bootstrap[1]["grant"]})
    assert response.status_code == 400
    presentation = json.loads(output.read_text())
    response = post_form(current, "/admin/security/enroll/", {"grant": presentation["grant"]})
    assert response.status_code == 200
    secret = base64.b32decode(response.context["manual_secret"])
    response = post_form(current, "/admin/security/enroll/", {"code": f"{totp(secret):06d}"})
    assert response.status_code == 200
    assert len(response.context["recovery_codes"]) == 10
    assert current.get("/admin/accounts/user/").status_code == 200
    assert AdminTOTPDevice.objects.get().issued_mfa_version == 1
    leaked = any(value in stdout.getvalue() for value in [credential, presentation["grant"], *codes])
    assert leaked is False


def authority_snapshot():
    from apps.accounts.models import User
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode, EnrollmentGrant
    return tuple(list(model.objects.order_by("pk").values()) for model in [User, AdminTOTPDevice, RecoveryCode, EnrollmentGrant])


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("failure", ["existing-output", "missing-parent", "grant-pepper", "audit", "confirmation", "public-target", "output-fsync"])
def test_failed_mfa_reset_preserves_old_authority_and_existing_private_output(reset_context, monkeypatch, failure):
    from django.db import connection, DatabaseError
    from apps.accounts.services import create_public_account
    from apps.security_audit.models import Event
    bootstrap, credential, directory = reset_context
    enrolled_recovery(bootstrap)
    target = bootstrap[1]["user_id"]
    if failure == "public-target":
        target = str(create_public_account("public-mfa-target@example.test", "ATHLETE").pk)
    before = authority_snapshot()
    output = directory / "failed-mfa-grant.json"
    if failure == "existing-output":
        output.write_text("existing private file must survive")
    elif failure == "missing-parent":
        output = directory / "absent-directory" / "grant.json"
    elif failure == "grant-pepper":
        monkeypatch.delenv("ADMIN_ENROLLMENT_PEPPER_FILE")
    elif failure == "output-fsync":
        def unavailable_fsync(descriptor):
            raise OSError("Synthetic private output failure")
        monkeypatch.setattr("os.fsync", unavailable_fsync)
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: credential)
    monkeypatch.setattr("builtins.input", lambda prompt: "incorrect" if failure == "confirmation" else prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    def unavailable_audit(execute, sql, params, many, context):
        if failure == "audit" and sql.startswith('INSERT INTO "security_audit_event"'):
            raise DatabaseError("Synthetic unavailable audit storage")
        return execute(sql, params, many, context)
    with connection.execute_wrapper(unavailable_audit), pytest.raises(CommandError):
        call_command("reset_admin_mfa", operator="private-owner", target=target,
            reason="synthetic failed MFA recovery", grant_output=str(output), stdout=io.StringIO())
    unchanged = authority_snapshot() == before
    assert unchanged
    if failure == "existing-output":
        assert output.read_text() == "existing private file must survive"
    else:
        assert not output.exists()
    assert not Event.objects.filter(action="RESET_ADMIN_MFA", outcome="SUCCESS").exists()


@pytest.mark.django_db(transaction=True)
def test_mfa_reset_revokes_unused_pending_grant_and_new_grant_expires(reset_context, monkeypatch):
    from apps.admin_security.models import EnrollmentGrant, AdminTOTPDevice
    bootstrap, credential, directory = reset_context
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: credential)
    monkeypatch.setattr("builtins.input", lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    output = directory / "pending-reset-grant.json"
    with freeze_time(timezone.now()) as clock:
        call_command("reset_admin_mfa", operator="private-owner", target=bootstrap[1]["user_id"],
            reason="synthetic pending MFA recovery", grant_output=str(output), stdout=io.StringIO())
        assert EnrollmentGrant.objects.get(issued_mfa_version=0).revoked_at is not None
        new = EnrollmentGrant.objects.get(issued_mfa_version=1)
        assert (new.expires_at - new.created_at).total_seconds() == 900
        current = recovery_password_client(bootstrap)
        response = post_form(current, "/admin/security/enroll/", {"grant": bootstrap[1]["grant"]})
        assert response.status_code == 400
        clock.tick(900)
        current = recovery_password_client(bootstrap)
        presentation = json.loads(output.read_text())
        response = post_form(current, "/admin/security/enroll/", {"grant": presentation["grant"]})
        assert response.status_code == 400
    assert not AdminTOTPDevice.objects.exists()
    assert current.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("command", ["reset_admin_password", "reset_admin_mfa"])
@pytest.mark.parametrize("first", ["reset", "factor"])
def test_reset_and_recovery_verification_follow_user_lock_order(reset_context, monkeypatch, command, first):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from django.db import close_old_connections, connections, connection, transaction
    from apps.accounts.models import User
    from apps.admin_security.models import RecoveryCode
    from apps.security_audit.models import Event as AuditEvent
    bootstrap, credential, directory = reset_context
    codes = enrolled_recovery(bootstrap)
    client = recovery_password_client(bootstrap)
    replacement = secrets.token_urlsafe(32)
    monkeypatch.setattr("getpass.getpass", lambda prompt: credential if prompt.startswith("Operator") else replacement)
    monkeypatch.setattr("builtins.input", lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    arguments = {"grant_output": str(directory / f"race-{first}-grant.json")} if command == "reset_admin_mfa" else {}
    waiting = Event()
    def observe_lock(execute, sql, params, many, context):
        if '"accounts_user"' in sql and "FOR UPDATE" in sql:
            waiting.set()
        return execute(sql, params, many, context)
    def reset():
        call_command(command, operator="private-owner", target=bootstrap[1]["user_id"],
            reason="synthetic ordered reset race", stdout=io.StringIO(), **arguments)
    def worker(operation):
        close_old_connections()
        try:
            with connections["default"].execute_wrapper(observe_lock):
                if operation == "reset":
                    reset()
                    return None
                return post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]}).status_code
        finally:
            connections["default"].close()
    with ThreadPoolExecutor(max_workers=1) as pool:
        if first == "reset":
            with transaction.atomic():
                User.objects.select_for_update().get(pk=bootstrap[1]["user_id"])
                future = pool.submit(worker, "factor")
                assert waiting.wait(15)
                reset()
            assert future.result(timeout=30) == 200
            assert not RecoveryCode.objects.filter(consumed_at__isnull=False).exists()
        else:
            with transaction.atomic():
                response = post_form(client, "/admin/security/verify/", {"factor": "recovery", "code": codes[0]})
                assert response.status_code == 302
                future = pool.submit(worker, "reset")
                assert waiting.wait(15)
            future.result(timeout=30)
            assert RecoveryCode.objects.filter(consumed_at__isnull=False).count() == 1
    # A factor accepted before reset is not retroactively un-consumed. Neither
    # ordering permits old sessions or stale partial-session epochs afterward.
    assert client.get("/admin/accounts/user/").status_code == 403
    user = User.objects.get(pk=bootstrap[1]["user_id"])
    assert user.admin_security_version == 1
    assert user.mfa_version == (1 if command == "reset_admin_mfa" else 0)
    assert AuditEvent.objects.filter(action=command.upper(), outcome="SUCCESS").count() == 1

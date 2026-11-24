import io
import json
import secrets
import uuid

import pytest
from django.contrib.auth.hashers import make_password
from django.core.management import call_command
from django.core.management.base import CommandError


@pytest.fixture
def operator_context(tmp_path, monkeypatch, settings):
    settings.FCP_OPERATIONS_ENABLED = True
    credential = secrets.token_urlsafe(32)
    store = tmp_path / "operators.json"
    store.write_text(json.dumps({"version": 1, "operators": [{"id": "private-owner",
        "credential_hash": make_password(credential), "permissions": ["provision_admin"]}]}))
    monkeypatch.setenv("OPERATOR_AUTHORIZATION_STORE_FILE", str(store))
    pepper = tmp_path / "grant-pepper"
    pepper.write_bytes(secrets.token_bytes(64))
    monkeypatch.setenv("ADMIN_ENROLLMENT_PEPPER_FILE", str(pepper))
    return credential, tmp_path


@pytest.mark.django_db(transaction=True)
def test_authorized_operator_provisions_dedicated_admin_and_private_single_use_grant(operator_context, monkeypatch):
    from apps.accounts.models import User
    credential, directory = operator_context
    password = secrets.token_urlsafe(32)
    answers = iter([credential, password, password])
    monkeypatch.setattr("getpass.getpass", lambda *args, **kwargs: next(answers))
    # Confirm the concrete UUID/action shown by the real command prompt.
    monkeypatch.setattr("builtins.input", lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    output = directory / "initial-grant.json"
    stdout = io.StringIO()
    email = f"admin-{uuid.uuid4().hex}@example.test"
    call_command("provision_admin", operator="private-owner", email=email,
                 reason="synthetic operator bootstrap", grant_output=str(output), stdout=stdout)
    user = User.objects.get(email=email)
    assert user.account_category == "ADMINISTRATOR" and user.is_staff and not user.is_superuser
    assert user.check_password(password) and user.password.startswith("argon2$")
    assert user.has_perm("accounts.view_user")
    presentation = json.loads(output.read_text())
    assert presentation["user_id"] == str(user.pk)
    assert len(presentation["grant"]) == 43
    assert not any(secret in stdout.getvalue() for secret in [credential, password, presentation["grant"]])


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("denial", ["wrong_credential", "missing_operator", "missing_permission"])
def test_operator_denial_never_provisions_and_audit_distinguishes_verified_identity(operator_context, monkeypatch, denial):
    from apps.accounts.models import User
    from apps.admin_security.models import EnrollmentGrant
    from apps.security_audit.models import Event
    credential, directory = operator_context
    if denial == "missing_permission":
        path = directory / "operators.json"
        rows = json.loads(path.read_text())
        rows["operators"][0]["permissions"] = []
        path.write_text(json.dumps(rows))
    claim = "unknown-operator" if denial == "missing_operator" else "private-owner"
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: secrets.token_urlsafe(32) if denial == "wrong_credential" else credential)
    with pytest.raises(CommandError):
        call_command("provision_admin", operator=claim, email="denied@example.test", reason="denial test",
            grant_output=str(directory / "denied-grant.json"), stdout=io.StringIO())
    assert User.objects.count() == EnrollmentGrant.objects.count() == 0
    event = Event.objects.get()
    assert event.outcome == "DENIED"
    assert event.operator_id == (claim if denial == "missing_permission" else "")
    assert event.unverified_operator_claim == ("" if denial == "missing_permission" else claim)
    assert not (directory / "denied-grant.json").exists()


@pytest.mark.django_db(transaction=True)
def test_ordinary_password_change_cannot_bypass_operator_recovery(monkeypatch):
    from apps.accounts.models import User
    user = User.objects.create_user("command-admin@example.test", password=secrets.token_urlsafe(32),
        account_category="ADMINISTRATOR", is_staff=True)
    replacement = secrets.token_urlsafe(32)
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: replacement)
    with pytest.raises(CommandError):
        call_command("changepassword", user.email, stdout=io.StringIO())


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("failure", ["weak_password", "duplicate_admin", "duplicate_public", "existing_output", "confirmation", "web_profile"])
def test_failed_provisioning_preserves_existing_identity_and_output(operator_context, monkeypatch, settings, failure):
    from apps.accounts.models import User
    from apps.accounts.services import create_public_account
    from apps.admin_security.models import EnrollmentGrant
    from apps.security_audit.models import Event
    credential, directory = operator_context
    email = "collision@example.test"
    existing = None
    if failure == "duplicate_admin":
        existing = User.objects.create_user(email, password=secrets.token_urlsafe(32),
            account_category="ADMINISTRATOR", is_staff=True)
    elif failure == "duplicate_public":
        existing = create_public_account(email, "ATHLETE")
    before = list(User.objects.values())
    output = directory / "must-not-overwrite.json"
    if failure == "existing_output":
        output.write_text("existing private content")
    if failure == "web_profile":
        settings.FCP_OPERATIONS_ENABLED = False
    password = "short" if failure == "weak_password" else secrets.token_urlsafe(32)
    answers = iter([credential, password, password])
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: next(answers))
    monkeypatch.setattr("builtins.input", lambda prompt: "incorrect" if failure == "confirmation" else prompt.split("Type ", 1)[1].split(" to confirm", 1)[0])
    with pytest.raises(CommandError):
        call_command("provision_admin", operator="private-owner", email=email,
            reason="failed synthetic provisioning", grant_output=str(output), stdout=io.StringIO())
    assert list(User.objects.values()) == before
    assert not EnrollmentGrant.objects.exists()
    assert Event.objects.get().outcome == ("DENIED" if failure == "web_profile" else "FAILED")
    assert output.read_text() == "existing private content" if failure == "existing_output" else not output.exists()


@pytest.mark.django_db(transaction=True)
def test_generic_superuser_command_cannot_provision():
    from apps.accounts.models import User
    with pytest.raises(CommandError):
        call_command("createsuperuser", stdout=io.StringIO())
    assert not User.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_operator_command_refuses_getpass_echo_fallback_before_reading_secret(operator_context, monkeypatch):
    import getpass
    import warnings
    from apps.accounts.models import User
    from apps.security_audit.models import Event
    reached_echo_input = []
    def unavailable_terminal(*args, **kwargs):
        warnings.warn("Can not control echo on the terminal.", getpass.GetPassWarning)
        reached_echo_input.append(True)
        return "invalid"
    monkeypatch.setattr("getpass.getpass", unavailable_terminal)
    with pytest.raises(CommandError):
        call_command("provision_admin", operator="private-owner", email="terminal@example.test",
            reason="terminal privacy test", grant_output=str(operator_context[1] / "terminal-grant.json"), stdout=io.StringIO())
    assert reached_echo_input == []
    assert not User.objects.exists()
    event = Event.objects.get()
    assert event.operator_id == "" and event.unverified_operator_claim == "private-owner"

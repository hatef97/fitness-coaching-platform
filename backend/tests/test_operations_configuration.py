"""Host-side inspection of the restricted operator/container boundary."""
from pathlib import Path

import yaml


def test_new_operator_store_has_explicit_permissions_and_never_overwrites_existing(tmp_path, monkeypatch, capsys):
    import importlib.util
    import json
    import secrets
    import sys
    import pytest
    from django.contrib.auth.hashers import check_password
    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location("prepare_operator", root / "scripts/prepare-operator.py")
    setup = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(setup)
    credential = secrets.token_urlsafe(32)
    output = tmp_path / "new-operator.json"
    monkeypatch.setattr("getpass.getpass", lambda *a, **k: credential)
    monkeypatch.setattr(sys, "argv", ["prepare-operator.py", "--operator", "test-reset-owner",
        "--permission", "reset_admin_password", "--permission", "reset_admin_mfa", "--output", str(output)])
    setup.main()
    data = json.loads(output.read_text())
    operator = data["operators"][0]
    assert data["version"] == 1 and operator["id"] == "test-reset-owner"
    assert set(operator["permissions"]) == {"reset_admin_password", "reset_admin_mfa"}
    assert operator["credential_hash"].startswith("argon2$")
    verified = check_password(credential, operator["credential_hash"])
    assert verified
    leaked = credential in output.read_text() + capsys.readouterr().out
    assert leaked is False
    before = output.read_bytes()
    with pytest.raises(SystemExit):
        setup.main()
    assert output.read_bytes() == before


def test_operator_authorization_store_is_mounted_only_in_explicit_operations_profile():
    root = Path(__file__).resolve().parents[2]
    configuration = yaml.safe_load((root / "infra/compose.admin.yaml").read_text())
    operations = configuration["services"]["operations"]
    assert operations["profiles"] == ["operations"]
    assert operations["environment"]["DJANGO_SETTINGS_MODULE"] == "config.settings.operations"
    assert "operator_authorization_store" in operations["secrets"]
    assert "ports" not in operations
    for file in ["compose.yaml", "compose.admin.yaml"]:
        services = yaml.safe_load((root / "infra" / file).read_text())["services"]
        for name, service in services.items():
            if name != "operations":
                assert "operator_authorization_store" not in service.get("secrets", [])
                assert "OPERATOR_AUTHORIZATION_STORE_FILE" not in service.get("environment", {})


def test_alternative_operator_store_overlay_adds_no_service_or_exposure():
    root = Path(__file__).resolve().parents[2]
    overlay = yaml.safe_load((root / "infra/compose.operator-store.yaml").read_text())
    assert set(overlay) == {"secrets"}
    assert set(overlay["secrets"]) == {"operator_authorization_store"}
    assert overlay["secrets"]["operator_authorization_store"]["file"].startswith("${FCP_OPERATOR_STORE_FILE:?")

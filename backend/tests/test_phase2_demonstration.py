"""Local demonstration entry/worker boundaries; no live data or credentials."""
from pathlib import Path
import subprocess
import json

import yaml


ROOT = Path(__file__).resolve().parents[2]


def test_demo_worker_reuses_the_existing_private_application_boundary():
    config = yaml.safe_load((ROOT / "infra/compose.phase2-worker.yaml").read_text())
    worker = config["services"]["phase2_worker"]
    assert worker["extends"] == {"file": "compose.phase2-browser.yaml", "service": "backend_browser"}
    assert worker["command"] == ["python", "manage.py", "run_phase2_work"]
    assert worker["healthcheck"] == {"disable": True}
    assert worker["read_only"] is True
    assert not worker.get("ports") and not worker.get("environment") and not worker.get("secrets")


def test_demo_browser_refuses_an_arbitrary_private_path_before_launching():
    result = subprocess.run(["node", str(ROOT / "scripts/open-phase2-demo.mjs"),
        "--role", "athlete", "--fixture", "../../phone-demo/compose.env", "--check"],
        cwd=ROOT, capture_output=True, text=True, timeout=10)
    assert result.returncode == 1
    assert "DEMO_ENTRY_REFUSED" in result.stderr
    assert "compose.env" not in result.stderr and "refresh" not in result.stderr


def test_phone_phase2_preparation_preserves_originals_and_refuses_missing_initialized_keys(tmp_path):
    phone = tmp_path / ".local/phone-demo"
    secrets = phone / "secrets"
    secrets.mkdir(parents=True)
    originals = {name: ("original-" + name + "x" * 64).encode() for name in
        ["django_secret", "database_password", "migration_password", "postgres_password", "otp_pepper",
         "limiter_pepper", "otp_mail_key", "public_jwt_key", "admin_mfa_key",
         "admin_enrollment_pepper", "admin_recovery_pepper", "operator_authorization_store.json"]}
    for name, content in originals.items():
        (secrets / name).write_bytes(content)
    (phone / "compose.env").write_text("COMPOSE_PROJECT_NAME=fcp-p1001-phone-demo\nFCP_ENVIRONMENT=demo\n"
        "FCP_LOCAL_PROFILE=phone-demo\nFCP_DATABASE_NAME=fcp_phone_demo\nFCP_PHONE_DEMO_ENABLED=1\n"
        "FCP_GATEWAY_IP=172.29.194.2\nFCP_PORT=8087\n")
    marker = tmp_path / ".local/phase2-test"
    marker.mkdir()
    (marker / "target.json").write_text(json.dumps({"purpose": "phase2-isolated-synthetic-test",
        "profile": "phase2-test", "project": "fcp-p2-test", "database": "fcp_phase2_test", "bucket": "fcp-phase2-private"}))
    code = "import {preparePhonePhase2} from " + json.dumps((ROOT / "scripts/prepare-phone-phase2.mjs").as_uri()) + ";" \
        + "await preparePhonePhase2(" + json.dumps(str(tmp_path)) + ");"
    command = ["node", "--input-type=module", "-e", code]
    first = subprocess.run(command, capture_output=True, text=True)
    assert first.returncode == 0, first.stderr
    added = [secrets / name for name in ["phase2_data_key", "phase2_backup_key", "phase2_storage_access", "phase2_storage_secret"]]
    snapshot = {path: path.read_bytes() for path in added}
    assert subprocess.run(command, capture_output=True).returncode == 0
    assert all(path.read_bytes() == value for path, value in snapshot.items())
    assert all((secrets / name).read_bytes() == value for name, value in originals.items())
    added[0].unlink()  # Only this test's newly created synthetic key.
    refused = subprocess.run(command, capture_output=True, text=True)
    assert refused.returncode != 0 and not added[0].exists()


def test_phone_storage_setup_refuses_an_unguarded_profile_before_storage_access():
    import sys
    result = subprocess.run([sys.executable, str(ROOT / "scripts/prepare-phase2-storage.py"), "--phone-demo"],
        cwd=ROOT, capture_output=True, text=True, timeout=10)
    assert result.returncode == 1
    assert json.loads(result.stdout)["error_type"] == "ValueError"
    assert "Traceback" not in result.stderr

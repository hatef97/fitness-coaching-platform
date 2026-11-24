"""Safe local reproduction profile: distinct namespace and preserved private state."""
import hashlib
from pathlib import Path
import subprocess
import pytest


def test_professor_demo_profile_is_isolated_and_repeated_setup_preserves_secrets(tmp_path):
    root = Path(__file__).resolve().parents[2]
    command = ["node", str(root / "scripts/prepare-local.mjs"), "professor-demo"]
    first = subprocess.run(command, cwd=tmp_path, capture_output=True)
    assert first.returncode == 0, "Professor demo preparation failed; private output omitted"
    state = tmp_path / ".local/professor-demo"
    configuration = (state / "compose.env").read_text()
    assert "COMPOSE_PROJECT_NAME=fcp-p1001-professor-demo" in configuration
    assert "FCP_ENVIRONMENT=demo" in configuration
    assert "FCP_PORT=8086" in configuration
    assert "FCP_DATABASE_NAME=fcp_professor_demo" in configuration
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (state / "secrets").iterdir()}
    second = subprocess.run(command, cwd=tmp_path, capture_output=True)
    assert second.returncode == 0
    after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (state / "secrets").iterdir()}
    assert before == after
    assert not (tmp_path / ".local/demo").exists()


@pytest.mark.parametrize("environment", ["professor-demo", "gateway-tests"])
def test_local_preparation_refuses_a_directory_at_a_secret_file_path(tmp_path, environment):
    root = Path(__file__).resolve().parents[2]
    wrong_path = tmp_path / ".local" / environment / "secrets/public_jwt_key"
    wrong_path.mkdir(parents=True)
    result = subprocess.run(["node", str(root / "scripts/prepare-local.mjs"), environment], cwd=tmp_path, capture_output=True)
    assert result.returncode != 0, "Preparation must reject a directory masquerading as a signing-key file"
    assert wrong_path.is_dir(), "Invalid existing state must remain preserved for operator review"

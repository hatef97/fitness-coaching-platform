import hashlib
import json
from pathlib import Path
import subprocess


def test_phone_demo_setup_is_separate_explicit_and_preserves_existing_allowlist_and_secrets(tmp_path):
    root = Path(__file__).resolve().parents[2]
    command = ["node", str(root / "scripts/prepare-local.mjs"), "phone-demo"]
    first = subprocess.run(command, cwd=tmp_path, capture_output=True)
    assert first.returncode == 0, "Phone demo preparation failed; private output omitted"
    state = tmp_path / ".local/phone-demo"
    config = (state / "compose.env").read_text(encoding="utf-8")
    for expected in ["FCP_PORT=8087", "FCP_DATABASE_NAME=fcp_phone_demo", "FCP_LOCAL_PROFILE=phone-demo",
                     "FCP_PHONE_DEMO_ENABLED=1", "FCP_SUBNET=172.29.194.0/24", "FCP_ENVIRONMENT=demo"]:
        assert expected in config
    manifest = json.loads((state / "synthetic-phones.json").read_text(encoding="utf-8"))
    assert manifest["purpose"] == "local-university-demo-synthetic-only"
    assert len(manifest["synthetic_numbers"]) == len(set(manifest["synthetic_numbers"])) == 256
    before = {p.relative_to(state).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in state.rglob("*") if p.is_file()}
    assert subprocess.run(command, cwd=tmp_path, capture_output=True).returncode == 0
    after = {p.relative_to(state).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in state.rglob("*") if p.is_file()}
    assert before == after
    assert not (tmp_path / ".local/professor-demo").exists()


def test_phone_demo_preparation_does_not_replace_an_invalid_existing_allowlist_path(tmp_path):
    root = Path(__file__).resolve().parents[2]
    path = tmp_path / ".local/phone-demo/synthetic-phones.json"
    path.mkdir(parents=True)
    result = subprocess.run(["node", str(root / "scripts/prepare-local.mjs"), "phone-demo"], cwd=tmp_path, capture_output=True)
    assert result.returncode != 0 and path.is_dir()
    assert b"Existing phone demo allowlist must be a regular file" in result.stderr

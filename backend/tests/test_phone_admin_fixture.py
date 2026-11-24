"""Private synthetic operator preparation stays inside the exact local demo."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys


def isolated_fixture_checkout(tmp_path):
    root = Path(__file__).resolve().parents[2]
    clone = tmp_path / "checkout"
    shutil.copytree(root / "backend", clone / "backend",
        ignore=shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache"))
    for name in ["scripts/prepare-admin.py", "scripts/prepare-operator.py", "tests/e2e/prepare-admin-fixture.py"]:
        path = clone / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((root / name).read_bytes())
    subprocess.run(["node", str(root / "scripts/prepare-local.mjs"), "phone-demo"], cwd=clone,
        capture_output=True, check=True, timeout=15)
    return clone


def test_new_phone_demo_admin_fixture_is_private_and_preserves_existing_operator_material(tmp_path):
    clone = isolated_fixture_checkout(tmp_path)
    command = [sys.executable, str(clone / "tests/e2e/prepare-admin-fixture.py"), "--environment", "phone-demo", "--with-recovery"]
    first = subprocess.run(command, cwd=clone, capture_output=True, timeout=30)
    assert first.returncode == 0, "Dedicated synthetic phone-demo setup must succeed; private output omitted"
    state = clone / ".local/phone-demo"
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (state / "secrets").iterdir()}
    second = subprocess.run(command, cwd=clone, capture_output=True, timeout=30)
    assert second.returncode == 0
    assert all(hashlib.sha256((state / "secrets" / name).read_bytes()).hexdigest() == digest for name, digest in before.items())
    assert len(list((state / "admin-output").glob("*-fixture.json"))) == 2
    assert not (clone / ".local/professor-demo").exists()


def test_synthetic_phone_admin_preparation_rejects_wrong_database_before_operator_creation(tmp_path):
    clone = isolated_fixture_checkout(tmp_path)
    state = clone / ".local/phone-demo"
    config = state / "compose.env"
    config.write_text(config.read_text().replace("FCP_DATABASE_NAME=fcp_phone_demo", "FCP_DATABASE_NAME=fcp_development"))
    result = subprocess.run([sys.executable, str(clone / "tests/e2e/prepare-admin-fixture.py"), "--environment", "phone-demo"],
        cwd=clone, capture_output=True, timeout=30)
    assert result.returncode != 0
    assert not (state / "secrets/operator_authorization_store.json").exists()
    assert not (state / "private-operator.json").exists()

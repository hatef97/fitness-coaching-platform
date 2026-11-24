"""Private synthetic fixture preparation for explicitly isolated local stacks."""
import importlib.util
import argparse
import json
from pathlib import Path
import secrets
import sys
from unittest.mock import patch
import uuid

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--with-recovery", action="store_true", help="Create new separate synthetic reset authority; preserve all existing stores.")
parser.add_argument("--environment", choices=["admin-tests", "professor-demo", "phone-demo"], default="admin-tests")
args = parser.parse_args()
directory = root / ".local" / args.environment
if not (directory / "compose.env").is_file():
    raise RuntimeError("Prepare the dedicated admin-tests profile first.")
if args.environment == "phone-demo":
    configuration = dict(line.split("=", 1) for line in (directory / "compose.env").read_text().splitlines() if "=" in line)
    expected = {"FCP_DATABASE_NAME": "fcp_phone_demo", "FCP_ENVIRONMENT": "demo",
        "FCP_LOCAL_PROFILE": "phone-demo", "FCP_PHONE_DEMO_ENABLED": "1"}
    if any(configuration.get(key) != value for key, value in expected.items()):
        raise RuntimeError("Synthetic Administrator preparation requires the exact isolated phone-demo configuration.")
spec = importlib.util.spec_from_file_location("prepare_admin", root / "scripts/prepare-admin.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)
store = directory / "secrets/operator_authorization_store.json"
credential_file = directory / "private-operator.json"
if not store.exists():
    if credential_file.exists():
        raise RuntimeError("Inconsistent private fixture state; preserve files and inspect manually.")
    credential = secrets.token_urlsafe(48)
    setup.write_new(credential_file, json.dumps({"credential": credential}).encode())
    with patch("getpass.getpass", return_value=credential), patch.object(sys, "argv", ["prepare-admin.py", args.environment, "--operator", "synthetic-owner"]):
        setup.main()
else:
    credential = json.loads(credential_file.read_text())["credential"]
    with patch.object(sys, "argv", ["prepare-admin.py", args.environment, "--operator", "synthetic-owner"]):
        setup.main()
identity = uuid.uuid4().hex
fixture = {
    "email": f"admin-{identity}@example.test", "password": secrets.token_urlsafe(48),
    "operator_credential": credential, "grant_file": identity + "-grant.json"}
if args.with_recovery:
    reset_credential = secrets.token_urlsafe(48)
    store_file = directory / "secrets" / (identity + "-reset-operator.json")
    reset_spec = importlib.util.spec_from_file_location("prepare_reset_operator", root / "scripts/prepare-operator.py")
    reset_setup = importlib.util.module_from_spec(reset_spec)
    reset_spec.loader.exec_module(reset_setup)
    with patch("getpass.getpass", return_value=reset_credential), patch.object(sys, "argv", ["prepare-operator.py",
        "--operator", "synthetic-reset-owner", "--permission", "reset_admin_password", "--permission", "reset_admin_mfa", "--output", str(store_file)]):
        reset_setup.main()
    fixture.update(reset_operator_credential=reset_credential, reset_operator_store_file=str(store_file.resolve()),
        replacement_password=secrets.token_urlsafe(48), reset_grant_file=identity + "-reset-grant.json")
setup.write_new(directory / "admin-output" / (identity + "-fixture.json"), json.dumps(fixture).encode())
print("Synthetic fixture prepared: " + identity + " (no secrets printed)")

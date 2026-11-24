"""Owner-run hidden-input local operator setup. Preserve every existing secret/store."""
import argparse
import json
import os
from pathlib import Path
import secrets
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.assets")
import django
django.setup()
from cryptography.fernet import Fernet
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from apps.security_audit.services import operator_identifier
from shared.hidden_input import hidden_input


def write_new(path, content):
    with path.open("xb") as stream:
        os.chmod(path, 0o600)
        stream.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("environment", choices=["development", "demo", "test", "admin-tests", "professor-demo", "phone-demo"])
    parser.add_argument("--operator", required=True)
    args = parser.parse_args()
    if not operator_identifier(args.operator):
        parser.error("Invalid bounded operator identifier.")
    directory = Path(__file__).resolve().parents[1] / ".local" / args.environment
    if not (directory / "compose.env").is_file():
        parser.error("Run prepare-local.mjs for this environment first.")
    store = directory / "secrets/operator_authorization_store.json"
    if store.exists():
        print("Existing operator store preserved; no credential or permission change performed.")
    else:
        try:
            credential = hidden_input("New private operator authorization credential: ")
            repeated = hidden_input("Repeat private operator authorization credential: ")
        except ValueError:
            parser.error("A terminal supporting hidden secret input is required.")
        if credential != repeated:
            parser.error("Credentials did not match.")
        try:
            validate_password(credential)
        except ValidationError:
            parser.error("Credential does not meet the approved strong password policy.")
        write_new(store, json.dumps({"version": 1, "operators": [{"id": args.operator,
            "credential_hash": make_password(credential), "permissions": ["provision_admin"]}]}).encode("utf-8"))
        print("Private operator store created with provisioning permission only.")
    for name, value in [("admin_mfa_key", Fernet.generate_key()),
                        ("admin_enrollment_pepper", secrets.token_hex(32).encode()),
                        ("admin_recovery_pepper", secrets.token_hex(32).encode())]:
        path = directory / "secrets" / name
        if not path.exists():
            write_new(path, value + b"\n")
    (directory / "admin-output").mkdir(mode=0o700, exist_ok=True)
    print("Administrator keys/output directory prepared; existing values preserved; no secrets printed.")


if __name__ == "__main__":
    main()

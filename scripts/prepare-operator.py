"""Create one new private operator store with explicitly selected permissions.

Run only as an authorized host operator. Existing stores are never changed.
Mount the chosen file only in the restricted operations profile.
"""
import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.assets")
import django
django.setup()
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.views.decorators.debug import sensitive_variables

from apps.security_audit.services import operator_identifier
from shared.hidden_input import hidden_input


@sensitive_variables()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operator", required=True)
    parser.add_argument("--permission", action="append", required=True,
        choices=["provision_admin", "reset_admin_password", "reset_admin_mfa", "provision_demo_coach"])
    parser.add_argument("--output", required=True, help="New private file in an existing restricted directory.")
    args = parser.parse_args()
    if not operator_identifier(args.operator):
        parser.error("Invalid bounded operator identifier.")
    path = Path(args.output).resolve()
    if path.exists() or not path.parent.is_dir():
        parser.error("Choose a new private file in an existing restricted directory; existing stores are preserved.")
    try:
        credential = hidden_input("New private operator authorization credential: ")
        if credential != hidden_input("Repeat private operator authorization credential: "):
            raise ValueError("Credentials did not match.")
        validate_password(credential)
    except (ValueError, ValidationError):
        parser.error("Matching strong credentials and a terminal supporting hidden input are required.")
    created = False
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        created = True
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump({"version": 1, "operators": [{"id": args.operator,
                "credential_hash": make_password(credential),
                "permissions": sorted(set(args.permission))}]}, stream)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError:
        if created:
            path.unlink()  # Only this call's newly created, incomplete file.
        parser.error("Private operator store was not created; existing files are preserved.")
    print("New private operator store created with only the explicitly selected permissions; no secrets printed.")


if __name__ == "__main__":
    main()

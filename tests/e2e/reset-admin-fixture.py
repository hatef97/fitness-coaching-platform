"""One-shot operations-only reset of a newly created recovery test fixture."""
import io
import json
import os
from pathlib import Path
import re
import sys
from unittest.mock import patch

sys.path.insert(0, "/app")
import django
django.setup()
from django.core.management import call_command
from apps.accounts.models import User

isolated_test = (os.environ.get("DATABASE_NAME"), os.environ.get("FCP_ENVIRONMENT")) == ("fcp_admin_tests", "test")
isolated_demo = (os.environ.get("DATABASE_NAME"), os.environ.get("FCP_ENVIRONMENT"), os.environ.get("FCP_DEMO_FIXTURES_ENABLED")) == ("fcp_professor_demo", "demo", "1")
isolated_phone_demo = (os.environ.get("DATABASE_NAME"), os.environ.get("FCP_ENVIRONMENT"), os.environ.get("FCP_LOCAL_PROFILE"), os.environ.get("FCP_PHONE_DEMO_ENABLED")) == ("fcp_phone_demo", "demo", "phone-demo", "1")
if not (isolated_test or isolated_demo or isolated_phone_demo):
    raise RuntimeError("Fixture reset requires the isolated admin-tests database.")
if len(sys.argv) != 3 or re.fullmatch(r"[a-f0-9]{32}-fixture\.json", sys.argv[1]) is None or sys.argv[2] not in {"password", "mfa"}:
    raise RuntimeError("A new synthetic recovery fixture and explicit reset action are required.")
path = Path("/private-output") / sys.argv[1]
fixture = json.loads(path.read_text())
grant = json.loads((path.parent / fixture["grant_file"]).read_text())
identity = path.name.removesuffix("-fixture.json")
if (fixture["email"] != f"admin-{identity}@example.test" or
        not User.objects.filter(pk=grant["user_id"], email=fixture["email"], account_category="ADMINISTRATOR").exists()):
    raise RuntimeError("Reset target is not the new dedicated synthetic fixture.")
command = "reset_admin_password" if sys.argv[2] == "password" else "reset_admin_mfa"
answers = [fixture["reset_operator_credential"]]
options = {}
if command == "reset_admin_password":
    answers += [fixture["replacement_password"], fixture["replacement_password"]]
else:
    if fixture["reset_grant_file"] != identity + "-reset-grant.json":
        raise RuntimeError("Invalid new private grant destination.")
    options["grant_output"] = str(path.parent / fixture["reset_grant_file"])
answers = iter(answers)
with patch("getpass.getpass", side_effect=lambda *a, **k: next(answers)), patch("builtins.input", side_effect=lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0]):
    call_command(command, operator="synthetic-reset-owner", target=grant["user_id"],
        reason="new isolated synthetic browser recovery fixture", stdout=io.StringIO(), **options)
print("New synthetic fixture reset through the real authorized command; secrets remain private.")

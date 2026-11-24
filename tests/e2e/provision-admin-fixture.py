"""Mounted only into a one-shot isolated test operator. Never a deployed route."""
import io
import json
import os
import re
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, "/app")
import django
django.setup()
from django.core.management import call_command

isolated_test = (os.environ.get("DATABASE_NAME"), os.environ.get("FCP_ENVIRONMENT")) == ("fcp_admin_tests", "test")
isolated_demo = (os.environ.get("DATABASE_NAME"), os.environ.get("FCP_ENVIRONMENT"), os.environ.get("FCP_DEMO_FIXTURES_ENABLED")) == ("fcp_professor_demo", "demo", "1")
isolated_phone_demo = (os.environ.get("DATABASE_NAME"), os.environ.get("FCP_ENVIRONMENT"), os.environ.get("FCP_LOCAL_PROFILE"), os.environ.get("FCP_PHONE_DEMO_ENABLED")) == ("fcp_phone_demo", "demo", "phone-demo", "1")
if not (isolated_test or isolated_demo or isolated_phone_demo):
    raise RuntimeError("Fixture provisioning requires the isolated admin-tests database.")
path = Path("/private-output") / sys.argv[1]
if path.parent != Path("/private-output") or re.fullmatch(r"[a-f0-9]{32}-fixture\.json", path.name) is None:
    raise RuntimeError("Invalid private fixture path.")
fixture = json.loads(path.read_text())
if fixture["email"] != f"admin-{path.name.removesuffix('-fixture.json')}@example.test":
    raise RuntimeError("Only the newly prepared synthetic identity may be provisioned.")
answers = iter([fixture["operator_credential"], fixture["password"], fixture["password"]])
with patch("getpass.getpass", side_effect=lambda *a, **k: next(answers)), patch("builtins.input", side_effect=lambda prompt: prompt.split("Type ", 1)[1].split(" to confirm", 1)[0]):
    call_command("provision_admin", operator="synthetic-owner", email=fixture["email"],
        reason="isolated synthetic shared-origin browser enrollment", grant_output="/private-output/" + fixture["grant_file"], stdout=io.StringIO())
print("Synthetic Administrator provisioned through the real authorized command; private presentation retained outside evidence.")

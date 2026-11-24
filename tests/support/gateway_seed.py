"""Private synthetic fixtures, executable only in the dedicated gateway-test DB."""
import json
import os
import secrets
import uuid

import django

django.setup()
from django.db import connection, transaction
from django.utils import timezone
from apps.accounts.models import User
from apps.accounts.services import create_public_account, public_account_eligible

if (os.environ.get("FCP_ENVIRONMENT"), os.environ.get("FCP_TEST_FIXTURE_MODE"),
    connection.settings_dict["HOST"], connection.settings_dict["NAME"]) != (
        "test", "p1005-only", "postgres", "fcp_gateway_tests"):
    raise RuntimeError("Synthetic fixtures require the isolated gateway-test target.")

fixtures = []
if os.environ.get("FCP_TEST_FIXTURE_SELECTION") == "browser":
    with transaction.atomic():
        for category in ("ATHLETE", "COACH"):
            email = f"browser-login-{uuid.uuid4().hex}@example.test"
            create_public_account(email, category)
            fixtures.append({"role": category, "email": email})
    print(json.dumps(fixtures))
    raise SystemExit(0)

with transaction.atomic():
    for sample in range(3):
        for state in ("athlete", "coach", "missing", "administrator", "inactive_athlete", "inactive_coach"):
            email = f"fixture-{uuid.uuid4().hex}@example.test"
            if state != "missing":
                category = "ADMINISTRATOR" if state == "administrator" else "COACH" if "coach" in state else "ATHLETE"
                fields = {"account_category": category, "email_verified_at": timezone.now(), "is_active": not state.startswith("inactive")}
                if category == "ADMINISTRATOR":
                    fields.update(is_staff=True, password=secrets.token_urlsafe(32))
                if category == "ADMINISTRATOR":
                    user = User.objects.create_user(email, **fields)
                else:
                    user = create_public_account(email, category)
                    if state.startswith("inactive"):
                        user.is_active = False
                        user.save(update_fields=["is_active"])
                expected = state in {"athlete", "coach"}
                assert public_account_eligible(user) is expected, "Gateway fixture must represent actual current eligibility."
            for purpose in ("registration", "login"):
                fixtures.append({"sample": sample, "state": state, "purpose": purpose, "email": email})
print(json.dumps(fixtures))

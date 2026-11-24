"""Privileged local layout-test setup, never an OTP/login acceptance substitute.

Executed only through the host's Docker console, not installed as an HTTP route.
Issue an independent session for an already OTP-confirmed synthetic account
created in this019run. Never create/reset/link an account or touch other sessions.
The secret JSON output is consumed privately by the browser fixture, never logs.
"""
import json
import os
import sys
from datetime import datetime

import django

django.setup()
from django.conf import settings
from django.db import connection, transaction
from apps.accounts.models import User
from apps.accounts.services import public_account_eligible
from apps.public_auth.sessions import create_session
from apps.accounts.validation import canonical_phone

if (os.environ.get("FCP_LAYOUT_TEST_SETUP"), os.environ.get("FCP_ENVIRONMENT"),
        os.environ.get("FCP_LOCAL_PROFILE"), connection.settings_dict["NAME"],
        settings.PHONE_DEMO.enabled) != ("1", "demo", "phone-demo", "fcp_phone_demo", True):
    raise RuntimeError("Layout fixture refuses this environment")
role, earliest, mode, fixture_json = sys.argv[1:]
fixture = json.loads(fixture_json)
numbers = fixture.get("synthetic_numbers")
if (fixture.get("purpose") != "local-university-demo-synthetic-only" or not isinstance(numbers, list)
        or not 1 <= len(numbers) <= 512 or len(set(numbers)) != len(numbers)
        or not all(isinstance(number, str) and canonical_phone(number) == number for number in numbers)):
    raise RuntimeError("Explicit controlled layout-test fixture numbers are required")
if role not in {"ATHLETE", "COACH"} or mode not in {"incomplete", "complete"}:
    raise RuntimeError("Only an existing synthetic public account is eligible")
floor = datetime.fromisoformat(earliest)
if floor.tzinfo is None:
    raise RuntimeError("Explicit fixture time boundary required")
with transaction.atomic():
    query = User.objects.select_for_update().filter(account_category=role,
        phone__in=numbers, identity_kind="PHONE_DEMO",
        demo_otp_confirmed_at__isnull=False, email__isnull=True,
        is_staff=False, is_superuser=False, is_active=True,
        created_at__gte=floor)
    query = query.filter(display_name="") if mode == "incomplete" else query.exclude(display_name="")
    user = query.order_by("created_at").first()
    if user is None or not public_account_eligible(user):
        raise RuntimeError("No untouched incomplete account from this019run; never reset data")
    issued = create_session(user)
print(json.dumps({"user_id": str(user.pk), "refresh": issued.refresh}))

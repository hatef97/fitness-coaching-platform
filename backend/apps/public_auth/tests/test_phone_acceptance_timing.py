"""Current-phone response/timing observations, not constant-time certification."""
import json
import hashlib
import secrets
import time
import uuid

import pytest

from apps.accounts.models import User
from apps.accounts.services import create_phone_demo_account
from apps.public_auth.models import OTPChallenge
from tests.test_security import gateway_client
from .phone_helpers import canonical_test_phone
from .test_requests import private_request_configuration


@pytest.mark.django_db
@pytest.mark.parametrize("purpose", ["registration", "login"])
@pytest.mark.parametrize("state", ["missing", "athlete", "coach", "inactive_athlete", "inactive_coach", "administrator"])
def test_current_phone_matrix_records_real_request_timing_and_generic_shape(purpose, state, record_property):
    # The existing browser availability budget is15s (networkBudget.ts), not a
    # new security latency threshold. Three samples are observational only.
    budget_seconds = 15
    states = ["missing", "athlete", "coach", "inactive_athlete", "inactive_coach", "administrator"]
    elapsed = []
    shapes = []
    for sample in range(3):
        phone = canonical_test_phone(f"+989000{states.index(state)}{int(purpose == 'login')}{sample:04d}")
        if state == "administrator":
            # PostgreSQL forbids an Administrator owning a PHONE_DEMO identity;
            # keep that legal invariant and demonstrate public ineligibility.
            User.objects.create_user(f"admin-{uuid.uuid4().hex}@example.test",
                account_category="ADMINISTRATOR", is_staff=True, password=secrets.token_urlsafe(32))
        elif state != "missing":
            user = create_phone_demo_account(phone, "COACH" if "coach" in state else "ATHLETE")
            if state.startswith("inactive"):
                User.objects.filter(pk=user.pk).update(is_active=False)
        count_before = User.objects.count()
        client = gateway_client()
        proof = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
        data = {"phone": phone, **({"role": "ATHLETE"} if purpose == "registration" else {})}
        started = time.perf_counter()
        response = client.post(f"/api/v1/auth/{purpose}/request/", data,
            content_type="application/json", HTTP_X_CSRFTOKEN=proof)
        duration = time.perf_counter() - started
        elapsed.append(round(duration, 6))
        status_ok = response.status_code == 202
        assert status_ok, "Current request matrix did not receive generic acceptance; response body omitted"
        body = response.json()
        code = body.get("demo_otp")
        code_shape = isinstance(code, str) and len(code) == 8 and code.isascii() and code.isdecimal()
        assert code_shape, "Allowlisted real/decoy code shape differs; private value omitted"
        shape = {"fields": sorted(body), "expires_in": body.get("expires_in"),
                 "demo_mode": body.get("demo_mode"), "message": body.get("message"), "code_shape": code_shape}
        shapes.append(shape)
        challenge = OTPChallenge.objects.get(pk=body["challenge_id"])
        eligible = state in {"missing", "administrator"} if purpose == "registration" else state in {"athlete", "coach"}
        assert challenge.eligible is eligible
        assert challenge.mail_payload_ciphertext is None and challenge.delivery_status == "SUPPRESSED"
        assert User.objects.count() == count_before
        assert duration < budget_seconds, "Sample exceeded the existing frontend availability budget"
    assert all(shape == shapes[0] for shape in shapes)
    assert shapes[0]["fields"] == ["challenge_id", "demo_mode", "demo_otp", "expires_in", "message", "resend_after"]
    assert shapes[0]["expires_in"] == 300 and shapes[0]["demo_mode"] is True
    record_property("phone_matrix_observation", json.dumps({"purpose": purpose, "state": state,
        "samples_seconds": elapsed, "budget_seconds": budget_seconds, "code_shape_only": True,
        "generic_shape_sha256": hashlib.sha256(json.dumps(shapes[0], sort_keys=True).encode()).hexdigest(),
        "real_postgresql_redis_api": True, "ownership_verified": False,
        "limits": "Three samples; no statistical constant-time/production/network-gateway latency guarantee"}))

from datetime import datetime
import pytest

from .test_requests import private_request_configuration, request_code
from .phone_helpers import canonical_test_phone
from dataclasses import replace
from config.phone_demo import RequestLimits


@pytest.mark.django_db
def test_request_advertises_configured_cooldown_and_returns_server_retry_on_resend():
    phone = canonical_test_phone()
    accepted = request_code(phone=phone)
    assert accepted.status_code == 202
    assert accepted.json()["resend_after"] == 30
    limited = request_code(phone=phone)
    body = limited.json()
    assert limited.status_code == 429
    assert body["code"] == "RATE_LIMITED" and body["limit_reason"] == "RESEND_COOLDOWN"
    assert int(limited["Retry-After"]) == body["retry_after_seconds"] == 30
    assert 29 <= (datetime.fromisoformat(body["retry_at"]) - datetime.fromisoformat(body["server_time"])).total_seconds() <= 30
    assert not {"demo_otp", "phone", "eligible", "scope", "challenge_id"} & set(body)


@pytest.mark.django_db
def test_actual_api_returns_longest_quota_wait_instead_of_first_cooldown(settings):
    settings.PHONE_DEMO = replace(settings.PHONE_DEMO, request_limits=RequestLimits(30, 1, 1, 1, 1))
    phone = canonical_test_phone()
    assert request_code(phone=phone).status_code == 202
    limited = request_code(phone=phone)
    assert limited.status_code == 429
    assert limited.json()["limit_reason"] == "REQUEST_QUOTA"
    assert limited.json()["retry_after_seconds"] == int(limited["Retry-After"]) == 86400


@pytest.mark.django_db
@pytest.mark.parametrize("existing", [False, True])
def test_quota_response_does_not_expose_account_eligibility(settings, existing):
    from apps.accounts.services import create_phone_demo_account
    settings.PHONE_DEMO = replace(settings.PHONE_DEMO, request_limits=RequestLimits(30, 1, 1, 1, 1))
    target = canonical_test_phone()
    if existing:
        create_phone_demo_account(target, "ATHLETE")
    assert request_code().status_code == 202
    limited = request_code(phone=target)
    assert limited.status_code == 429
    assert set(limited.json()) == {"code", "message", "request_id", "retry_after_seconds", "retry_at", "server_time", "limit_reason"}
    assert limited.json()["code"] == "RATE_LIMITED"
    assert limited.json()["limit_reason"] == "REQUEST_QUOTA" and limited.json()["retry_after_seconds"] == 86400


def test_documented_retry_header_matches_current_schema():
    import json
    from tests.test_security import gateway_client
    schema = json.loads(gateway_client().get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json").content)
    for path in ["/api/v1/auth/registration/request/", "/api/v1/auth/login/request/",
                 "/api/v1/auth/session/registration/verify/", "/api/v1/auth/session/login/verify/"]:
        assert schema["paths"][path]["post"]["responses"]["429"]["headers"]["Retry-After"]["schema"]["type"] == "integer"

"""Public session authority stays distinct from OTP delivery/limiter dependencies."""
import pytest

from apps.public_auth.tests.test_registration_verification import (
    private_verification_configuration, issue_registration, verify,
)
from apps.public_auth.tests.test_refresh import refresh


@pytest.mark.django_db(transaction=True)
def test_unavailable_otp_limiter_blocks_new_requests_but_does_not_replace_postgresql_session_authority(settings):
    from apps.public_auth.models import PublicSession
    client, csrf, pending = issue_registration()
    authenticated = verify(client, csrf, pending)
    assert authenticated.status_code == 201
    before = PublicSession.objects.values().get()
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    settings.REDIS_URL = "redis://127.0.0.1:63999/0"
    requested = client.post("/api/v1/auth/login/request/", {"phone": pending["phone"]},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
    assert requested.status_code == 503 and requested.json()["code"] == "SERVICE_UNAVAILABLE"
    assert "fcp_refresh" not in requested.cookies
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + authenticated.json()["access_token"]).status_code == 200
    restored = refresh(client, csrf)
    assert restored.status_code == 200 and "fcp_refresh" not in restored.cookies
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + restored.json()["access_token"]).status_code == 200
    assert PublicSession.objects.values().get() == before

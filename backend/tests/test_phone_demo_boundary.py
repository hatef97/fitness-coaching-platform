import pytest
from django.test import override_settings

from config.phone_demo import PhoneDemo
from tests.test_security import gateway_client


@override_settings(PHONE_DEMO=PhoneDemo(True, frozenset({"+989000000001"})))
@pytest.mark.parametrize("client", ["192.0.2.10", "172.29.194.128", "172.29.193.1"])
def test_phone_demo_api_rejects_nonloopback_ingress_after_trusted_gateway_resolution(client):
    response = gateway_client().get("/api/v1/auth/csrf/", HTTP_X_FCP_CLIENT_IP=client)
    assert response.status_code == 403
    assert response.json()["code"] == "DEMO_LOCAL_ONLY"
    assert "no-store" in response.headers["Cache-Control"]


@override_settings(PHONE_DEMO=PhoneDemo(True, frozenset({"+989000000001"})))
def test_claimed_loopback_cannot_bypass_the_trusted_transport_peer_boundary():
    response = gateway_client().get("/api/v1/auth/csrf/", REMOTE_ADDR="192.0.2.100",
        HTTP_X_FCP_CLIENT_IP="127.0.0.1")
    assert response.status_code == 400 and response.json()["code"] == "GATEWAY_REQUIRED"

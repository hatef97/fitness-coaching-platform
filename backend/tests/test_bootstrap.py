from django.test import Client


def test_browser_can_acquire_masked_csrf_without_account_or_database():
    response = Client(enforce_csrf_checks=True).get(
        "/api/v1/auth/csrf/", HTTP_HOST="localhost:8080",
        HTTP_X_FCP_CLIENT_IP="192.0.2.10", HTTP_X_FORWARDED_PROTO="http",
    )
    assert response.status_code == 200
    token = response.json()["csrfToken"]
    assert len(token) == 64
    assert token.isalnum()
    cookie = response.cookies["fcp_csrf"]
    assert cookie["httponly"]
    assert cookie["samesite"] == "Strict"
    assert cookie["path"] == "/"
    assert "no-store" in response.headers["Cache-Control"]
    assert set(response.json()) == {"csrfToken"}


def test_untrusted_gateway_response_is_not_cached():
    response = Client().get(
        "/api/v1/auth/csrf/", REMOTE_ADDR="203.0.113.1",
        HTTP_X_FCP_CLIENT_IP="192.0.2.10", HTTP_X_FORWARDED_PROTO="http",
    )
    assert response.status_code == 400
    assert "no-store" in response.headers.get("Cache-Control", "")

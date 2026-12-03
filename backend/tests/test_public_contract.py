import json

from tests.test_security import gateway_client


def test_protected_public_api_returns_bearer_challenge_without_authorization():
    response = gateway_client().get("/api/v1/me/")
    assert response.status_code == 401
    assert response.json()["code"] == "SESSION_INVALID"
    assert response["WWW-Authenticate"] == "Bearer"


def test_openapi_documents_actual_csrf_and_registration_request_contracts():
    response = gateway_client().get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
    assert response.status_code == 200
    schema = json.loads(response.content)
    assert schema["openapi"] == "3.1.0"
    assert schema["info"]["title"] == "Hamghadam Fitness Coaching Platform — Phase 2"
    assert schema["info"]["version"] == "0.2.0-candidate"
    assert "/api/v1/auth/csrf/" in schema["paths"]
    operation = schema["paths"]["/api/v1/auth/registration/request/"]["post"]
    assert set(operation["responses"]) >= {"202", "400", "403", "429", "503"}
    verification = schema["paths"]["/api/v1/auth/session/registration/verify/"]["post"]
    assert set(verification["responses"]) >= {"201", "400", "403", "429", "503"}
    login = schema["paths"]["/api/v1/auth/session/login/verify/"]["post"]
    assert set(login["responses"]) >= {"200", "400", "403", "429", "503"}
    assert "201" not in login["responses"]
    assert schema["paths"]["/api/v1/me/"]["get"]["security"] == [{"PublicBearer": []}]
    assert schema["components"]["securitySchemes"]["PublicBearer"]["scheme"] == "bearer"


def test_malformed_json_does_not_disclose_parser_exception_details():
    client = gateway_client()
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    response = client.post("/api/v1/auth/registration/request/", "{", content_type="application/json", HTTP_X_CSRFTOKEN=token)
    assert response.status_code == 400
    assert "field_errors" not in response.json()
    assert "JSON parse error" not in response.content.decode()

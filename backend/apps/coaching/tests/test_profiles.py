import json
import secrets
from uuid import uuid4

import pytest
from django.core.management import call_command

from apps.accounts.models import User
from apps.public_auth.tests.test_registration_verification import (
    issue_registration, verify, private_verification_configuration,
)
from tests.test_security import gateway_client


@pytest.fixture
def demo_operator(tmp_path, monkeypatch, settings):
    from django.contrib.auth.hashers import make_password
    settings.FCP_OPERATIONS_ENABLED = True
    credential = secrets.token_urlsafe(32)
    store = tmp_path / "operators.json"
    store.write_text(json.dumps({"version": 1, "operators": [{"id": "synthetic-operator",
        "credential_hash": make_password(credential), "permissions": ["provision_demo_coach"]}]}))
    monkeypatch.setenv("OPERATOR_AUTHORIZATION_STORE_FILE", str(store))
    monkeypatch.setattr("getpass.getpass", lambda *args, **kwargs: credential)


def coach_browser():
    client, csrf, pending = issue_registration("COACH")
    issued = verify(client, csrf, pending)
    headers = {"HTTP_AUTHORIZATION": "Bearer " + issued.json()["access_token"]}
    csrf = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    client.patch("/api/v1/me/profile/", {"display_name": "Synthetic Coach"},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **headers)
    return client, csrf, headers, issued.json()["account"]["id"]


@pytest.mark.django_db(transaction=True)
def test_unverified_owned_profile_is_editable_but_never_public_until_controlled_provision(demo_operator):
    client, csrf, headers, user_id = coach_browser()
    own = client.get("/api/v1/coach/professional-profile/", **headers)
    assert own.status_code == 200 and own.json()["eligibility"] == "UNVERIFIED"
    changed = client.patch("/api/v1/coach/professional-profile/", {
        "introduction": "Synthetic introduction", "specialties": ["TRAINING"],
        "collaboration_conditions": "Synthetic collaboration terms",
    }, content_type="application/json", HTTP_X_CSRFTOKEN=csrf,
        HTTP_IF_MATCH='"0"', HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    assert changed.status_code == 200
    assert gateway_client().get("/api/v1/coaches/").json()["items"] == []
    call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="synthetic-operator", confirm_synthetic=True)
    listing = gateway_client().get("/api/v1/coaches/")
    assert len(listing.json()["items"]) == 1
    card = listing.json()["items"][0]
    assert card["qualification_provenance"]["kind"] == "DEMO_CONTROLLED"
    detail = gateway_client().get(f'/api/v1/coaches/{card["id"]}/')
    assert detail.status_code == 200 and detail.json()["introduction"] == "Synthetic introduction"
    assert detail.json()["packages"] == []
    assert not ({"phone", "email", "rating", "provisioned_by"} & set(detail.json()))
    assert not User.objects.get(pk=user_id).coach_profile.credential_verified


@pytest.mark.django_db(transaction=True)
def test_revocation_or_account_deactivation_hides_list_and_direct_detail(demo_operator):
    client, csrf, headers, user_id = coach_browser()
    call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="synthetic-operator", confirm_synthetic=True)
    card = gateway_client().get("/api/v1/coaches/").json()["items"][0]
    User.objects.filter(pk=user_id).update(is_active=False)
    assert gateway_client().get("/api/v1/coaches/").json()["items"] == []
    assert gateway_client().get(f'/api/v1/coaches/{card["id"]}/').status_code == 404
    User.objects.filter(pk=user_id).update(is_active=True)
    call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="synthetic-operator", confirm_synthetic=True, revoke=True)
    assert gateway_client().get(f'/api/v1/coaches/{card["id"]}/').status_code == 404


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("forged", [{"eligibility": "DEMO_ELIGIBLE"}, {"coach_id": str(uuid4())},
    {"phone": "+989000000001"}, {"specialties": ["SUPPLEMENTS"]}, {"introduction": "\ud800"}])
def test_owned_edits_reject_identity_eligibility_and_invalid_fields(forged):
    client, csrf, headers, _ = coach_browser()
    response = client.patch("/api/v1/coach/professional-profile/", forged,
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf, HTTP_IF_MATCH='"0"',
        HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    assert response.status_code == 400
    assert client.get("/api/v1/coach/professional-profile/", **headers).json()["eligibility"] == "UNVERIFIED"


@pytest.mark.django_db(transaction=True)
def test_professional_edit_requires_csrf_current_revision_and_matching_role():
    client, csrf, headers, _ = coach_browser()
    body = {"introduction": "Synthetic profile"}
    assert client.patch("/api/v1/coach/professional-profile/", body, content_type="application/json", **headers).status_code == 403
    assert client.patch("/api/v1/coach/professional-profile/", body, content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **headers).status_code == 428
    other, token, pending = issue_registration("ATHLETE")
    issued = verify(other, token, pending)
    bearer = {"HTTP_AUTHORIZATION": "Bearer " + issued.json()["access_token"]}
    assert other.get("/api/v1/coach/professional-profile/", **bearer).status_code == 403


@pytest.mark.django_db(transaction=True)
def test_provisioning_requires_operator_permission_and_synthetic_context(demo_operator, monkeypatch):
    from django.core.management.base import CommandError
    client, csrf, headers, user_id = coach_browser()
    with pytest.raises(CommandError):
        call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="synthetic-operator")
    with pytest.raises(CommandError):
        call_command("provision_phase2_demo_coach", user_id=uuid4(), operator_id="synthetic-operator", confirm_synthetic=True)
    monkeypatch.setattr("getpass.getpass", lambda *args, **kwargs: "incorrect-synthetic-secret")
    with pytest.raises(CommandError):
        call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="synthetic-operator", confirm_synthetic=True)
    assert gateway_client().get("/api/v1/coaches/").json()["items"] == []


@pytest.mark.django_db(transaction=True)
def test_each_eligibility_audit_keeps_its_verified_operator(demo_operator, monkeypatch):
    import os
    from pathlib import Path
    from django.contrib.auth.hashers import make_password
    from apps.security_audit.models import Event
    _, _, _, user_id = coach_browser()
    call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="synthetic-operator", confirm_synthetic=True)
    granted = Event.objects.get(action="P2_COACH_PROVISIONED")
    assert granted.operator_id == "synthetic-operator"
    credential = secrets.token_urlsafe(32)
    store = Path(os.environ["OPERATOR_AUTHORIZATION_STORE_FILE"])
    current = json.loads(store.read_text())
    current["operators"].append({"id": "second-synthetic-operator", "credential_hash": make_password(credential),
        "permissions": ["provision_demo_coach"]})
    store.write_text(json.dumps(current))
    monkeypatch.setattr("getpass.getpass", lambda *args, **kwargs: credential)
    call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="second-synthetic-operator", confirm_synthetic=True, revoke=True)
    assert Event.objects.get(action="P2_COACH_ELIGIBILITY_REVOKED").operator_id == "second-synthetic-operator"
    granted.refresh_from_db()
    assert granted.operator_id == "synthetic-operator"


@pytest.mark.django_db(transaction=True)
def test_directory_cursor_uses_stable_creation_and_uuid_order(demo_operator):
    from apps.coaching.models import CoachOffering
    expected = []
    for _ in range(2):
        _, _, _, user_id = coach_browser()
        call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="synthetic-operator", confirm_synthetic=True)
        expected.append(CoachOffering.objects.get(coach_profile__user_id=user_id))
    expected.sort(key=lambda row: (row.created_at, row.pk))
    first = gateway_client().get("/api/v1/coaches/?limit=1").json()
    assert first["items"][0]["id"] == str(expected[0].pk)
    from urllib.parse import urlencode
    second = gateway_client().get("/api/v1/coaches/?" + urlencode({"limit": 1, "cursor": first["next_cursor"]})).json()
    assert second["items"][0]["id"] == str(expected[1].pk) and second["next_cursor"] is None


@pytest.mark.django_db(transaction=True)
def test_catalog_database_outage_returns_safe_service_unavailable():
    from unittest.mock import patch
    from django.db import OperationalError
    with patch("django.db.backends.utils.CursorWrapper.execute", side_effect=OperationalError("synthetic private diagnostic")):
        response = gateway_client().get("/api/v1/coaches/")
    assert response.status_code == 503
    assert response.json()["code"] == "SERVICE_UNAVAILABLE"
    assert "synthetic private diagnostic" not in response.content.decode()

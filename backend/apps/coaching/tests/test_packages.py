from uuid import uuid4

import pytest
from django.core.management import call_command
from apps.accounts.models import User

from .test_profiles import coach_browser, demo_operator, private_verification_configuration
from tests.test_security import gateway_client


@pytest.mark.django_db(transaction=True)
def test_owned_package_creation_has_exact_money_and_public_availability(demo_operator):
    client, csrf, headers, user_id = coach_browser()
    body = {"title": "Synthetic online training", "description": "Synthetic terms",
        "service_type": "TRAINING", "duration_days": 30, "price_toman": "100000",
        "revision_count": 2, "is_available": True}
    created = client.post("/api/v1/coach/packages/", body, content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf, HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    assert created.status_code == 201
    package = created.json()
    assert package["price_irr"] == "1000000" and package["price_toman"] == "100000"
    assert package["currency"] == "IRR"
    call_command("provision_phase2_demo_coach", user_id=user_id, operator_id="synthetic-operator", confirm_synthetic=True)
    public = gateway_client().get(f'/api/v1/coaches/{package["coach_id"]}/')
    assert public.json()["packages"][0]["id"] == package["id"]
    assert gateway_client().get("/api/v1/coaches/?service_type=TRAINING").json()["items"][0]["id"] == package["coach_id"]
    changed = client.patch(f'/api/v1/coach/packages/{package["id"]}/', {"is_available": False},
        content_type="application/json", HTTP_X_CSRFTOKEN=csrf, HTTP_IF_MATCH='"0"',
        HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    assert changed.status_code == 200 and changed.json()["id"] == package["id"]
    assert gateway_client().get(f'/api/v1/coaches/{package["coach_id"]}/').json()["packages"] == []
    assert client.get(f'/api/v1/coach/packages/{package["id"]}/', **headers).status_code == 200


def terms(**changes):
    return {"title": "Synthetic package", "description": "Synthetic package terms", "service_type": "TRAINING",
        "duration_days": 30, "price_toman": "100000", "revision_count": 2, "is_available": True, **changes}


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("invalid", [{"price_toman": 100000}, {"price_toman": "1.5"}, {"price_toman": "0"},
    {"price_toman": "-1"}, {"price_toman": "1e5"}, {"price_toman": "922337203685477581"},
    {"duration_days": 1.5}, {"duration_days": True}, {"duration_days": 2147483647},
    {"revision_count": -1}, {"revision_count": True}, {"service_type": "SUPPLEMENTS"},
    {"is_available": 1}, {"coach_id": str(uuid4())}, {"currency": "USD"}])
def test_invalid_or_forged_package_terms_do_not_create_an_offer(invalid):
    from apps.coaching.models import ServicePackage
    client, csrf, headers, _ = coach_browser()
    response = client.post("/api/v1/coach/packages/", terms(**invalid), content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf, HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    assert response.status_code == 400
    assert not ServicePackage.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_large_integer_money_and_same_key_replay_are_exact():
    from apps.coaching.models import ServicePackage
    client, csrf, headers, _ = coach_browser()
    key = str(uuid4())
    body = terms(price_toman="9007199254740993")
    arguments = dict(content_type="application/json", HTTP_X_CSRFTOKEN=csrf, HTTP_IDEMPOTENCY_KEY=key, **headers)
    first = client.post("/api/v1/coach/packages/", body, **arguments)
    again = client.post("/api/v1/coach/packages/", body, **arguments)
    assert first.status_code == again.status_code == 201
    assert first.json()["price_irr"] == "90071992547409930"
    assert first.json()["id"] == again.json()["id"] and ServicePackage.objects.count() == 1
    assert client.post("/api/v1/coach/packages/", {**body, "price_toman": "1000"}, **arguments).status_code == 409


@pytest.mark.django_db(transaction=True)
def test_package_owner_and_identity_remain_fixed_through_edits_and_sql_attempts():
    from django.db import IntegrityError, transaction
    from apps.coaching.models import CoachOffering, ServicePackage
    client, csrf, headers, _ = coach_browser()
    response = client.post("/api/v1/coach/packages/", terms(), content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf, HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    package = response.json()
    other, other_csrf, other_headers, other_id = coach_browser()
    assert other.get(f'/api/v1/coach/packages/{package["id"]}/', **other_headers).status_code == 404
    denied = other.patch(f'/api/v1/coach/packages/{package["id"]}/', {"title": "forged update"},
        content_type="application/json", HTTP_X_CSRFTOKEN=other_csrf, HTTP_IF_MATCH='"0"',
        HTTP_IDEMPOTENCY_KEY=str(uuid4()), **other_headers)
    assert denied.status_code == 404
    assert client.delete(f'/api/v1/coach/packages/{package["id"]}/', HTTP_X_CSRFTOKEN=csrf, **headers).status_code == 405
    other_offering = CoachOffering.objects.create(coach_profile=User.objects.get(pk=other_id).coach_profile)
    with pytest.raises(IntegrityError), transaction.atomic():
        ServicePackage.objects.filter(pk=package["id"]).update(offering=other_offering)
    with pytest.raises(IntegrityError), transaction.atomic():
        ServicePackage.objects.filter(pk=package["id"]).update(price_irr=1)
    assert client.get(f'/api/v1/coach/packages/{package["id"]}/', **headers).json()["title"] == "Synthetic package"


@pytest.mark.django_db(transaction=True)
def test_concurrent_creations_with_one_key_commit_one_package():
    from concurrent.futures import ThreadPoolExecutor
    from copy import copy
    from django.db import connections
    from apps.coaching.models import ServicePackage
    client, csrf, headers, _ = coach_browser()
    key = str(uuid4())

    def create(_):
        browser = gateway_client()
        browser.cookies = copy(client.cookies)
        try:
            response = browser.post("/api/v1/coach/packages/", terms(), content_type="application/json",
                HTTP_X_CSRFTOKEN=csrf, HTTP_IDEMPOTENCY_KEY=key, **headers)
            return response.status_code, response.json()["id"]
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(create, range(2)))
    assert [status for status, _ in results] == [201, 201]
    assert len({identifier for _, identifier in results}) == 1
    assert ServicePackage.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_edits_require_one_current_revision():
    from concurrent.futures import ThreadPoolExecutor
    from copy import copy
    from django.db import connections
    client, csrf, headers, _ = coach_browser()
    created = client.post("/api/v1/coach/packages/", terms(), content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf, HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers).json()

    def change(price):
        browser = gateway_client()
        browser.cookies = copy(client.cookies)
        try:
            response = browser.patch(f'/api/v1/coach/packages/{created["id"]}/', {"price_toman": price},
                content_type="application/json", HTTP_X_CSRFTOKEN=csrf,
                HTTP_IDEMPOTENCY_KEY=str(uuid4()), HTTP_IF_MATCH='"0"', **headers)
            return response.status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(change, ["200000", "300000"]))
    assert sorted(statuses) == [200, 409]
    current = client.get(f'/api/v1/coach/packages/{created["id"]}/', **headers).json()
    assert current["revision"] == 1 and current["price_irr"] in {"2000000", "3000000"}


def test_openapi_exposes_required_package_mutation_headers():
    schema = gateway_client().get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json").json()
    create = schema["paths"]["/api/v1/coach/packages/"]["post"]
    update = schema["paths"]["/api/v1/coach/packages/{package_id}/"]["patch"]
    assert {item["name"] for item in create["parameters"] if item.get("required")} >= {"X-CSRFToken", "Idempotency-Key"}
    assert {item["name"] for item in update["parameters"] if item.get("required")} >= {"X-CSRFToken", "Idempotency-Key", "If-Match"}

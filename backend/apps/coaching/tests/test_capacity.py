from uuid import uuid4

import pytest

from .test_profiles import coach_browser, private_verification_configuration


@pytest.mark.django_db(transaction=True)
def test_coach_owns_one_versioned_shared_capacity_and_retries_once():
    client, csrf, headers, _ = coach_browser()
    initial = client.get('/api/v1/coach/capacity/', **headers)
    assert initial.status_code == 200
    assert initial.json()['limit'] == initial.json()['occupied'] == 0
    key = str(uuid4())
    args = dict(content_type='application/json', HTTP_X_CSRFTOKEN=csrf,
        HTTP_IF_MATCH='"0"', HTTP_IDEMPOTENCY_KEY=key, **headers)
    saved = client.patch('/api/v1/coach/capacity/', {'limit': 3}, **args)
    assert saved.status_code == 200
    assert saved.json()['limit'] == saved.json()['effective_available'] == 3
    assert saved.json()['revision'] == 1
    assert client.patch('/api/v1/coach/capacity/', {'limit': 3}, **args).json()['revision'] == 1
    assert client.patch('/api/v1/coach/capacity/', {'limit': 4}, **{**args, 'HTTP_IDEMPOTENCY_KEY': str(uuid4())}).status_code == 409


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('body', [{'limit': -1}, {'limit': True}, {'limit': 1.5}, {'limit': '2'},
    {'limit': 2147483648}, {'occupied': 0}, {'limit': 1, 'coach_id': str(uuid4())}])
def test_invalid_or_forged_capacity_changes_fail(body):
    client, csrf, headers, _ = coach_browser()
    result = client.patch('/api/v1/coach/capacity/', body, content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf, HTTP_IF_MATCH='"0"', HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    assert result.status_code == 400
    assert client.get('/api/v1/coach/capacity/', **headers).json()['limit'] == 0


@pytest.mark.django_db(transaction=True)
def test_capacity_is_owner_scoped_and_requires_role_session_and_csrf():
    from apps.public_auth.tests.test_registration_verification import issue_registration, verify
    from tests.test_security import gateway_client
    client, csrf, headers, _ = coach_browser()
    assert client.patch('/api/v1/coach/capacity/', {'limit': 1}, content_type='application/json',
        HTTP_IF_MATCH='"0"', HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers).status_code == 403
    assert gateway_client().get('/api/v1/coach/capacity/').status_code == 401
    athlete, token, pending = issue_registration('ATHLETE')
    issued = verify(athlete, token, pending)
    assert athlete.get('/api/v1/coach/capacity/', HTTP_AUTHORIZATION='Bearer '+issued.json()['access_token']).status_code == 403
    other, _, other_headers, _ = coach_browser()
    client.patch('/api/v1/coach/capacity/', {'limit': 5}, content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf, HTTP_IF_MATCH='"0"', HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    assert other.get('/api/v1/coach/capacity/', **other_headers).json()['limit'] == 0

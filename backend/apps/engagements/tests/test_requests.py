import base64
import secrets
from uuid import uuid4

import pytest
from django.core.management import call_command

from apps.coaching.tests.test_profiles import coach_browser, demo_operator, private_verification_configuration
from apps.public_auth.tests.test_registration_verification import issue_registration, verify


@pytest.fixture
def assessment_keys(tmp_path, monkeypatch):
    for variable, filename in [('FCP_ASSESSMENT_KEY_FILE', 'assessment_key'), ('FCP_BACKUP_KEY_FILE', 'backup_key')]:
        path = tmp_path/filename
        path.write_text(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip('='))
        monkeypatch.setenv(variable, str(path))
    monkeypatch.setenv('FCP_DATA_ENVIRONMENT_ID', 'synthetic-request-test')


def request_scenario():
    coach, csrf, headers, coach_id = coach_browser()
    coach.patch('/api/v1/coach/capacity/', {'limit': 2}, content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf, HTTP_IF_MATCH='"0"', HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    call_command('provision_phase2_demo_coach', user_id=coach_id, operator_id='synthetic-operator', confirm_synthetic=True)
    package = coach.post('/api/v1/coach/packages/', {'title': 'Synthetic training package', 'description': 'Synthetic terms',
        'service_type': 'TRAINING', 'duration_days': 30, 'price_toman': '100000', 'revision_count': 2, 'is_available': True},
        content_type='application/json', HTTP_X_CSRFTOKEN=csrf, HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers).json()
    offering = coach.get('/api/v1/coach/professional-profile/', **headers).json()
    athlete, csrf, pending = issue_registration('ATHLETE')
    issued = verify(athlete, csrf, pending)
    athlete_headers = {'HTTP_AUTHORIZATION': 'Bearer '+issued.json()['access_token']}
    csrf = athlete.get('/api/v1/auth/csrf/').json()['csrfToken']
    athlete.patch('/api/v1/me/profile/', {'display_name': 'Synthetic Athlete'},
        content_type='application/json', HTTP_X_CSRFTOKEN=csrf, **athlete_headers)
    payload = {'package_id': package['id'], 'package_revision': package['revision'], 'offering_revision': offering['revision'],
        'initial_assessment': {'age_years': 25, 'height_cm': '175.5', 'weight_kg': '72',
            'goal': 'Synthetic fitness goal', 'training_level': 'BEGINNER', 'experience_text': 'Synthetic beginner',
            'training_location': 'Synthetic home', 'equipment': ['Synthetic mat'], 'available_days': [0, 2, 4]},
        'consent': {'confirmed': True, 'notice_version': 1, 'scope': 'INITIAL'}}
    return athlete, csrf, athlete_headers, coach, headers, payload


@pytest.mark.django_db(transaction=True)
def test_request_snapshots_terms_and_only_associated_coach_reads_consented_initial(demo_operator, assessment_keys):
    athlete, csrf, headers, coach, coach_headers, payload = request_scenario()
    args = dict(content_type='application/json', HTTP_X_CSRFTOKEN=csrf, HTTP_IDEMPOTENCY_KEY=str(uuid4()), **headers)
    submitted = athlete.post('/api/v1/athlete/engagements/', payload, **args)
    assert submitted.status_code == 201
    result = submitted.json()
    assert result['effective_state'] == 'REQUESTED'
    assert result['commercial_terms']['price_irr'] == '1000000'
    assert result['commercial_terms']['duration_days'] == 30
    assert athlete.post('/api/v1/athlete/engagements/', payload, **args).json()['id'] == result['id']
    reviewed = coach.get(f'/api/v1/engagements/{result["id"]}/assessment/', **coach_headers)
    assert reviewed.status_code == 200
    assert reviewed.json()['sections'][0]['payload']['goal'] == 'Synthetic fitness goal'
    assert len(reviewed.json()['sections']) == 1


@pytest.mark.django_db(transaction=True)
def test_deactivation_then_reactivation_does_not_restore_prior_private_access(demo_operator, assessment_keys):
    from apps.accounts.models import User
    athlete, csrf, headers, coach, coach_headers, payload = request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    owner=athlete.get('/api/v1/me/',**headers).json()['id']
    User.objects.filter(pk=owner).update(is_active=False)
    assert coach.get(f'/api/v1/engagements/{submitted["id"]}/assessment/',**coach_headers).status_code == 403
    User.objects.filter(pk=owner).update(is_active=True)
    result=athlete.get(f'/api/v1/engagements/{submitted["id"]}/',**headers).json()
    assert result['effective_state']=='CANCELLED'
    assert coach.get(f'/api/v1/engagements/{submitted["id"]}/assessment/',**coach_headers).status_code == 403


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('invalid',[{'age_years':True},{'height_cm':'0'},{'weight_kg':'NaN'},
    {'height_cm':175},{'goal':''},{'available_days':[0,0]},{'available_days':[False]},
    {'available_days':[]},{'activity_level':'HIGH'},{'injuries':'Not initial content'},
    {'training_level':'EXPERT'},{'food_budget_toman':-1},{'blood_type':'O+'}])
def test_invalid_service_schema_never_creates_request_or_assessment(invalid,demo_operator,assessment_keys):
    from apps.engagements.models import Engagement
    from apps.assessments.models import AssessmentSection
    athlete,csrf,headers,_,_,body=request_scenario()
    body['initial_assessment'].update(invalid)
    response=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert response.status_code==400
    assert not Engagement.objects.exists() and not AssessmentSection.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_request_and_assessment_have_no_cross_account_or_role_bypass(demo_operator,assessment_keys):
    from apps.coaching.tests.test_profiles import coach_browser
    athlete,csrf,headers,_,_,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    unrelated,other_csrf,other_headers,_=coach_browser()
    for suffix in ['', 'assessment/']:
        assert unrelated.get(f'/api/v1/engagements/{submitted["id"]}/{suffix}',**other_headers).status_code==404
    assert unrelated.get('/api/v1/coach/engagements/',**other_headers).json()['items']==[]
    denied=unrelated.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=other_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**other_headers)
    assert denied.status_code==403 and denied.json()['code']=='ROLE_FORBIDDEN'
    assert athlete.patch(f'/api/v1/engagements/{submitted["id"]}/assessment/',{'goal':'replacement'},content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,**headers).status_code==405


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('age',[17,17.0])
def test_underage_declaration_closes_requests_without_ending_phase1_account(age,demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    body['initial_assessment']['age_years']=age
    denied=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert denied.status_code==403 and denied.json()['code']=='UNDERAGE_PARTICIPATION'
    assert athlete.get('/api/v1/me/',**headers).status_code==200
    assert athlete.get(f'/api/v1/engagements/{submitted["id"]}/',**headers).json()['effective_state']=='CANCELLED'
    assert coach.get(f'/api/v1/engagements/{submitted["id"]}/assessment/',**coach_headers).status_code==403


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('same_key',[True,False])
def test_simultaneous_request_submission_has_one_committed_initial_consent(same_key,demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.engagements.models import Engagement
    from apps.assessments.models import ConsentGrant
    from apps.coaching.models import CoachOffering
    from tests.test_security import gateway_client
    athlete,csrf,headers,_,_,body=request_scenario()
    keys=[str(uuid4()),str(uuid4())]
    if same_key:keys[1]=keys[0]
    ready=Barrier(2)
    def send(key):
        try:
            client=gateway_client();client.cookies=athlete.cookies.copy()
            ready.wait(timeout=5)
            response=client.post('/api/v1/athlete/engagements/',body,content_type='application/json',
                HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=key,**headers)
            return response.status_code,response.json()
        finally:connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(send,keys))
    assert sorted(status for status,_ in results)==([201,201] if same_key else [201,409])
    assert Engagement.objects.count()==ConsentGrant.objects.filter(revoked_at__isnull=True).count()==1
    assert CoachOffering.objects.get(engagements__isnull=False).occupied_count==0


@pytest.mark.django_db(transaction=True)
def test_current_consent_and_offer_revisions_are_required(demo_operator,assessment_keys):
    from apps.engagements.models import Engagement
    athlete,csrf,headers,_,_,body=request_scenario()
    def send(payload):return athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    for consent in [{'confirmed':False,'notice_version':1,'scope':'INITIAL'},
            {'confirmed':True,'notice_version':2,'scope':'INITIAL'}, {'confirmed':1,'notice_version':1,'scope':'INITIAL'}]:
        assert send({**body,'consent':consent}).status_code==400
    assert send({**body,'offering_revision':0}).status_code==409
    assert send({**body,'package_revision':1}).status_code==409
    assert not Engagement.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_committed_request_replays_after_selected_package_is_deactivated(demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    key=str(uuid4())
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=key,**headers)
    first=athlete.post('/api/v1/athlete/engagements/',body,**args)
    assert first.status_code==201
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    changed=coach.patch(f'/api/v1/coach/packages/{body["package_id"]}/',{'is_available':False},
        content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IF_MATCH='"0"',
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
    assert changed.status_code==200
    replay=athlete.post('/api/v1/athlete/engagements/',body,**args)
    assert replay.status_code==201
    assert replay.json()['id']==first.json()['id']


@pytest.mark.django_db(transaction=True)
def test_first_integral_float_underage_declaration_cannot_publish_initial_assessment(demo_operator,assessment_keys):
    from apps.engagements.models import Engagement
    from apps.assessments.models import ConsentGrant
    athlete,csrf,headers,_,_,body=request_scenario()
    body['initial_assessment']['age_years']=17.0
    response=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert response.status_code==403 and response.json()['code']=='UNDERAGE_PARTICIPATION'
    assert not Engagement.objects.exists() and not ConsentGrant.objects.exists()

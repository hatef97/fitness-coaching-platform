from datetime import timedelta
from uuid import uuid4

import pytest

from .test_requests import request_scenario, assessment_keys, demo_operator, private_verification_configuration


@pytest.mark.django_db(transaction=True)
def test_coach_acceptance_reserves_one_slot_and_freezes_one_invoice(demo_operator,assessment_keys):
    from django.utils.dateparse import parse_datetime
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
    response=coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},**args)
    assert response.status_code==200
    accepted=response.json()
    assert accepted['effective_state']=='ACCEPTED'
    assert parse_datetime(accepted['payment_due_at'])-parse_datetime(accepted['accepted_at'])==timedelta(hours=48)
    assert accepted['financial']['invoice_amount_irr']=='1000000'
    assert accepted['financial']['payment_status']=='UNPAID'
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==1
    repeated=coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},**args)
    assert repeated.json()['financial']['invoice_id']==accepted['financial']['invoice_id']
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==1


@pytest.mark.django_db(transaction=True)
def test_issued_invoice_cannot_be_repriced_or_deleted_through_sql(demo_operator,assessment_keys):
    from django.db import IntegrityError, transaction
    from apps.finance.models import Invoice
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    assert coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},content_type='application/json',
        HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code==200
    invoice=Invoice.objects.get(engagement_id=submitted['id'])
    with pytest.raises(IntegrityError),transaction.atomic():Invoice.objects.filter(pk=invoice.pk).update(amount_irr=2000000)
    with pytest.raises(IntegrityError),transaction.atomic():Invoice.objects.filter(pk=invoice.pk).delete()


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('action,expected_state',[('reject','REJECTED'),('withdraw','CANCELLED'),('cancel','CANCELLED')])
def test_unpaid_closure_revokes_initial_access_and_preserves_history(action,expected_state,demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    version=0
    if action=='cancel':
        assert coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},content_type='application/json',
            HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code==200
        version=1
    client,token,actor_headers=(coach,coach_csrf,coach_headers) if action=='reject' else (athlete,csrf,headers)
    payload={'expected_revision':version}
    if action!='withdraw':payload.update(reason_code='USER_REASON',reason_text='Synthetic non-medical explanation')
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=token,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**actor_headers)
    response=client.post(f'/api/v1/engagements/{submitted["id"]}/{action}/',payload,**args)
    assert response.status_code==200 and response.json()['effective_state']==expected_state
    assert client.post(f'/api/v1/engagements/{submitted["id"]}/{action}/',payload,**args).json()['effective_state']==expected_state
    assert coach.get(f'/api/v1/engagements/{submitted["id"]}/assessment/',**coach_headers).status_code==403
    assert athlete.get(f'/api/v1/engagements/{submitted["id"]}/assessment/',**headers).status_code==200
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0
    renewed=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert renewed.status_code==201 and renewed.json()['id']!=submitted['id']


def move_synthetic_deadline(engagement_id, *, state, remaining_seconds=-1):
    """Test-owner fixture only: age isolated synthetic history, then restore guards.

    Production clock/constraints remain unchanged during the operation under test.
    """
    from django.db import connection, transaction
    from apps.engagements.commands import database_now
    from apps.engagements.models import WorkItem
    due=database_now()+timedelta(seconds=remaining_seconds)
    accepted=due-timedelta(hours=48) if state=='ACCEPTED' else None
    requested=accepted-timedelta(hours=1) if accepted else due-timedelta(hours=72)
    with transaction.atomic(),connection.cursor() as cursor:
        cursor.execute('ALTER TABLE engagements_engagement DISABLE TRIGGER engagement_guard')
        cursor.execute('ALTER TABLE engagements_engagement DISABLE TRIGGER engagement_history_guard')
        cursor.execute('UPDATE engagements_engagement SET requested_at=%s,response_due_at=%s,accepted_at=%s,payment_due_at=%s WHERE id=%s',
            [requested,requested+timedelta(hours=72),accepted,due if accepted else None,engagement_id])
        cursor.execute('SET CONSTRAINTS ALL IMMEDIATE')
        cursor.execute('ALTER TABLE engagements_engagement ENABLE TRIGGER engagement_history_guard')
        cursor.execute('ALTER TABLE engagements_engagement ENABLE TRIGGER engagement_guard')
    WorkItem.objects.filter(dedupe_key=f'{"payment" if accepted else "response"}:{engagement_id}').update(due_at=due)
    return due


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('state,action,terminal',[('REQUESTED','accept','RESPONSE_EXPIRED'),
    ('ACCEPTED','cancel','PAYMENT_EXPIRED')])
def test_late_party_operation_materializes_expiry_despite_delayed_worker(state,action,terminal,demo_operator,assessment_keys):
    from apps.engagements.models import Engagement
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
    if state=='ACCEPTED':assert coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},**args).status_code==200
    due=move_synthetic_deadline(submitted['id'],state=state)
    payload={'expected_revision':1 if state=='ACCEPTED' else 0}
    if action=='cancel':payload['reason_code']='USER_REASON'
    denied=coach.post(f'/api/v1/engagements/{submitted["id"]}/{action}/',payload,
        **{**args,'HTTP_IDEMPOTENCY_KEY':str(uuid4())})
    assert denied.status_code==409
    stored=Engagement.objects.get(pk=submitted['id'])
    assert stored.state==terminal and stored.closed_at==due
    assert coach.get(f'/api/v1/engagements/{submitted["id"]}/assessment/',**coach_headers).status_code==403
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0


@pytest.mark.django_db(transaction=True)
def test_expiry_worker_releases_reserved_slot_once_and_keeps_frozen_invoice(demo_operator,assessment_keys):
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    accepted=coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},content_type='application/json',
        HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).json()
    move_synthetic_deadline(submitted['id'],state='ACCEPTED')
    with singleton_worker() as worker:
        assert process_due_work(worker,max_items=1)==1
        assert process_due_work(worker,max_items=1)==0
    result=athlete.get(f'/api/v1/engagements/{submitted["id"]}/',**headers).json()
    assert result['effective_state']=='PAYMENT_EXPIRED'
    assert result['financial']['invoice_id']==accepted['financial']['invoice_id']
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0


@pytest.mark.django_db(transaction=True)
def test_invoice_and_transition_capabilities_are_current_and_party_scoped(demo_operator,assessment_keys):
    from apps.coaching.tests.test_profiles import coach_browser
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    url=f'/api/v1/engagements/{submitted["id"]}/'
    assert submitted['available_actions']==['withdraw']
    assert coach.get(url,**coach_headers).json()['available_actions']==['accept','reject']
    assert athlete.get(url+'invoice/',**headers).status_code==404
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    assert athlete.post(url+'accept/',{'expected_revision':0},content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==403
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
    accepted=coach.post(url+'accept/',{'expected_revision':0},**args).json()
    assert accepted['available_actions']==['cancel']
    invoice=athlete.get(url+'invoice/',**headers)
    assert invoice.status_code==200 and invoice.json()['amount_toman']=='100000'
    unrelated,other_csrf,other_headers,_=coach_browser()
    for suffix in ['invoice/','financial-summary/']:
        assert unrelated.get(url+suffix,**other_headers).status_code==404
    assert coach.post(url+'cancel/',{'expected_revision':1},**{**args,'HTTP_IDEMPOTENCY_KEY':str(uuid4())}).status_code==400
    assert coach.post(url+'cancel/',{'expected_revision':0,'reason_code':'USER_REASON'},
        **{**args,'HTTP_IDEMPOTENCY_KEY':str(uuid4())}).status_code==409


@pytest.mark.django_db(transaction=True)
def test_accepted_contract_requires_atomic_matching_invoice():
    from django.db import IntegrityError,transaction
    from apps.engagements.tests.test_engagement_constraints import synthetic_requests
    from apps.engagements.commands import database_now
    from apps.engagements.models import Engagement
    offering,requests=synthetic_requests()
    now=database_now()
    with pytest.raises(IntegrityError),transaction.atomic():
        Engagement.objects.filter(pk=requests[0].pk).update(state='ACCEPTED',accepted_at=now,
            payment_due_at=now+timedelta(hours=48),version=1)
    offering.refresh_from_db()
    assert offering.occupied_count==0


@pytest.mark.django_db(transaction=True)
def test_expired_reservation_does_not_block_capacity_reduction(demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    assert coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},content_type='application/json',
        HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code==200
    move_synthetic_deadline(submitted['id'],state='ACCEPTED')
    capacity=coach.get('/api/v1/coach/capacity/',**coach_headers).json()
    assert capacity['occupied']==0 and capacity['effective_available']==2
    result=coach.patch('/api/v1/coach/capacity/',{'limit':0},content_type='application/json',
        HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IF_MATCH=f'"{capacity["revision"]}"',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
    assert result.status_code==200 and result.json()['occupied']==0


@pytest.mark.parametrize('state,cutoff_field,terminal',[
    ('REQUESTED','response_due_at','RESPONSE_EXPIRED'),('ACCEPTED','payment_due_at','PAYMENT_EXPIRED')])
@pytest.mark.parametrize('offset,expired',[(-1,False),(0,True),(1,True)])
def test_exact_deadline_policy_expires_at_equality(state,cutoff_field,terminal,offset,expired):
    from datetime import datetime,timezone
    from types import SimpleNamespace
    from apps.engagements.services import effective_lifecycle
    due=datetime(2026,12,1,12,tzinfo=timezone.utc)
    engagement=SimpleNamespace(state=state,response_due_at=None,payment_due_at=None,ends_at=None,
        closed_at=None,closure_reason='')
    setattr(engagement,cutoff_field,due)
    assert effective_lifecycle(engagement,due+timedelta(microseconds=offset))[0]==(terminal if expired else state)


@pytest.mark.django_db(transaction=True)
def test_acceptance_samples_time_after_gate_wait(demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from time import sleep
    from django.db import connection,connections,transaction
    from tests.test_security import gateway_client
    from apps.engagements.models import Engagement
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    ready=Event()
    def accept():
        client=gateway_client();client.cookies=coach.cookies.copy()
        ready.set()
        try:
            return client.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},
                content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,
                HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code
        finally:connections.close_all()
    due=move_synthetic_deadline(submitted['id'],state='REQUESTED',remaining_seconds=0.4)
    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic(),connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_xact_lock(21472,2)')
            future=pool.submit(accept)
            assert ready.wait(timeout=2)
            sleep(0.2)
            assert not future.done()
            sleep(0.5)
        assert future.result(timeout=10)==409
    engagement=Engagement.objects.get(pk=submitted['id'])
    assert engagement.state=='RESPONSE_EXPIRED' and engagement.closed_at==due


@pytest.mark.django_db(transaction=True)
def test_concurrent_api_acceptances_share_the_last_slot_across_service_types(demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from tests.test_security import gateway_client
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    capacity=coach.get('/api/v1/coach/capacity/',**coach_headers).json()
    assert coach.patch('/api/v1/coach/capacity/',{'limit':1},content_type='application/json',
        HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IF_MATCH=f'"{capacity["revision"]}"',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code==200
    body['offering_revision']=coach.get('/api/v1/coach/professional-profile/',**coach_headers).json()['revision']
    training=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    package=coach.post('/api/v1/coach/packages/',{'title':'Synthetic nutrition','description':'Synthetic terms',
        'service_type':'NUTRITION','duration_days':30,'price_toman':'200000','revision_count':0,'is_available':True},
        content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).json()
    body['package_id']=package['id'];body['package_revision']=package['revision']
    for field in ['training_location','equipment','available_days']:body['initial_assessment'].pop(field)
    body['initial_assessment']['activity_level']='LIGHT'
    nutrition=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    ready=Barrier(2)
    def accept(identifier):
        client=gateway_client();client.cookies=coach.cookies.copy()
        try:
            ready.wait(timeout=4)
            return client.post(f'/api/v1/engagements/{identifier}/accept/',{'expected_revision':0},
                content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,
                HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code
        finally:connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(accept,[training['id'],nutrition['id']]))==[200,409]
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==1


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('loss',['ATHLETE_INACTIVE','COACH_INACTIVE','COACH_ELIGIBILITY_REVOKED','UNDERAGE_DISCOVERED'])
def test_accepted_eligibility_loss_closes_without_erasing_invoice(loss,demo_operator,assessment_keys):
    from django.core.management import call_command
    from apps.accounts.models import User
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    accepted=coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},content_type='application/json',
        HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).json()
    if loss=='UNDERAGE_DISCOVERED':
        body['initial_assessment']['age_years']=17
        assert athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==403
        assert athlete.get('/api/v1/me/',**headers).status_code==200
    elif loss=='COACH_ELIGIBILITY_REVOKED':
        user_id=coach.get('/api/v1/me/',**coach_headers).json()['id']
        call_command('provision_phase2_demo_coach',user_id=user_id,operator_id='synthetic-operator',confirm_synthetic=True,revoke=True)
    else:
        client,actor_headers=(athlete,headers) if loss=='ATHLETE_INACTIVE' else (coach,coach_headers)
        user_id=client.get('/api/v1/me/',**actor_headers).json()['id']
        User.objects.filter(pk=user_id).update(is_active=False)
    client,actor_headers=(coach,coach_headers) if loss=='ATHLETE_INACTIVE' else (athlete,headers)
    result=client.get(f'/api/v1/engagements/{submitted["id"]}/',**actor_headers).json()
    assert result['effective_state']=='CANCELLED' and result['closure_reason']==loss
    assert result['financial']['invoice_id']==accepted['financial']['invoice_id']
    if loss!='COACH_INACTIVE':
        assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0
        assert coach.get(f'/api/v1/engagements/{submitted["id"]}/assessment/',**coach_headers).status_code==403


@pytest.mark.django_db(transaction=True)
def test_athlete_can_request_multiple_coaches_without_cross_engagement_sharing(demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    first=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    _,_,_,other_coach,other_headers,other_body=request_scenario()
    second=athlete.post('/api/v1/athlete/engagements/',other_body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert first.status_code==second.status_code==201
    assert first.json()['other_party']['id']!=second.json()['other_party']['id']
    assert len(athlete.get('/api/v1/athlete/engagements/',**headers).json()['items'])==2
    assert other_coach.get(f'/api/v1/engagements/{first.json()["id"]}/assessment/',**other_headers).status_code==404
    assert coach.get(f'/api/v1/engagements/{second.json()["id"]}/assessment/',**coach_headers).status_code==404

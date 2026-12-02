from datetime import timedelta
from uuid import uuid4

import pytest

from apps.engagements.tests.test_requests import request_scenario,assessment_keys,demo_operator,private_verification_configuration


def checkout_scenario():
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    accepted=coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},
        content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
    assert accepted.status_code==200
    return athlete,csrf,headers,coach,coach_headers,submitted['id']


@pytest.mark.django_db(transaction=True)
def test_owner_mock_checkout_verifies_actual_money_and_activates_without_sensitive_data(demo_operator,assessment_keys):
    from django.utils.dateparse import parse_datetime
    from apps.finance.models import MockTransaction
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    created=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert created.status_code==201
    attempt=created.json()
    assert attempt['state']=='PENDING_VERIFICATION' and MockTransaction.objects.count()==0
    paid=athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/mock-outcome/',{'scenario':'SUCCESS'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert paid.status_code==200
    result=paid.json()
    assert result['state']=='CONFIRMED' and result['engagement']['effective_state']=='ACTIVE'
    assert parse_datetime(result['engagement']['ends_at'])-parse_datetime(result['engagement']['activated_at'])==timedelta(days=30)
    assert result['financial']['held_irr']=='1000000' and result['financial']['refund_due_irr']=='0'
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==1
    from apps.engagements.models import WorkItem
    work=WorkItem.objects.get(kind='VERIFY_PAYMENT',resource_id=attempt['id'])
    assert work.state=='DONE' and work.completed_at is not None


@pytest.mark.django_db(transaction=True)
def test_uncertain_initialization_preserves_selected_scenario_and_blocks_reselection(demo_operator,assessment_keys):
    from unittest.mock import patch
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    with patch('apps.finance.checkout.start_charge',side_effect=TimeoutError('synthetic provider initialization unavailable')):
        uncertain=athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/mock-outcome/',{'scenario':'SUCCESS'},
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert uncertain.status_code==202 and uncertain.json()['state']=='PENDING_VERIFICATION'
    changed=athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/mock-outcome/',{'scenario':'FAILURE'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert changed.status_code==409
    another=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert another.status_code==202 and another.json()['id']==attempt['id']
    from apps.engagements.work import singleton_worker,process_due_work
    with singleton_worker() as worker:
        assert process_due_work(worker,max_items=10)==1
    current=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
    assert current['effective_state']=='ACTIVE' and current['financial']['held_irr']=='1000000'


@pytest.mark.django_db(transaction=True)
def test_cancelled_initialization_retry_does_not_create_a_new_successful_charge(demo_operator,assessment_keys):
    from unittest.mock import patch
    from apps.finance.models import MockTransaction
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    with patch('apps.finance.checkout.start_charge',side_effect=TimeoutError('synthetic initialization unavailable')):
        assert athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/mock-outcome/',{'scenario':'SUCCESS'},
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==202
    cancelled=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':1,'reason_code':'USER_REASON'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert cancelled.status_code==200
    with singleton_worker() as worker:
        process_due_work(worker,max_items=10)
    current=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
    assert current['effective_state']=='CANCELLED' and current['financial']['confirmed_charge_count']==0
    assert MockTransaction.objects.filter(kind='CHARGE',status='SUCCESS').count()==0


@pytest.mark.django_db(transaction=True)
def test_committed_mock_choice_cannot_be_rebound_through_sql(demo_operator,assessment_keys):
    from unittest.mock import patch
    from django.db import transaction,IntegrityError
    from apps.finance.models import PaymentAttempt
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    with patch('apps.finance.checkout.start_charge',side_effect=TimeoutError('synthetic provider unavailable')):
        assert athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/mock-outcome/',{'scenario':'SUCCESS'},
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==202
    with pytest.raises(IntegrityError),transaction.atomic():
        PaymentAttempt.objects.filter(pk=attempt['id']).update(mock_scenario='CANCEL')


@pytest.mark.django_db(transaction=True)
def test_pending_checkout_is_durable_get_is_readonly_and_verify_confirms_actual_result(demo_operator,assessment_keys):
    import time
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    pending=athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/mock-outcome/',{'scenario':'PENDING'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert pending.status_code==202
    assert athlete.get(attempt['status_url'],**headers).json()['state']=='PENDING_VERIFICATION'
    time.sleep(5.1)  # Actual synthetic provider progression; no policy-clock mutation.
    assert athlete.get(attempt['status_url'],**headers).json()['state']=='PENDING_VERIFICATION'
    verified=athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/verify/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert verified.status_code==200 and verified.json()['state']=='CONFIRMED'
    assert verified.json()['engagement']['effective_state']=='ACTIVE'


@pytest.mark.django_db(transaction=True)
def test_abandoned_unselected_attempt_is_resolved_without_charge_when_service_closes(demo_operator,assessment_keys):
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    assert athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':1,'reason_code':'USER_REASON'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    result=athlete.get(attempt['status_url'],**headers).json()
    assert result['state']=='CANCELLED' and result['engagement']['effective_state']=='CANCELLED'
    assert result['financial']['confirmed_charge_count']==0 and result['financial']['refund_status']=='NONE'


@pytest.mark.django_db(transaction=True)
def test_cancel_commits_during_inflight_provider_call_and_confirmed_money_never_reactivates(demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from copy import deepcopy
    from threading import Event
    from unittest.mock import patch
    from django.db import connections
    from tests.test_security import gateway_client
    from apps.finance.mock_gateway import start_charge
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    pay_client=gateway_client();pay_client.cookies=deepcopy(athlete.cookies)
    entered=Event();release=Event()
    def inflight(**kwargs):
        entered.set()
        if not release.wait(8):raise TimeoutError('synthetic provider release timeout')
        return start_charge(**kwargs)
    def pay():
        try:return pay_client.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        finally:connections.close_all()
    with patch('apps.finance.checkout.start_charge',side_effect=inflight),ThreadPoolExecutor(max_workers=1) as pool:
        pending=pool.submit(pay)
        try:
            assert entered.wait(8)
            cancelled=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':1,'reason_code':'USER_REASON'},
                HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
            assert cancelled.status_code==200
        finally:release.set()
        result=pending.result(timeout=10)
    assert result.status_code==200 and result.json()['state']=='CONFIRMED'
    assert result.json()['engagement']['effective_state']=='CANCELLED'
    assert result.json()['financial']['held_irr']=='0' and result.json()['financial']['refund_due_irr']=='1000000'
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0


@pytest.mark.django_db(transaction=True)
def test_pending_actual_charge_is_refunded_by_worker_after_athlete_deactivation(demo_operator,assessment_keys):
    from unittest.mock import patch
    from apps.accounts.models import User
    from apps.engagements.models import Engagement
    from apps.engagements.work import singleton_worker,process_due_work
    from apps.finance.services import financial_summary
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    with patch('apps.finance.services.get_charge',side_effect=TimeoutError('synthetic provider read unavailable')):
        assert athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==202
    user_id=athlete.get('/api/v1/me/',**headers).json()['id']
    User.objects.filter(pk=user_id).update(is_active=False)
    assert athlete.get('/api/v1/me/',**headers).status_code==401
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    engagement=Engagement.objects.get(pk=engagement_id)
    assert engagement.state=='CANCELLED' and engagement.closure_reason=='ATHLETE_INACTIVE'
    assert financial_summary(engagement)['refunded_irr']=='1000000'
    assert financial_summary(engagement)['held_irr']=='0' and engagement.offering.occupied_count==0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('scenario,state',[('FAILURE','FAILED'),('CANCEL','CANCELLED')])
def test_definitive_outcome_allows_a_new_eligible_attempt_only(scenario,state,demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    path=f'/api/v1/engagements/{engagement_id}/payment-attempts/'
    first=athlete.post(path,{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    failed=athlete.post(first['mock_action_url'],{'scenario':scenario},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert failed.status_code==200 and failed.json()['state']==state
    assert failed.json()['engagement']['effective_state']=='ACCEPTED' and failed.json()['financial']['confirmed_charge_count']==0
    retry=athlete.post(path,{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert retry.status_code==201 and retry.json()['id']!=first['id']
    paid=athlete.post(retry.json()['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert paid.status_code==200 and paid.json()['engagement']['effective_state']=='ACTIVE'


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('remaining',[60,0,-1])
def test_mock_selection_obeys_backend_payment_deadline(remaining,demo_operator,assessment_keys):
    from apps.engagements.tests.test_responses import move_synthetic_deadline
    from apps.finance.models import MockTransaction
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    move_synthetic_deadline(engagement_id,state='ACCEPTED',remaining_seconds=remaining)
    paid=athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    if remaining>0:
        assert paid.status_code==200 and paid.json()['engagement']['effective_state']=='ACTIVE'
    else:
        assert paid.status_code==409
        current=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
        assert current['effective_state']=='PAYMENT_EXPIRED' and current['financial']['confirmed_charge_count']==0
        assert not MockTransaction.objects.filter(kind='CHARGE',status='SUCCESS').exists()
        assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('operation,actor',[
    ('create','COACH'),('create','OTHER_ATHLETE'),('create','NO_CSRF'),('create','GUEST'),
    ('outcome','COACH'),('outcome','OTHER_ATHLETE'),('outcome','NO_CSRF'),
    ('verify','COACH'),('verify','OTHER_ATHLETE'),('verify','NO_CSRF'),
    ('read','COACH'),('read','OTHER_ATHLETE')])
def test_payment_operations_enforce_actor_ownership_and_csrf(operation,actor,demo_operator,assessment_keys):
    from tests.test_security import gateway_client
    from apps.finance.models import MockTransaction
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    client,auth=athlete,headers;expected=403
    if actor=='COACH':client,auth=coach,coach_headers
    elif actor=='OTHER_ATHLETE':client,_,auth,*_=request_scenario();expected=404
    elif actor=='GUEST':client,auth=gateway_client(),{};expected=401
    token=client.get('/api/v1/auth/csrf/').json()['csrfToken']
    args=dict(content_type='application/json',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**auth)
    if actor!='NO_CSRF':args['HTTP_X_CSRFTOKEN']=token
    if operation=='read':response=client.get(attempt['status_url'],**auth)
    elif operation=='create':response=client.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},**args)
    elif operation=='outcome':response=client.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},**args)
    else:response=client.post(f'/api/v1/payment-attempts/{attempt["id"]}/verify/',{},**args)
    assert response.status_code==expected
    assert MockTransaction.objects.count()==0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('field,value',[('amount_irr','1'),('invoice_id',str(uuid4())),('currency','USD'),('paid',True),('status','CONFIRMED')])
def test_browser_cannot_supply_payment_authority_fields(field,value,demo_operator,assessment_keys):
    from apps.finance.models import MockTransaction
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    result=athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS',field:value},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert result.status_code==400 and MockTransaction.objects.count()==0


@pytest.mark.django_db(transaction=True)
def test_concurrent_attempt_creation_returns_one_unresolved_identity(demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from copy import deepcopy
    from threading import Barrier
    from django.db import connections
    from tests.test_security import gateway_client
    from apps.finance.models import PaymentAttempt
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario();ready=Barrier(2)
    clients=[gateway_client(),gateway_client()]
    for client in clients:client.cookies=deepcopy(athlete.cookies)
    def create(client):
        try:
            ready.wait(timeout=4)
            result=client.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},content_type='application/json',
                HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
            return result.status_code,result.json()['id']
        finally:connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(create,clients))
    assert sorted(result[0] for result in results)==[201,202] and results[0][1]==results[1][1]
    assert PaymentAttempt.objects.filter(invoice__engagement_id=engagement_id).count()==1


@pytest.mark.django_db(transaction=True)
def test_worker_repairs_missing_verification_work_without_changing_payment_identity(demo_operator,assessment_keys):
    from unittest.mock import patch
    from apps.engagements.models import WorkItem
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    with patch('apps.finance.checkout.start_charge',side_effect=TimeoutError('synthetic initialization unavailable')):
        assert athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==202
    WorkItem.objects.filter(kind='VERIFY_PAYMENT',resource_id=attempt['id']).delete()  # Isolated recovery/import fixture.
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    result=athlete.get(attempt['status_url'],**headers).json()
    assert result['state']=='CONFIRMED' and result['id']==attempt['id']
    assert result['engagement']['effective_state']=='ACTIVE'


@pytest.mark.django_db(transaction=True)
def test_provider_commit_survives_lost_verification_and_recovery_never_charges_twice(demo_operator,assessment_keys):
    from unittest.mock import patch
    from apps.finance.models import MockTransaction
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    with patch('apps.finance.services.get_charge',side_effect=TimeoutError('synthetic provider read unavailable')):
        assert athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==202
    assert MockTransaction.objects.filter(kind='CHARGE',status='SUCCESS').count()==1
    assert athlete.get(attempt['status_url'],**headers).json()['state']=='PENDING_VERIFICATION'
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    result=athlete.get(attempt['status_url'],**headers).json()
    assert result['state']=='CONFIRMED' and result['financial']['held_irr']=='1000000'
    assert MockTransaction.objects.filter(kind='CHARGE',status='SUCCESS').count()==1


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('closure',['CANCEL','EXPIRE'])
def test_late_pending_confirmation_is_fully_refundable_and_never_reopens(closure,demo_operator,assessment_keys):
    import time
    from apps.engagements.tests.test_responses import move_synthetic_deadline
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    assert athlete.post(attempt['mock_action_url'],{'scenario':'PENDING'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==202
    if closure=='CANCEL':
        assert athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':1,'reason_code':'USER_REASON'},
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    else:move_synthetic_deadline(engagement_id,state='ACCEPTED',remaining_seconds=0)
    time.sleep(5.1)
    result=athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/verify/',{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert result.status_code==200 and result.json()['state']=='CONFIRMED'
    terminal='CANCELLED' if closure=='CANCEL' else 'PAYMENT_EXPIRED'
    assert result.json()['engagement']['effective_state']==terminal
    assert result.json()['financial']['held_irr']=='0' and result.json()['financial']['refund_due_irr']=='1000000'
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    final=athlete.get(attempt['status_url'],**headers).json()
    assert final['engagement']['effective_state']==terminal and final['financial']['refunded_irr']=='1000000'

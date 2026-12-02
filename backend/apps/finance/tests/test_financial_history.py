from uuid import uuid4

import pytest

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration
from apps.finance.tests.test_checkout import checkout_scenario


@pytest.mark.django_db(transaction=True)
def test_parties_see_actual_refund_debt_then_confirmed_return_and_immutable_money_history(demo_operator,assessment_keys):
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    paid=athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert paid.status_code==200
    closed=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert closed.status_code==200
    refunds=f'/api/v1/engagements/{engagement_id}/refunds/'
    pending=athlete.get(refunds,**headers)
    assert pending.status_code==200
    assert len(pending.json()['items'])==1
    debt=pending.json()['items'][0]
    assert debt['amount_irr']=='1000000' and debt['currency']=='IRR' and debt['status']=='PENDING'
    assert debt['confirmed_at'] is None
    assert coach.get(refunds,**coach_headers).json()['items']==pending.json()['items']
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    returned=athlete.get(refunds,**headers).json()['items'][0]
    assert returned['charge_reference']==debt['charge_reference']
    assert returned['status']=='CONFIRMED' and returned['confirmed_at'] is not None
    history=athlete.get(f'/api/v1/engagements/{engagement_id}/financial-history/',**headers)
    assert history.status_code==200
    rows=history.json()['items']
    assert [row['kind'] for row in rows]==['CAPTURE_HOLD','HOLD_TO_REFUND_DUE','REFUND_CONFIRMED']
    assert all(row['amount_irr']=='1000000' and row['currency']=='IRR' for row in rows)
    assert all(set(row)=={'id','charge_reference','kind','amount_irr','currency','occurred_at'} for row in rows)
    assert coach.get(f'/api/v1/engagements/{engagement_id}/financial-history/',**coach_headers).json()['items']==rows
    url=f'/api/v1/engagements/{engagement_id}/financial-history/'
    first=athlete.get(url+'?limit=1',**headers).json()
    assert len(first['items'])==1 and first['next_cursor']
    assert coach.get(url+'?cursor='+first['next_cursor'],**coach_headers).status_code==400
    following=athlete.get(url+'?limit=1&cursor='+first['next_cursor'],**headers).json()
    assert following['items'][0]['id']!=first['items'][0]['id']


@pytest.mark.django_db(transaction=True)
def test_worker_discovers_independent_extra_provider_money_and_returns_only_extra_charge(demo_operator,assessment_keys):
    from apps.engagements.work import singleton_worker,process_due_work
    from apps.finance.mock_gateway import start_charge
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    assert athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    # Approved isolated provider-boundary fixture, never a public mark-paid route.
    start_charge(merchant_request_key='independent:'+str(uuid4()),invoice_reference=attempt['invoice_id'],amount_irr=1000000)
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    result=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
    assert result['financial']['confirmed_charge_count']==2
    assert result['effective_state']=='ACTIVE' and result['financial']['held_irr']=='1000000'
    assert result['financial']['refunded_irr']=='1000000' and result['financial']['refund_due_irr']=='0'
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==1
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    assert athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()['financial']['confirmed_charge_count']==2


@pytest.mark.django_db(transaction=True)
def test_due_independent_pending_charge_preserves_non_toman_amount_and_full_actual_return(demo_operator,assessment_keys):
    from apps.engagements.work import singleton_worker,process_due_work
    from apps.finance.mock_gateway import start_charge
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    invoice_id=athlete.get(f'/api/v1/engagements/{engagement_id}/invoice/',**headers).json()['id']
    start_charge(merchant_request_key='independent:'+str(uuid4()),invoice_reference=invoice_id,
        amount_irr=900001,scenario='PENDING',pending_seconds=0)
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    result=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
    assert result['effective_state']=='ACCEPTED' and result['financial']['held_irr']=='0'
    assert result['financial']['refunded_irr']=='900001' and result['financial']['confirmed_charge_count']==1
    rows=athlete.get(f'/api/v1/engagements/{engagement_id}/financial-history/',**headers).json()['items']
    assert [row['kind'] for row in rows]==['CAPTURE_REFUND_DUE','REFUND_CONFIRMED']
    assert all(row['amount_irr']=='900001' for row in rows)


@pytest.mark.django_db(transaction=True)
def test_late_payment_after_slot_reassignment_cannot_reopen_old_or_reclaim_new_capacity(demo_operator,assessment_keys):
    import time
    from apps.engagements.tests.test_requests import request_scenario
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    coach_args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=coach.get('/api/v1/auth/csrf/').json()['csrfToken'],**coach_headers)
    old=athlete.post('/api/v1/athlete/engagements/',body,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()['id']
    assert coach.post(f'/api/v1/engagements/{old}/accept/',{'expected_revision':0},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_args).status_code==200
    attempt=athlete.post(f'/api/v1/engagements/{old}/payment-attempts/',{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    assert athlete.post(attempt['mock_action_url'],{'scenario':'PENDING'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==202
    assert athlete.post(f'/api/v1/engagements/{old}/cancel/',{'expected_revision':1,'reason_code':'USER_REASON'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    new=athlete.post('/api/v1/athlete/engagements/',body,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert new.status_code==201
    replacement=new.json()['id']
    assert coach.post(f'/api/v1/engagements/{replacement}/accept/',{'expected_revision':0},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_args).status_code==200
    time.sleep(5.1)  # Actual documented Mock pending resolution.
    for _ in range(2):
        verified=athlete.post(f'/api/v1/payment-attempts/{attempt["id"]}/verify/',{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        assert verified.status_code==200 and verified.json()['engagement']['effective_state']=='CANCELLED'
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    prior=athlete.get(f'/api/v1/engagements/{old}/',**headers).json()
    assert prior['financial']['confirmed_charge_count']==1 and prior['financial']['refunded_irr']=='1000000'
    assert athlete.get(f'/api/v1/engagements/{replacement}/',**headers).json()['effective_state']=='ACCEPTED'
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==1
    assert coach.get(f'/api/v1/engagements/{replacement}/assessment/',**coach_headers).json()['sections']
    assert coach.get(f'/api/v1/engagements/{old}/assessment/',**coach_headers).status_code==403


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('route',['refunds','financial-history'])
def test_financial_history_is_current_party_scoped_and_never_a_mutation(route,demo_operator,assessment_keys):
    from tests.test_security import gateway_client
    from apps.engagements.tests.test_requests import request_scenario
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    other,_,other_headers,*_=request_scenario()
    url=f'/api/v1/engagements/{engagement_id}/{route}/'
    assert athlete.get(url,**headers).status_code==200
    assert coach.get(url,**coach_headers).status_code==200
    assert other.get(url,**other_headers).status_code==404
    assert gateway_client().get(url).status_code==401
    assert athlete.get(url+'?limit=0',**headers).status_code==400
    assert athlete.get(url+'?cursor=forged',**headers).status_code==400
    assert athlete.get(url+'?invoice_id='+str(uuid4()),**headers).status_code==400
    assert athlete.post(url,{},content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers).status_code==405


@pytest.mark.django_db(transaction=True)
def test_operator_can_retry_existing_blocked_payment_after_diagnosis_without_overriding_financial_truth(demo_operator,assessment_keys):
    import json
    from io import StringIO
    from unittest.mock import patch
    from django.core.management import call_command
    from apps.accounts.models import User
    from apps.engagements.models import WorkItem
    from apps.engagements.work import singleton_worker,process_due_work
    from apps.finance.models import RefundObligation,PaymentAttempt
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    user_id=athlete.get('/api/v1/me/',**headers).json()['id']
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    with patch('apps.finance.services.get_charge',side_effect=TimeoutError('synthetic unavailable provider observation')):
        assert athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==202
    User.objects.filter(pk=user_id).update(is_active=False)
    WorkItem.objects.filter(kind='VERIFY_PAYMENT',resource_id=attempt['id']).update(state='BLOCKED',attempts=10,last_error_code='HANDLER_FAILED')
    output=StringIO();call_command('retry_phase2_payment',attempt_id=attempt['id'],stdout=output)
    assert json.loads(output.getvalue())=={'attempt_id':attempt['id'],'retry_scheduled':True}
    assert PaymentAttempt.objects.get(pk=attempt['id']).status=='CREATED' and not RefundObligation.objects.exists()
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    assert PaymentAttempt.objects.get(pk=attempt['id']).status=='CONFIRMED'
    assert RefundObligation.objects.get(invoice__engagement_id=engagement_id).state=='CONFIRMED'
    output=StringIO();call_command('retry_phase2_payment',attempt_id=attempt['id'],stdout=output)
    assert json.loads(output.getvalue())['retry_scheduled'] is False


@pytest.mark.django_db(transaction=True)
def test_operator_can_resume_same_blocked_independent_charge_after_provider_recovers(demo_operator,assessment_keys):
    import json
    from io import StringIO
    from unittest.mock import patch
    from django.core.management import call_command
    from apps.engagements.models import WorkItem
    from apps.engagements.work import singleton_worker,process_due_work
    from apps.finance.mock_gateway import start_charge
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    invoice_id=athlete.get(f'/api/v1/engagements/{engagement_id}/invoice/',**headers).json()['id']
    fact=start_charge(merchant_request_key='independent:'+str(uuid4()),invoice_reference=invoice_id,amount_irr=1000000)
    with patch('apps.finance.reconciliation.get_charge',side_effect=TimeoutError('synthetic unavailable provider')):
        with singleton_worker() as worker:process_due_work(worker,max_items=10)
    item=WorkItem.objects.get(kind='VERIFY_PAYMENT',resource_type='provider_charge',resource_id=fact.transaction_id)
    WorkItem.objects.filter(pk=item.pk).update(state='BLOCKED',attempts=10)
    output=StringIO();call_command('retry_phase2_payment',provider_charge_id=str(fact.transaction_id),stdout=output)
    assert json.loads(output.getvalue())=={'provider_charge_id':str(fact.transaction_id),'retry_scheduled':True}
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    result=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
    assert result['financial']['confirmed_charge_count']==1 and result['financial']['refunded_irr']=='1000000'
    assert WorkItem.objects.get(pk=item.pk).state=='DONE'
    with singleton_worker() as worker:process_due_work(worker,max_items=10)
    assert athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()['financial']['refunded_irr']=='1000000'

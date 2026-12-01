from uuid import uuid4

import pytest

from apps.engagements.tests.test_requests import (
    request_scenario, assessment_keys, demo_operator, private_verification_configuration,
)


def accepted_invoice():
    from apps.finance.models import Invoice
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    accepted=coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},
        content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
    assert accepted.status_code==200
    return Invoice.objects.select_related('engagement').get(engagement_id=submitted['id'])


@pytest.mark.django_db(transaction=True)
def test_confirmed_charge_posts_one_balanced_hold_and_replay_has_no_new_money(demo_operator,assessment_keys):
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice()
    attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),
            provider_request_key='charge:'+str(attempt_id))
    charged=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=invoice.amount_irr)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charged.transaction_id,attempt_id=attempt.pk)
    assert event.amount_irr==1000000 and event.event_kind=='CHARGE_CONFIRMED'
    balance=financial_summary(invoice.engagement)
    assert balance['held_irr']=='1000000' and balance['refund_due_irr']=='0' and balance['refunded_irr']=='0'
    assert balance['confirmed_charge_count']==1
    assert reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charged.transaction_id,attempt_id=attempt.pk).pk==event.pk
    assert financial_summary(invoice.engagement)['held_irr']=='1000000'
    # Positive SQL financial guard/counter seam; the public activation flow is P2-013.
    from datetime import timedelta
    from django.db.models import F
    from apps.engagements.commands import database_now
    from apps.engagements.models import Engagement
    with domain_transaction():
        now=database_now()
        Engagement.objects.filter(pk=invoice.engagement_id).update(state='ACTIVE',activated_at=now,
            ends_at=now+timedelta(days=30),version=F('version')+1)
    invoice.engagement.refresh_from_db()
    invoice.engagement.offering.refresh_from_db()
    assert invoice.engagement.state=='ACTIVE' and invoice.engagement.offering.occupied_count==1


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('target,operation',[('event','update'),('event','delete'),('posting','update'),('posting','delete')])
def test_posted_financial_history_rejects_direct_sql_mutation(target,operation,demo_operator,assessment_keys):
    from django.db import connection,transaction,IntegrityError
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge
    invoice=accepted_invoice();attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    charge=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk)
    with pytest.raises(IntegrityError),transaction.atomic(),connection.cursor() as cursor:
        # Fixed test statements, never interpolated caller-provided table names.
        if target=='event' and operation=='update':
            cursor.execute('UPDATE finance_providerevent SET amount_irr=2000000 WHERE id=%s',[event.pk])
        elif target=='event':cursor.execute('DELETE FROM finance_providerevent WHERE id=%s',[event.pk])
        elif operation=='update':cursor.execute('UPDATE finance_ledgerposting SET amount_irr=2000000 WHERE source_charge_event_id=%s',[event.pk])
        else:cursor.execute('DELETE FROM finance_ledgerposting WHERE source_charge_event_id=%s',[event.pk])


@pytest.mark.django_db(transaction=True)
def test_actual_incorrect_amount_charge_is_recorded_for_full_refund_without_primary_binding(demo_operator,assessment_keys):
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice();attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    charge=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=900000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk)
    invoice.refresh_from_db()
    assert event.disposition=='REFUND_ONLY' and event.amount_irr==900000
    assert invoice.primary_charge_event_id is None
    balance=financial_summary(invoice.engagement)
    assert balance['held_irr']=='0' and balance['refund_due_irr']=='900000' and balance['refund_status']=='PENDING'
    assert invoice.engagement.state=='ACCEPTED'  # No public activation is implemented in this foundation.


@pytest.mark.django_db(transaction=True)
def test_independently_confirmed_extra_charge_is_separate_refundable_money(demo_operator,assessment_keys):
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice();attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    first=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=1000000)
    primary=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=first.transaction_id,attempt_id=attempt.pk)
    extra=start_charge(merchant_request_key='independent:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    added=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=extra.transaction_id)
    invoice.refresh_from_db()
    assert added.pk!=primary.pk and invoice.primary_charge_event_id==primary.pk
    balance=financial_summary(invoice.engagement)
    assert balance['confirmed_charge_count']==2 and balance['held_irr']=='1000000' and balance['refund_due_irr']=='1000000'


@pytest.mark.django_db(transaction=True)
def test_only_actual_full_refund_confirmation_moves_due_money_to_returned(demo_operator,assessment_keys):
    from django.db.models import F
    from apps.engagements.commands import domain_transaction,database_now
    from apps.engagements.models import Engagement
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge,start_refund
    from apps.finance.services import reconcile_mock_charge,reconcile_mock_refund,post_transfer,financial_summary
    invoice=accepted_invoice();attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    charge=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk)
    with domain_transaction():
        # SQL financial-constraint fixture, not a new public cancellation workflow.
        Engagement.objects.filter(pk=invoice.engagement_id).update(state='CANCELLED',closed_at=database_now(),
            closure_reason='PARTY_CANCELLATION',version=F('version')+1)
        moved=post_transfer(kind='HOLD_TO_REFUND_DUE',charge_event_id=event.pk,closure_reference=invoice.engagement_id)
        assert post_transfer(kind='HOLD_TO_REFUND_DUE',charge_event_id=event.pk,closure_reference=invoice.engagement_id)==moved
    assert financial_summary(invoice.engagement)['refund_status']=='PENDING'
    refund=start_refund(merchant_request_key='refund:'+str(event.pk),charge_transaction_id=charge.transaction_id)
    returned=reconcile_mock_refund(invoice_id=invoice.pk,provider_transaction_id=refund.transaction_id,charge_event_id=event.pk)
    assert returned.event_kind=='REFUND_CONFIRMED' and returned.amount_irr==1000000
    balance=financial_summary(invoice.engagement)
    assert balance['held_irr']=='0' and balance['refund_due_irr']=='0' and balance['refunded_irr']=='1000000'
    assert balance['refund_status']=='CONFIRMED'
    assert reconcile_mock_refund(invoice_id=invoice.pk,provider_transaction_id=refund.transaction_id,charge_event_id=event.pk).pk==returned.pk


@pytest.mark.django_db(transaction=True)
def test_engagement_cannot_activate_without_its_verified_full_hold(demo_operator,assessment_keys):
    from datetime import timedelta
    from django.db import IntegrityError,transaction
    from django.db.models import F
    from apps.engagements.commands import database_now
    from apps.engagements.models import Engagement
    invoice=accepted_invoice();now=database_now()
    with pytest.raises(IntegrityError),transaction.atomic():
        Engagement.objects.filter(pk=invoice.engagement_id).update(state='ACTIVE',activated_at=now,
            ends_at=now+timedelta(days=30),version=F('version')+1)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('forgery',['amount','currency','identity','timestamp'])
def test_event_insert_rejects_claims_that_do_not_match_the_actual_provider(forgery,demo_operator,assessment_keys):
    from datetime import timedelta
    from django.db import IntegrityError,transaction
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import ProviderEvent
    from apps.finance.mock_gateway import start_charge
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='independent:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    values={'invoice':invoice,'provider_transaction_id':charge.transaction_id,'event_kind':'CHARGE_CONFIRMED',
        'amount_irr':1000000,'currency':'IRR','provider_confirmed_at':charge.confirmed_at}
    if forgery=='amount':values['amount_irr']=2000000
    elif forgery=='currency':values['currency']='USD'
    elif forgery=='identity':values['provider_transaction_id']=uuid4()
    else:values['provider_confirmed_at']+=timedelta(seconds=1)
    with domain_transaction():
        # The inner savepoint does NOT fire deferred posting-completeness checks.
        # This assertion specifically proves immediate authoritative verification.
        with pytest.raises(IntegrityError,match='actual confirmed Mock fact'),transaction.atomic():
            ProviderEvent.objects.create(**values)


@pytest.mark.django_db(transaction=True)
def test_verified_event_cannot_commit_without_its_balanced_capture(demo_operator,assessment_keys):
    from django.db import IntegrityError
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import ProviderEvent
    from apps.finance.mock_gateway import start_charge
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='independent:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    with pytest.raises(IntegrityError,match='requires its balanced posting'),domain_transaction():
        ProviderEvent.objects.create(invoice=invoice,provider_transaction_id=charge.transaction_id,event_kind='CHARGE_CONFIRMED',
            amount_irr=1000000,currency='IRR',provider_confirmed_at=charge.confirmed_at)
    assert not ProviderEvent.objects.filter(provider_transaction_id=charge.transaction_id).exists()


@pytest.mark.django_db(transaction=True)
def test_wrong_invoice_reconciliation_never_creates_money(demo_operator,assessment_keys):
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,FinancialError,financial_summary
    first=accepted_invoice();other=accepted_invoice()
    charge=start_charge(merchant_request_key='independent:'+str(uuid4()),invoice_reference=first.pk,amount_irr=1000000)
    with pytest.raises(FinancialError,match='PROVIDER_IDENTITY_MISMATCH'):
        reconcile_mock_charge(invoice_id=other.pk,provider_transaction_id=charge.transaction_id)
    assert financial_summary(first.engagement)['confirmed_charge_count']==0
    assert financial_summary(other.engagement)['confirmed_charge_count']==0


@pytest.mark.django_db(transaction=True)
def test_late_confirmed_charge_closes_expired_reservation_and_goes_to_refund_due(demo_operator,assessment_keys):
    from apps.engagements.commands import domain_transaction
    from apps.engagements.tests.test_responses import move_synthetic_deadline
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice();attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    charge=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=1000000)
    move_synthetic_deadline(invoice.engagement_id,state='ACCEPTED')
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk)
    invoice.refresh_from_db();invoice.engagement.refresh_from_db();invoice.engagement.offering.refresh_from_db()
    assert invoice.primary_charge_event_id is None and invoice.engagement.state=='PAYMENT_EXPIRED'
    assert invoice.engagement.offering.occupied_count==0
    balance=financial_summary(invoice.engagement)
    assert balance['held_irr']=='0' and balance['refund_due_irr']=='1000000'
    assert reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk).pk==event.pk
    invoice.engagement.refresh_from_db()
    assert invoice.engagement.state=='PAYMENT_EXPIRED'


@pytest.mark.django_db(transaction=True)
def test_concurrent_verified_observations_post_only_one_capture(demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice();attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    charge=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=1000000)
    ready=Barrier(2)
    def reconcile(_):
        try:
            ready.wait(timeout=4)
            return reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk).pk
        finally:connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        events=list(pool.map(reconcile,range(2)))
    assert events[0]==events[1]
    balance=financial_summary(invoice.engagement)
    assert balance['confirmed_charge_count']==1 and balance['held_irr']=='1000000'


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('scenario,expected',[('PENDING','PENDING'),('FAILURE','FAILED')])
def test_unconfirmed_attempt_state_is_truthful_and_controls_retry_uniqueness(scenario,expected,demo_operator,assessment_keys):
    from django.db import transaction,IntegrityError
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice();attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    charge=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=1000000,scenario=scenario)
    assert reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk) is None
    attempt.refresh_from_db()
    assert attempt.status==expected
    balance=financial_summary(invoice.engagement)
    assert balance['confirmed_charge_count']==0 and balance['held_irr']=='0'
    assert balance['payment_status']==('PENDING_VERIFICATION' if scenario=='PENDING' else 'FAILED')
    next_id=uuid4()
    with domain_transaction():
        if scenario=='PENDING':
            with pytest.raises(IntegrityError,match='attempt_one_unresolved_invoice'),transaction.atomic():
                PaymentAttempt.objects.create(id=next_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(next_id))
        else:
            PaymentAttempt.objects.create(id=next_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(next_id))
    assert PaymentAttempt.objects.filter(invoice=invoice).count()==(1 if scenario=='PENDING' else 2)


@pytest.mark.django_db(transaction=True)
def test_unresolved_attempt_is_not_hidden_by_historical_confirmed_extra_money(demo_operator,assessment_keys):
    from apps.engagements.commands import domain_transaction
    from apps.finance.models import PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice()
    extra=start_charge(merchant_request_key='independent:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=extra.transaction_id)
    attempt_id=uuid4()
    with domain_transaction():
        PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    balance=financial_summary(invoice.engagement)
    assert balance['confirmed_charge_count']==1 and balance['refund_due_irr']=='1000000'
    assert balance['payment_status']=='PENDING_VERIFICATION'

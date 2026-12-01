from uuid import uuid4

import pytest
from django.db import transaction


@pytest.mark.django_db(transaction=True)
def test_confirmed_mock_charge_is_idempotent_and_survives_business_rollback():
    from apps.finance.mock_gateway import start_charge, get_charge
    invoice=uuid4()
    key='charge:'+str(uuid4())
    charged=start_charge(merchant_request_key=key,invoice_reference=invoice,amount_irr=1000000,scenario='SUCCESS')
    assert charged.status=='SUCCESS' and charged.amount_irr==1000000 and charged.currency=='IRR'
    assert charged.invoice_reference==invoice and charged.confirmed_at is not None
    repeated=start_charge(merchant_request_key=key,invoice_reference=invoice,amount_irr=1000000,scenario='SUCCESS')
    assert repeated.transaction_id==charged.transaction_id
    with pytest.raises(RuntimeError,match='Synthetic rejected business operation'),transaction.atomic():
        raise RuntimeError('Synthetic rejected business operation')
    observed=get_charge(charged.transaction_id)
    assert observed==charged


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('scenario,expected',[('FAILURE','FAILED'),('CANCEL','CANCELLED'),('PENDING','PENDING')])
def test_mock_non_success_scenarios_never_claim_confirmed_payment(scenario,expected):
    from apps.finance.mock_gateway import start_charge
    outcome=start_charge(merchant_request_key='charge:'+str(uuid4()),invoice_reference=uuid4(),
        amount_irr=1000000,scenario=scenario)
    assert outcome.status==expected and outcome.confirmed_at is None


@pytest.mark.django_db(transaction=True)
def test_pending_mock_resolution_is_observed_from_provider_state():
    from apps.finance.mock_gateway import start_charge,get_charge
    pending=start_charge(merchant_request_key='charge:'+str(uuid4()),invoice_reference=uuid4(),
        amount_irr=1000000,scenario='PENDING',pending_seconds=0)
    assert pending.status=='PENDING' and pending.confirmed_at is None
    resolved=get_charge(pending.transaction_id)
    assert resolved.status=='SUCCESS' and resolved.confirmed_at is not None
    assert get_charge(pending.transaction_id)==resolved


@pytest.mark.django_db(transaction=True)
def test_mock_replay_cannot_rebind_amount_invoice_or_scenario():
    from apps.finance.mock_gateway import start_charge,MockGatewayError
    args={'merchant_request_key':'charge:'+str(uuid4()),'invoice_reference':uuid4(),'amount_irr':1000000,'scenario':'SUCCESS'}
    original=start_charge(**args)
    for changes in [{'amount_irr':2000000},{'invoice_reference':uuid4()},{'scenario':'FAILURE'}]:
        with pytest.raises(MockGatewayError,match='MOCK_IDEMPOTENCY_CONFLICT'):
            start_charge(**{**args,**changes})
    assert start_charge(**args)==original


@pytest.mark.django_db(transaction=True)
def test_mock_refund_returns_the_full_confirmed_charge_once():
    from apps.finance.mock_gateway import start_charge,start_refund,get_refund
    charge=start_charge(merchant_request_key='charge:'+str(uuid4()),invoice_reference=uuid4(),amount_irr=1000000)
    key='refund:'+str(uuid4())
    refunded=start_refund(merchant_request_key=key,charge_transaction_id=charge.transaction_id)
    assert refunded.status=='SUCCESS' and refunded.kind=='REFUND'
    assert refunded.parent_charge_id==charge.transaction_id
    assert refunded.invoice_reference==charge.invoice_reference
    assert refunded.amount_irr==1000000 and refunded.currency=='IRR'
    assert refunded.confirmed_at is not None
    assert start_refund(merchant_request_key=key,charge_transaction_id=charge.transaction_id)==refunded
    assert get_refund(refunded.transaction_id)==refunded


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('change',['amount','invoice','status','delete'])
def test_terminal_mock_facts_cannot_be_rewritten_or_deleted(change):
    from django.db import IntegrityError
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import MockTransaction
    charge=start_charge(merchant_request_key='charge:'+str(uuid4()),invoice_reference=uuid4(),amount_irr=1000000)
    rows=MockTransaction.objects.filter(pk=charge.transaction_id)
    with pytest.raises(IntegrityError),transaction.atomic():
        if change=='delete':rows.delete()
        elif change=='amount':rows.update(amount_irr=2000000)
        elif change=='invoice':rows.update(invoice_reference=uuid4())
        else:rows.update(status='PENDING',confirmed_at=None)


@pytest.mark.django_db(transaction=True)
def test_pending_mock_refund_does_not_claim_completion_before_provider_confirmation():
    from apps.finance.mock_gateway import start_charge,start_refund,get_refund
    charge=start_charge(merchant_request_key='charge:'+str(uuid4()),invoice_reference=uuid4(),amount_irr=1000000)
    refund=start_refund(merchant_request_key='refund:'+str(uuid4()),charge_transaction_id=charge.transaction_id,
        scenario='PENDING',pending_seconds=0)
    assert refund.status=='PENDING' and refund.confirmed_at is None
    confirmed=get_refund(refund.transaction_id)
    assert confirmed.status=='SUCCESS' and confirmed.confirmed_at is not None
    assert confirmed.parent_charge_id==charge.transaction_id and confirmed.amount_irr==1000000


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('operation',['charge','refund'])
def test_concurrent_mock_requests_reuse_one_provider_fact(operation):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.finance.mock_gateway import start_charge,start_refund
    invoice=uuid4();key=operation+':'+str(uuid4())
    parent=start_charge(merchant_request_key='charge:'+str(uuid4()),invoice_reference=invoice,amount_irr=1000000) if operation=='refund' else None
    ready=Barrier(2)
    def call(_):
        try:
            ready.wait(timeout=4)
            result=(start_refund(merchant_request_key=key,charge_transaction_id=parent.transaction_id) if parent else
                start_charge(merchant_request_key=key,invoice_reference=invoice,amount_irr=1000000))
            return result.transaction_id
        finally:connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        identities=list(pool.map(call,range(2)))
    assert identities[0]==identities[1]


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('kind',['charge','refund'])
def test_lost_initialization_response_can_be_recovered_by_merchant_key(kind):
    from apps.finance.mock_gateway import start_charge,start_refund,get_charge,get_refund
    invoice=uuid4();key=kind+':'+str(uuid4())
    if kind=='charge':
        original=start_charge(merchant_request_key=key,invoice_reference=invoice,amount_irr=1000000)
        recovered=get_charge(merchant_request_key=key)
    else:
        charge=start_charge(merchant_request_key='charge:'+str(uuid4()),invoice_reference=invoice,amount_irr=1000000)
        original=start_refund(merchant_request_key=key,charge_transaction_id=charge.transaction_id)
        recovered=get_refund(merchant_request_key=key)
    assert recovered==original


@pytest.mark.django_db(transaction=True)
def test_adapter_rejects_an_enclosing_business_transaction():
    from apps.engagements.commands import domain_transaction
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import MockTransaction
    with domain_transaction():
        with pytest.raises(RuntimeError,match='outside the business transaction'):
            start_charge(merchant_request_key='charge:'+str(uuid4()),invoice_reference=uuid4(),amount_irr=1000000)
    assert MockTransaction.objects.count()==0

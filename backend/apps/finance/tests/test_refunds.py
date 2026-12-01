from uuid import uuid4

import pytest

from apps.engagements.tests.test_requests import assessment_keys, demo_operator, private_verification_configuration
from apps.finance.tests.test_charge_ledger import accepted_invoice


def run_worker_process():
    """Run the real CLI in a fresh process against only pytest's guarded DB."""
    import subprocess
    import sys
    script="""
import django
django.setup()
from config.database_safety import verify_test_cluster
verify_test_cluster()
from django.db import connection
connection.close()
connection.settings_dict['NAME']='test_fcp_identity'
with connection.cursor() as cursor:
    cursor.execute('SELECT current_database(),current_user')
    assert cursor.fetchone()==('test_fcp_identity','fcp_test_runner')
from django.core.management import call_command
call_command('run_phase2_work',once=True,max_items=10)
"""
    result=subprocess.run([sys.executable,'-c',script],capture_output=True,text=True,timeout=20)
    assert result.returncode==0,result.stderr
    assert '"processed": 1' in result.stdout


@pytest.mark.django_db(transaction=True)
def test_refundable_capture_creates_one_full_durable_obligation_and_work(demo_operator,assessment_keys):
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import RefundObligation
    from apps.finance.services import reconcile_mock_charge,financial_summary
    from apps.engagements.models import WorkItem
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.get(charge_event=event)
    assert debt.invoice_id==invoice.pk and debt.amount_irr==1000000 and debt.state=='PENDING'
    assert debt.provider_request_key=='refund:'+str(event.pk) and debt.confirmed_event_id is None
    work=WorkItem.objects.get(kind='REFUND',resource_id=debt.pk)
    assert work.state=='PENDING' and work.completed_at is None
    assert reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id).pk==event.pk
    assert RefundObligation.objects.filter(charge_event=event).count()==1
    assert financial_summary(invoice.engagement)['refund_status']=='PENDING'


@pytest.mark.django_db(transaction=True)
def test_worker_returns_actual_full_refund_and_duplicate_execution_has_no_effect(demo_operator,assessment_keys):
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import RefundObligation,MockTransaction
    from apps.finance.services import reconcile_mock_charge,financial_summary
    from apps.engagements.models import WorkItem
    from apps.engagements.work import singleton_worker,process_due_work
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=900000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.get(charge_event=event)
    with singleton_worker() as worker:
        assert process_due_work(worker,max_items=10)==1
    debt.refresh_from_db()
    assert debt.state=='CONFIRMED' and debt.confirmed_event.amount_irr==900000
    assert WorkItem.objects.get(kind='REFUND',resource_id=debt.pk).state=='DONE'
    money=financial_summary(invoice.engagement)
    assert money['refund_due_irr']=='0' and money['refunded_irr']=='900000' and money['refund_status']=='CONFIRMED'
    from apps.finance.refunds import process_refund
    assert process_refund(debt.pk) is True
    assert MockTransaction.objects.filter(kind='REFUND',parent_charge_id=charge.transaction_id).count()==1
    with singleton_worker() as worker:
        assert process_due_work(worker,max_items=10)==0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('change',['amount','key','confirmation','delete'])
def test_refund_debt_identity_and_confirmation_cannot_be_forged(change,demo_operator,assessment_keys):
    from django.db import transaction,IntegrityError
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import RefundObligation
    from apps.finance.services import reconcile_mock_charge
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.filter(charge_event=event)
    with pytest.raises(IntegrityError),transaction.atomic():
        if change=='amount':debt.update(amount_irr=500000)
        elif change=='key':debt.update(provider_request_key='refund:'+str(uuid4()))
        elif change=='confirmation':debt.update(state='CONFIRMED',confirmed_event_id=event.pk)
        else:debt.delete()


@pytest.mark.django_db(transaction=True)
def test_worker_recovers_missing_refund_work_from_the_durable_debt(demo_operator,assessment_keys):
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import RefundObligation
    from apps.finance.services import reconcile_mock_charge,financial_summary
    from apps.engagements.models import WorkItem
    from apps.engagements.work import singleton_worker,process_due_work
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.get(charge_event=event)
    WorkItem.objects.filter(kind='REFUND',resource_id=debt.pk).delete()  # Isolated interrupted/imported-work fixture.
    with singleton_worker() as worker:
        assert process_due_work(worker,max_items=10)==1
    debt.refresh_from_db()
    assert debt.state=='CONFIRMED' and financial_summary(invoice.engagement)['refunded_irr']=='1000000'


@pytest.mark.django_db(transaction=True)
def test_outage_retains_pending_debt_and_recovers_after_worker_restart(demo_operator,assessment_keys):
    from unittest.mock import patch
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import RefundObligation
    from apps.finance.services import reconcile_mock_charge,financial_summary
    from apps.engagements.commands import database_now
    from apps.engagements.models import WorkItem
    from apps.engagements.work import singleton_worker,process_due_work
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.get(charge_event=event)
    with patch('apps.finance.refunds.get_refund',side_effect=TimeoutError('synthetic provider unavailable')):
        with singleton_worker() as worker:
            assert process_due_work(worker,max_items=10)==1
    debt.refresh_from_db();work=WorkItem.objects.get(kind='REFUND',resource_id=debt.pk)
    assert debt.state=='PENDING' and debt.last_error_code=='REFUND_VERIFICATION_UNAVAILABLE'
    assert debt.confirmed_event_id is None and work.state=='RETRY' and work.completed_at is None
    assert financial_summary(invoice.engagement)['refunded_irr']=='0'
    WorkItem.objects.filter(pk=work.pk).update(due_at=database_now())  # Retry scheduling fixture, no policy clock change.
    run_worker_process()
    debt.refresh_from_db()
    assert debt.state=='CONFIRMED' and financial_summary(invoice.engagement)['refunded_irr']=='1000000'


@pytest.mark.django_db(transaction=True)
def test_interruption_after_provider_commit_is_recovered_by_merchant_key(demo_operator,assessment_keys):
    from unittest.mock import patch
    from apps.finance.mock_gateway import start_charge,start_refund
    from apps.finance.models import RefundObligation,MockTransaction
    from apps.finance.services import reconcile_mock_charge,financial_summary
    from apps.engagements.models import WorkItem
    from apps.engagements.work import singleton_worker,process_due_work
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.get(charge_event=event)
    def committed_lost_response(**kwargs):
        start_refund(**kwargs)
        raise KeyboardInterrupt  # Process interruption, not a false provider failure.
    with pytest.raises(KeyboardInterrupt),patch('apps.finance.refunds.start_refund',side_effect=committed_lost_response):
        with singleton_worker() as worker:
            process_due_work(worker,max_items=10)
    debt.refresh_from_db();work=WorkItem.objects.get(kind='REFUND',resource_id=debt.pk)
    assert debt.state=='RUNNING' and debt.confirmed_event_id is None and work.state=='RUNNING'
    assert financial_summary(invoice.engagement)['refunded_irr']=='0'
    assert MockTransaction.objects.filter(kind='REFUND',parent_charge_id=charge.transaction_id,status='SUCCESS').count()==1
    with singleton_worker() as worker:
        assert process_due_work(worker,max_items=10)==1
    debt.refresh_from_db()
    assert debt.state=='CONFIRMED' and financial_summary(invoice.engagement)['refunded_irr']=='1000000'
    assert MockTransaction.objects.filter(kind='REFUND',parent_charge_id=charge.transaction_id).count()==1


@pytest.mark.django_db(transaction=True)
def test_pending_provider_refund_does_not_become_returned_until_actual_confirmation(demo_operator,assessment_keys):
    import time
    from apps.finance.mock_gateway import start_charge,start_refund
    from apps.finance.models import RefundObligation
    from apps.finance.refunds import process_refund
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.get(charge_event=event)
    start_refund(merchant_request_key=debt.provider_request_key,charge_transaction_id=charge.transaction_id,scenario='PENDING')
    assert process_refund(debt.pk) is False
    debt.refresh_from_db()
    assert debt.state=='PENDING' and debt.confirmed_event_id is None
    assert financial_summary(invoice.engagement)['refund_due_irr']=='1000000'
    time.sleep(5.1)  # Real documented synthetic provider delay, no altered database/policy clock.
    assert process_refund(debt.pk) is True
    assert financial_summary(invoice.engagement)['refunded_irr']=='1000000'


@pytest.mark.django_db(transaction=True)
def test_refundable_sql_transfer_cannot_commit_without_its_durable_debt(demo_operator,assessment_keys):
    from django.db import connection,IntegrityError
    from apps.engagements.commands import domain_transaction
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import ProviderEvent
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    with pytest.raises(IntegrityError,match='requires durable obligation'),domain_transaction():
        event=ProviderEvent.objects.create(provider_transaction_id=charge.transaction_id,event_kind='CHARGE_CONFIRMED',
            invoice=invoice,amount_irr=1000000,provider_confirmed_at=charge.confirmed_at)
        with connection.cursor() as cursor:
            cursor.execute('SELECT public.fcp_post_transfer(%s,%s,%s,%s)',['CAPTURE_REFUND_DUE',event.pk,event.pk,None])
    assert not ProviderEvent.objects.filter(provider_transaction_id=charge.transaction_id).exists()


@pytest.mark.django_db(transaction=True)
def test_independent_extra_refunds_preserve_primary_hold_and_reserved_capacity(demo_operator,assessment_keys):
    from apps.engagements.commands import domain_transaction
    from apps.engagements.work import singleton_worker,process_due_work
    from apps.finance.models import PaymentAttempt,RefundObligation
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice();attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    charge=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=1000000)
    primary=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk)
    for _ in range(2):
        extra=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
        reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=extra.transaction_id)
    with singleton_worker() as worker:
        assert process_due_work(worker,max_items=10)==2
    money=financial_summary(invoice.engagement)
    assert money['held_irr']=='1000000' and money['refunded_irr']=='2000000' and money['refund_due_irr']=='0'
    assert RefundObligation.objects.filter(invoice=invoice,state='CONFIRMED').count()==2
    assert not RefundObligation.objects.filter(charge_event=primary).exists()
    invoice.engagement.offering.refresh_from_db()
    assert invoice.engagement.offering.occupied_count==1


@pytest.mark.django_db(transaction=True)
def test_operator_can_retry_existing_blocked_debt_without_discretionary_refund(demo_operator,assessment_keys,capsys):
    from django.core.management import call_command
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import RefundObligation
    from apps.finance.services import reconcile_mock_charge
    from apps.engagements.models import WorkItem
    from apps.engagements.work import singleton_worker,process_due_work
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.get(charge_event=event)
    WorkItem.objects.filter(kind='REFUND',resource_id=debt.pk).update(state='BLOCKED',attempts=10,last_error_code='HANDLER_FAILED')
    call_command('retry_phase2_refund',obligation_id=str(debt.pk))
    assert '"retry_scheduled": true' in capsys.readouterr().out
    assert WorkItem.objects.get(kind='REFUND',resource_id=debt.pk).attempts==0
    debt.refresh_from_db()
    assert debt.state=='PENDING' and debt.confirmed_event_id is None
    with singleton_worker() as worker:
        assert process_due_work(worker,max_items=10)==1
    call_command('retry_phase2_refund',obligation_id=str(debt.pk))
    assert '"retry_scheduled": false' in capsys.readouterr().out


@pytest.mark.django_db(transaction=True)
def test_concurrent_refund_reconciliation_returns_one_actual_amount(demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.finance.mock_gateway import start_charge
    from apps.finance.models import RefundObligation,MockTransaction
    from apps.finance.refunds import process_refund
    from apps.finance.services import reconcile_mock_charge,financial_summary
    invoice=accepted_invoice()
    charge=start_charge(merchant_request_key='extra:'+str(uuid4()),invoice_reference=invoice.pk,amount_irr=1000000)
    event=reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id)
    debt=RefundObligation.objects.get(charge_event=event);ready=Barrier(2)
    def process(_):
        try:
            ready.wait(timeout=4)
            return process_refund(debt.pk)
        finally:connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(process,range(2)))
    assert results==[True,True]
    assert MockTransaction.objects.filter(kind='REFUND',parent_charge_id=charge.transaction_id).count()==1
    assert financial_summary(invoice.engagement)['refunded_irr']=='1000000'

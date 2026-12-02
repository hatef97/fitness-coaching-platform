"""Full durable debts; no public or discretionary refund entry point."""
from contextlib import contextmanager

from django.db import connection

from apps.coaching.models import CoachOffering
from apps.engagements.commands import database_now,domain_transaction
from apps.engagements.models import Engagement,WorkItem,WorkKind
from apps.engagements.work import enqueue_work
from .models import Invoice,ProviderEvent,RefundObligation
from .mock_gateway import MockGatewayError,get_refund,start_refund


def ensure_refund_obligation(charge_event_id):
    """Called by the transfer service inside the same owning transaction."""
    if not connection.in_atomic_block:
        raise RuntimeError('Refund obligation requires the owning domain transaction')
    charge=ProviderEvent.objects.get(pk=charge_event_id,event_kind='CHARGE_CONFIRMED')
    debt,_=RefundObligation.objects.get_or_create(charge_event=charge,defaults={
        'invoice_id':charge.invoice_id,'amount_irr':charge.amount_irr,
        'provider_request_key':'refund:'+str(charge.pk)})
    enqueue_work(kind=WorkKind.REFUND,dedupe_key='refund:'+str(charge.pk),
        resource_type='refund',resource_id=debt.pk)
    return debt


def scan_refund_work(*,limit=50):
    """Bounded singleton-worker repair; existing BLOCKED work stays visible."""
    missing=RefundObligation.objects.exclude(state='CONFIRMED').exclude(
        pk__in=WorkItem.objects.filter(kind=WorkKind.REFUND).values('resource_id')).order_by('created_at','id')[:limit]
    for debt in missing:
        enqueue_work(kind=WorkKind.REFUND,dedupe_key=debt.provider_request_key,
            resource_type='refund',resource_id=debt.pk)


@contextmanager
def _locked_debt(debt_id):
    selected=RefundObligation.objects.select_related(
        'invoice__engagement__athlete_profile','invoice__engagement__offering__coach_profile').get(pk=debt_id)
    engagement=selected.invoice.engagement
    with domain_transaction(related_user_ids=[engagement.athlete_profile.user_id,engagement.offering.coach_profile.user_id]):
        CoachOffering.objects.select_for_update().get(pk=engagement.offering_id)
        Engagement.objects.select_for_update().get(pk=engagement.pk)
        Invoice.objects.select_for_update().get(pk=selected.invoice_id)
        # The verified event is immutable and needs no row lock. Locking every
        # joined table would require forbidden UPDATE rights on ProviderEvent.
        yield RefundObligation.objects.select_for_update(of=('self',)).select_related('charge_event').get(pk=debt_id)


def _pending(debt_id,code):
    with _locked_debt(debt_id) as debt:
        if debt.state!='CONFIRMED':
            debt.state='PENDING';debt.last_error_code=code;debt.updated_at=database_now()
            debt.save(update_fields=['state','last_error_code','updated_at'])


def retry_blocked_refund(debt_id):
    """Operator maintenance: requeue only an existing debt, never grant a refund."""
    with _locked_debt(debt_id) as debt:
        if debt.state=='CONFIRMED':return False
        item=WorkItem.objects.select_for_update().filter(kind=WorkKind.REFUND,resource_id=debt.pk,state='BLOCKED').first()
        if item is None:return False
        now=database_now()
        item.state='PENDING';item.attempts=0;item.due_at=now;item.updated_at=now;item.last_error_code=''
        item.save(update_fields=['state','attempts','due_at','updated_at','last_error_code'])
        debt.state='PENDING';debt.last_error_code='';debt.updated_at=now
        debt.save(update_fields=['state','last_error_code','updated_at'])
        return True


def process_refund(debt_id):
    """System worker operation. Query stable identity after any uncertain result."""
    with _locked_debt(debt_id) as debt:
        if debt.state=='CONFIRMED':return True
        debt.state='RUNNING';debt.last_error_code='';debt.updated_at=database_now()
        debt.save(update_fields=['state','last_error_code','updated_at'])
        provider_key=debt.provider_request_key
        charge_id=debt.charge_event.provider_transaction_id
        invoice_id=debt.invoice_id;charge_event_id=debt.charge_event_id
    # No domain/work transaction is held while the independently committed
    # provider operation runs. A crash here leaves the full durable debt intact.
    try:
        try:fact=get_refund(merchant_request_key=provider_key)
        except MockGatewayError as error:
            if error.code!='MOCK_TRANSACTION_NOT_FOUND':raise
            fact=start_refund(merchant_request_key=provider_key,charge_transaction_id=charge_id)
        from .services import reconcile_mock_refund
        event=reconcile_mock_refund(invoice_id=invoice_id,provider_transaction_id=fact.transaction_id,
            charge_event_id=charge_event_id)
        if event is None:
            _pending(debt_id,'PROVIDER_REFUND_FAILED' if fact.status in ('FAILED','CANCELLED') else 'OUTCOME_UNCONFIRMED')
            return False
        return True
    except Exception:
        _pending(debt_id,'REFUND_VERIFICATION_UNAVAILABLE')
        raise  # The worker records only a safe error code, never exception text.

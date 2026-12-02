"""Bounded discovery of independently confirmed synthetic provider charges.

Known merchant attempts retain their existing verification owner/work identity.
Provider-row queries only discover work; the handler re-queries the adapter and
the normal verified accounting service remains the sole posting path.
"""
from django.db.models import Q

from apps.engagements.commands import database_now,domain_transaction
from apps.engagements.models import WorkItem
from apps.engagements.work import enqueue_work
from .models import MockTransaction,PaymentAttempt,ProviderEvent
from .mock_gateway import get_charge
from .services import reconcile_mock_charge


def scan_independent_charge_work(*,limit=50):
    now=database_now()
    facts=MockTransaction.objects.filter(kind='CHARGE').filter(
        Q(status='SUCCESS')|Q(status='PENDING',resolve_after__lte=now)).exclude(
        merchant_request_key__in=PaymentAttempt.objects.values('provider_request_key')).exclude(
        pk__in=ProviderEvent.objects.values('provider_transaction_id')).exclude(
        pk__in=WorkItem.objects.filter(kind='VERIFY_PAYMENT',resource_type='provider_charge').values('resource_id'))
    for fact in facts.order_by('created_at','id')[:limit]:
        enqueue_work(kind='VERIFY_PAYMENT',dedupe_key='verify-charge:'+str(fact.pk),
            resource_type='provider_charge',resource_id=fact.pk)


def reconcile_independent_charge(charge_id):
    fact=get_charge(charge_id)
    reconcile_mock_charge(invoice_id=fact.invoice_reference,provider_transaction_id=fact.transaction_id)
    return fact.status!='PENDING'


def retry_blocked_payment(attempt_id):
    """Requeue existing verification after diagnosis, never override an outcome."""
    selected=PaymentAttempt.objects.select_related('invoice__engagement__athlete_profile',
        'invoice__engagement__offering__coach_profile').get(pk=attempt_id)
    engagement=selected.invoice.engagement
    with domain_transaction(related_user_ids=[engagement.athlete_profile.user_id,engagement.offering.coach_profile.user_id]):
        attempt=PaymentAttempt.objects.select_for_update().get(pk=attempt_id)
        if attempt.status not in ('CREATED','PENDING'):return False
        return _requeue_blocked_verification('payment_attempt',attempt.pk)


def retry_blocked_independent_charge(charge_id):
    fact=MockTransaction.objects.get(pk=charge_id,kind='CHARGE')
    with domain_transaction():
        return _requeue_blocked_verification('provider_charge',fact.pk)


def _requeue_blocked_verification(resource_type,resource_id):
    """Caller holds the domain gate; only queue metadata changes here."""
    item=WorkItem.objects.select_for_update().filter(kind='VERIFY_PAYMENT',resource_type=resource_type,
        resource_id=resource_id,state='BLOCKED').first()
    if item is None:return False
    now=database_now()
    item.state='PENDING';item.attempts=0;item.due_at=now;item.updated_at=now;item.last_error_code=''
    item.save(update_fields=['state','attempts','due_at','updated_at','last_error_code'])
    return True

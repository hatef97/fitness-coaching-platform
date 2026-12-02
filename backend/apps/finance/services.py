"""Verified financial facts, conserved postings and non-sensitive projections."""
from datetime import timedelta

from django.db import connection
from django.db.models import F

from apps.accounts.services import public_account_eligible
from apps.assessments.models import ConsentGrant
from apps.coaching.models import CoachOffering
from apps.coaching.services import public_offerings
from apps.engagements.commands import database_now,domain_transaction
from apps.engagements.models import Engagement
from apps.engagements.services import expire_engagement_due,activate_verified_engagement
from apps.security_audit.services import record_business_event
from .models import Invoice,PaymentAttempt,ProviderEvent
from .mock_gateway import get_charge,get_refund


class FinancialError(Exception):
    def __init__(self,code):
        self.code=code
        super().__init__(code)


def payment_attempt_reference(attempt,*,engagement_state):
    state='PENDING_VERIFICATION' if attempt.status in ('CREATED','PENDING') else attempt.status
    return {'id':str(attempt.pk),'state':state,'awaiting_mock_action':
        attempt.status=='CREATED' and attempt.mock_scenario is None and engagement_state=='ACCEPTED'}


def financial_summary(engagement):
    # One statement snapshot: never mix old balances with a new confirmed event.
    with connection.cursor() as cursor:
        cursor.execute("""SELECT i.id,i.amount_irr,
          (SELECT COUNT(*) FROM finance_providerevent e WHERE e.invoice_id=i.id AND e.event_kind='CHARGE_CONFIRMED'),
          COALESCE(SUM(CASE WHEN p.to_bucket='ESCROW_HELD' THEN p.amount_irr WHEN p.from_bucket='ESCROW_HELD' THEN -p.amount_irr ELSE 0 END),0),
          COALESCE(SUM(CASE WHEN p.to_bucket='REFUND_DUE' THEN p.amount_irr WHEN p.from_bucket='REFUND_DUE' THEN -p.amount_irr ELSE 0 END),0),
          COALESCE(SUM(CASE WHEN p.to_bucket='PROVIDER_RETURNED' THEN p.amount_irr ELSE 0 END),0),
          (SELECT a.status FROM finance_paymentattempt a WHERE a.invoice_id=i.id ORDER BY a.created_at DESC,a.id DESC LIMIT 1),
          EXISTS(SELECT FROM finance_paymentattempt a WHERE a.invoice_id=i.id AND a.status IN ('CREATED','PENDING')),clock_timestamp()
          FROM finance_invoice i LEFT JOIN finance_ledgerposting p ON p.invoice_id=i.id
          WHERE i.engagement_id=%s GROUP BY i.id""",[engagement.pk])
        row=cursor.fetchone()
    if row is None:return None
    invoice_id,amount,count,held,due,returned,attempt_status,has_unresolved,now=row
    payment_status=('PENDING_VERIFICATION' if has_unresolved else 'CONFIRMED' if count
        else 'FAILED' if attempt_status in ('FAILED','CANCELLED') else 'UNPAID')
    return {'invoice_id':str(invoice_id),'invoice_amount_irr':str(amount),'currency':'IRR',
        'payment_status':payment_status,'held_irr':str(int(held)),'refund_due_irr':str(int(due)),
        'refunded_irr':str(int(returned)),'refund_status':'PENDING' if due else 'CONFIRMED' if returned else 'NONE',
        'confirmed_charge_count':count,'server_now':now}


def invoice_projection(invoice):
    return {'id':str(invoice.pk),'engagement_id':str(invoice.engagement_id),'amount_irr':str(invoice.amount_irr),
        'amount_toman':str(invoice.amount_irr//10),'currency':invoice.currency,
        'financial':financial_summary(invoice.engagement)}


def post_transfer(*,kind,charge_event_id,provider_event_id=None,closure_reference=None):
    if not connection.in_atomic_block:raise RuntimeError('Posting requires the owning domain transaction')
    with connection.cursor() as cursor:
        cursor.execute('SELECT public.fcp_post_transfer(%s,%s,%s,%s)',
            [kind,charge_event_id,provider_event_id,closure_reference])
        posting_id=cursor.fetchone()[0]
    if kind in ('CAPTURE_REFUND_DUE','HOLD_TO_REFUND_DUE'):
        from .refunds import ensure_refund_obligation
        ensure_refund_obligation(charge_event_id)
    elif kind=='REFUND_CONFIRMED':
        from .models import RefundObligation
        debt=RefundObligation.objects.select_for_update().get(charge_event_id=charge_event_id)
        debt.state='CONFIRMED';debt.confirmed_event_id=provider_event_id
        debt.last_error_code='';debt.updated_at=database_now()
        debt.save(update_fields=['state','confirmed_event','last_error_code','updated_at'])
    return posting_id


def reconcile_mock_charge(*,invoice_id,provider_transaction_id,attempt_id=None):
    """System reconciliation; public callers must authenticate/authorize before it.

    Provider IO completes before the domain gate. Eligible activation commits
    with the verified primary/hold; no program delivery is implied.
    """
    fact=get_charge(provider_transaction_id)
    selected=Invoice.objects.select_related('engagement__athlete_profile','engagement__offering__coach_profile').get(pk=invoice_id)
    if fact.invoice_reference!=selected.pk or fact.currency!='IRR' or fact.kind!='CHARGE':
        raise FinancialError('PROVIDER_IDENTITY_MISMATCH')
    parties=[selected.engagement.athlete_profile.user_id,selected.engagement.offering.coach_profile.user_id]
    with domain_transaction(related_user_ids=parties):
        offering=CoachOffering.objects.select_for_update().get(pk=selected.engagement.offering_id)
        engagement=Engagement.objects.select_for_update().select_related('athlete_profile__user').get(pk=selected.engagement_id)
        from apps.assessments.services import lock_assessment_rows
        lock_assessment_rows([engagement.pk])  # A due closure must precede finance locks.
        invoice=Invoice.objects.select_for_update().get(pk=invoice_id)
        attempts=PaymentAttempt.objects.select_for_update()
        attempt=attempts.filter(pk=attempt_id).first() if attempt_id else attempts.filter(provider_request_key=fact.merchant_request_key).first()
        if ((attempt_id and attempt is None) or (attempt and (attempt.invoice_id!=invoice.pk or
                attempt.provider_request_key!=fact.merchant_request_key or attempt.provider_charge_id not in (None,fact.transaction_id)))):
            raise FinancialError('PROVIDER_IDENTITY_MISMATCH')
        now=database_now()
        expire_engagement_due(engagement,now)
        existing=ProviderEvent.objects.filter(provider_transaction_id=fact.transaction_id).first()
        if existing is not None:
            if existing.invoice_id!=invoice.pk:raise FinancialError('PROVIDER_IDENTITY_MISMATCH')
            return existing
        previous_status=attempt.status if attempt else None
        if fact.status!='SUCCESS':
            if attempt and previous_status in ('CREATED','PENDING'):
                attempt.status='PENDING' if fact.status=='PENDING' else fact.status
                attempt.provider_charge_id=fact.transaction_id;attempt.last_checked_at=now
                attempt.next_check_at=now+timedelta(seconds=5) if fact.status=='PENDING' else None
                attempt.updated_at=now
                attempt.save(update_fields=['status','provider_charge_id','last_checked_at','next_check_at','updated_at'])
            return None
        event=ProviderEvent.objects.create(provider_transaction_id=fact.transaction_id,event_kind='CHARGE_CONFIRMED',
            disposition='NORMAL' if fact.amount_irr==invoice.amount_irr else 'REFUND_ONLY',invoice=invoice,attempt=attempt,
            amount_irr=fact.amount_irr,currency=fact.currency,provider_confirmed_at=fact.confirmed_at)
        if attempt and previous_status in ('CREATED','PENDING'):
            attempt.status='CONFIRMED';attempt.provider_charge_id=fact.transaction_id
            attempt.last_checked_at=now;attempt.next_check_at=None
            attempt.updated_at=now
            attempt.save(update_fields=['status','provider_charge_id','last_checked_at','next_check_at','updated_at'])
        eligible=(engagement.state=='ACCEPTED' and database_now()<engagement.payment_due_at
            and invoice.primary_charge_event_id is None and event.disposition=='NORMAL'
            and attempt is not None and previous_status in ('CREATED','PENDING')
            and public_offerings().filter(pk=offering.pk).exists()
            and public_account_eligible(engagement.athlete_profile.user)
            and engagement.athlete_profile.participation_status=='ADULT_DECLARED'
            and ConsentGrant.objects.filter(section__engagement=engagement,section__kind='INITIAL',
                section__deletion_effective_at__isnull=True,section__shared_payload__isnull=False,
                shared_revision=F('section__shared_revision'),recipient_offering=offering,revoked_at__isnull=True).exists())
        if eligible:
            invoice.primary_charge_event=event;invoice.save(update_fields=['primary_charge_event'])
        post_transfer(kind='CAPTURE_HOLD' if eligible else 'CAPTURE_REFUND_DUE',charge_event_id=event.pk,provider_event_id=event.pk)
        if eligible:
            activate_verified_engagement(engagement,database_now())
        record_business_event('PAYMENT_OBSERVED',resource_kind='invoice',resource_id=invoice.pk)
        return event


def reconcile_mock_refund(*,invoice_id,provider_transaction_id,charge_event_id):
    """Record only an independently queried actual full refund; retries are no-ops."""
    fact=get_refund(provider_transaction_id)
    selected=Invoice.objects.select_related('engagement__athlete_profile','engagement__offering__coach_profile').get(pk=invoice_id)
    if fact.invoice_reference!=selected.pk or fact.currency!='IRR' or fact.kind!='REFUND':
        raise FinancialError('PROVIDER_IDENTITY_MISMATCH')
    if fact.status!='SUCCESS':return None
    parties=[selected.engagement.athlete_profile.user_id,selected.engagement.offering.coach_profile.user_id]
    with domain_transaction(related_user_ids=parties):
        CoachOffering.objects.select_for_update().get(pk=selected.engagement.offering_id)
        Engagement.objects.select_for_update().get(pk=selected.engagement_id)
        invoice=Invoice.objects.select_for_update().get(pk=invoice_id)
        charge=ProviderEvent.objects.filter(pk=charge_event_id,invoice=invoice,event_kind='CHARGE_CONFIRMED').first()
        if (charge is None or charge.provider_transaction_id!=fact.parent_charge_id or charge.amount_irr!=fact.amount_irr):
            raise FinancialError('PROVIDER_IDENTITY_MISMATCH')
        existing=ProviderEvent.objects.filter(provider_transaction_id=fact.transaction_id).first()
        if existing is not None:
            if existing.charge_event_id!=charge.pk:raise FinancialError('PROVIDER_IDENTITY_MISMATCH')
            return existing
        event=ProviderEvent.objects.create(provider_transaction_id=fact.transaction_id,event_kind='REFUND_CONFIRMED',
            invoice=invoice,charge_event=charge,amount_irr=fact.amount_irr,currency=fact.currency,
            provider_confirmed_at=fact.confirmed_at)
        post_transfer(kind='REFUND_CONFIRMED',charge_event_id=charge.pk,provider_event_id=event.pk)
        record_business_event('REFUND_CONFIRMED',resource_kind='invoice',resource_id=invoice.pk)
        return event

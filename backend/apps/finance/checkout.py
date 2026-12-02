"""Owned public checkout commands; provider operations run after commit."""
import os
from uuid import uuid4

from django.db.models import F,Q

from apps.accounts.services import public_account_eligible
from apps.assessments.models import ConsentGrant
from apps.assessments.services import lock_assessment_rows
from apps.coaching.models import CoachOffering
from apps.coaching.services import public_offerings
from apps.engagements.commands import CommandError,CommandResult,database_now,domain_transaction
from apps.engagements.models import Engagement,WorkItem,OPEN_STATES
from apps.engagements.services import own_engagement,require_athlete,engagement_projection,effective_lifecycle
from apps.engagements.transitions import execute_party_transition
from apps.engagements.work import enqueue_work
from .models import Invoice,PaymentAttempt
from .mock_gateway import MockGatewayError,get_charge,start_charge
from .services import reconcile_mock_charge,payment_attempt_reference


def own_attempt(user,attempt_id):
    require_athlete(user)
    attempt=PaymentAttempt.objects.select_related('invoice__engagement__athlete_profile',
        'invoice__engagement__offering__coach_profile').filter(pk=attempt_id,invoice__engagement__athlete_profile__user=user).first()
    if attempt is None:raise CommandError('NOT_FOUND',404)
    return attempt


def attempt_projection(attempt,user):
    attempt.refresh_from_db()
    engagement=own_engagement(user,attempt.invoice.engagement_id)
    detail=engagement_projection(engagement,user)
    return {**payment_attempt_reference(attempt,engagement_state=detail['effective_state']),'invoice_id':str(attempt.invoice_id),
        'mock_action_url':f'/api/v1/payment-attempts/{attempt.pk}/mock-outcome/',
        'status_url':f'/api/v1/payment-attempts/{attempt.pk}/','next_check_at':attempt.next_check_at,
        'engagement':detail,'financial':detail['financial']}


def _eligible_invoice(selected):
    offering=CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
    engagement=Engagement.objects.select_for_update().select_related('athlete_profile__user').get(pk=selected.pk)
    lock_assessment_rows([engagement.pk])
    if engagement.state!='ACCEPTED':raise CommandError('INVALID_TRANSITION')
    if effective_lifecycle(engagement,database_now())[0]!='ACCEPTED':raise CommandError('ENGAGEMENT_EXPIRED')
    if (not public_account_eligible(engagement.athlete_profile.user) or
            engagement.athlete_profile.participation_status!='ADULT_DECLARED' or
            not public_offerings().filter(pk=offering.pk).exists()):raise CommandError('PARTICIPATION_UNAVAILABLE',403)
    if not ConsentGrant.objects.filter(section__engagement=engagement,section__kind='INITIAL',
            section__deletion_effective_at__isnull=True,section__shared_payload__isnull=False,
            shared_revision=F('section__shared_revision'),recipient_offering=offering,revoked_at__isnull=True).exists():
        raise CommandError('CONSENT_REQUIRED',400)
    return Invoice.objects.select_for_update().get(engagement=engagement)


def create_attempt(*,user,session_id,request_key,engagement_id):
    require_athlete(user);selected=own_engagement(user,engagement_id);attempt_id=uuid4()
    def authorize(context,resource_type,resource_id):own_attempt(context.actor,resource_id)
    def apply(context):
        require_athlete(context.actor);own_engagement(context.actor,engagement_id)
        invoice=_eligible_invoice(selected)
        current=PaymentAttempt.objects.select_for_update().filter(invoice=invoice,status__in=['CREATED','PENDING']).first()
        if current:return CommandResult('payment_attempt',current.pk,202)
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=request_key,
            provider_request_key='charge:'+str(attempt_id))
        return CommandResult('payment_attempt',attempt.pk,201)
    result=execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,
        related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],
        operation='CREATE_PAYMENT',request_key=request_key,payload={'engagement_id':str(engagement_id)},
        apply=apply,authorize_replay=authorize)
    return attempt_projection(own_attempt(user,result.resource_id),user),result.status_code


def select_mock_outcome(*,user,session_id,request_key,attempt_id,scenario):
    if os.environ.get('FCP_ENVIRONMENT') not in {'test','demo'}:raise CommandError('MOCK_UNAVAILABLE',503)
    attempt=own_attempt(user,attempt_id);selected=attempt.invoice.engagement
    def authorize(context,resource_type,resource_id):own_attempt(context.actor,resource_id)
    def apply(context):
        own_attempt(context.actor,attempt_id)
        _eligible_invoice(selected)
        current=PaymentAttempt.objects.select_for_update().get(pk=attempt_id)
        if current.status!='CREATED' or current.mock_scenario is not None:raise CommandError('MOCK_OUTCOME_ALREADY_SELECTED')
        current.mock_scenario=scenario;current.updated_at=database_now()
        current.save(update_fields=['mock_scenario','updated_at'])
        enqueue_work(kind='VERIFY_PAYMENT',dedupe_key='payment:'+str(current.pk),
            resource_type='payment_attempt',resource_id=current.pk)
        return CommandResult('payment_attempt',current.pk)
    execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,
        related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],
        operation='VERIFY_PAYMENT',request_key=request_key,payload={'action':'MOCK_OUTCOME','attempt_id':str(attempt_id),'scenario':scenario},
        apply=apply,authorize_replay=authorize)
    try:
        process_payment_attempt(attempt.pk)
    except (TimeoutError,ConnectionError):
        # Selection/identity already committed; unknown is never definitive failure.
        return attempt_projection(attempt,user),202
    result=attempt_projection(attempt,user)
    return result,202 if result['state']=='PENDING_VERIFICATION' else 200


def process_payment_attempt(attempt_id):
    """System reconciliation at the provider boundary; no enclosing transaction."""
    attempt=PaymentAttempt.objects.select_related('invoice').get(pk=attempt_id)
    if _finish_verified_work(attempt):return True
    try:fact=get_charge(merchant_request_key=attempt.provider_request_key)
    except MockGatewayError as error:
        if error.code!='MOCK_TRANSACTION_NOT_FOUND':raise
        selected=Engagement.objects.select_related('athlete_profile','offering__coach_profile').get(pk=attempt.invoice.engagement_id)
        scenario='CANCEL'
        # A known closure must not manufacture a new successful charge during
        # recovery. Record an actual no-charge Mock cancellation instead. If a
        # concurrent initialization already committed, re-query its stable key.
        with domain_transaction(related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id]):
            try:_eligible_invoice(selected)
            except CommandError:pass
            else:
                if attempt.mock_scenario is None:return False  # Still awaiting the owner's action.
                scenario=attempt.mock_scenario
        fact=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=attempt.invoice_id,
            amount_irr=attempt.invoice.amount_irr,scenario=scenario)
    reconcile_mock_charge(invoice_id=attempt.invoice_id,provider_transaction_id=fact.transaction_id,attempt_id=attempt.pk)
    attempt.refresh_from_db()
    return _finish_verified_work(attempt)


def _finish_verified_work(attempt):
    if attempt.status not in ('CONFIRMED','FAILED','CANCELLED'):return False
    now=database_now()
    # An HTTP verification may finish the same durable work before the worker.
    # Leave RUNNING ownership to the singleton's existing completion/recovery.
    WorkItem.objects.filter(kind='VERIFY_PAYMENT',resource_id=attempt.pk,
        state__in=['PENDING','RETRY','BLOCKED']).update(state='DONE',completed_at=now,
            updated_at=now,last_error_code='')
    return True


def scan_payment_work(*,limit=50):
    """Repair missing work only; awaiting an owner action is not a failed job."""
    now=database_now()
    candidates=PaymentAttempt.objects.filter(status__in=['CREATED','PENDING']).filter(
        Q(mock_scenario__isnull=False)|Q(provider_charge_id__isnull=False)|
        ~Q(invoice__engagement__state__in=OPEN_STATES)|Q(invoice__engagement__payment_due_at__lte=now))
    missing=candidates.exclude(pk__in=WorkItem.objects.filter(kind='VERIFY_PAYMENT').values('resource_id'))
    for attempt in missing.order_by('created_at','id')[:limit]:
        enqueue_work(kind='VERIFY_PAYMENT',dedupe_key='payment:'+str(attempt.pk),
            resource_type='payment_attempt',resource_id=attempt.pk,due_at=attempt.next_check_at or now)


def verify_attempt(*,user,session_id,request_key,attempt_id):
    attempt=own_attempt(user,attempt_id);selected=attempt.invoice.engagement
    def authorize(context,resource_type,resource_id):own_attempt(context.actor,resource_id)
    def apply(context):
        own_attempt(context.actor,attempt_id)
        enqueue_work(kind='VERIFY_PAYMENT',dedupe_key='payment:'+str(attempt_id),
            resource_type='payment_attempt',resource_id=attempt_id)
        return CommandResult('payment_attempt',attempt_id)
    execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,
        related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],
        operation='VERIFY_PAYMENT',request_key=request_key,payload={'action':'VERIFY','attempt_id':str(attempt_id)},
        apply=apply,authorize_replay=authorize)
    try:process_payment_attempt(attempt_id)
    except (TimeoutError,ConnectionError):pass
    result=attempt_projection(attempt,user)
    return result,202 if result['state']=='PENDING_VERIFICATION' else 200

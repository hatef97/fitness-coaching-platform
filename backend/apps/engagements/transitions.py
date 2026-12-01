"""Owned finite engagement transitions under the existing short domain gate."""
from datetime import timedelta

from django.db.models import F
from django.db import IntegrityError
from django.views.decorators.debug import sensitive_variables

from apps.accounts.services import public_account_eligible
from apps.assessments.models import ConsentGrant
from apps.coaching.models import CoachOffering
from apps.coaching.services import public_offerings
from apps.finance.models import Invoice
from apps.security_audit.services import record_business_event
from .commands import CommandError, CommandResult, database_now, execute_command
from .models import Engagement,OPEN_STATES
from .policy import PAYMENT_HOURS
from .services import own_engagement, expire_offering_due, engagement_projection, close_engagement, effective_lifecycle, materialize_expiration
from .work import enqueue_work


def accept_request(*,user,session_id,request_key,engagement_id,expected_revision):
    selected=own_engagement(user,engagement_id)

    def authorize(context,resource_type,resource_id):
        engagement=own_engagement(context.actor,resource_id)
        if context.actor.account_category!='COACH' or engagement.offering.coach_profile.user_id!=context.actor.pk:
            raise CommandError('ROLE_FORBIDDEN',403)

    def apply(context):
        authorize(context,'engagement',engagement_id)
        offering=CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
        expire_offering_due(offering)
        engagement=Engagement.objects.select_for_update().select_related('athlete_profile__user').get(pk=engagement_id)
        if engagement.state!='REQUESTED':raise CommandError('INVALID_TRANSITION')
        if engagement.version!=expected_revision:raise CommandError('STALE_REVISION')
        if not public_offerings().filter(pk=offering.pk).exists() or not public_account_eligible(engagement.athlete_profile.user):
            raise CommandError('PARTICIPATION_INELIGIBLE',403)
        if engagement.athlete_profile.participation_status!='ADULT_DECLARED':raise CommandError('PARTICIPATION_INELIGIBLE',403)
        if not ConsentGrant.objects.filter(section__engagement=engagement,section__kind='INITIAL',
                section__deletion_effective_at__isnull=True,section__shared_payload__isnull=False,
                shared_revision=F('section__shared_revision'),recipient_offering=offering,revoked_at__isnull=True).exists():
            raise CommandError('CONSENT_REQUIRED',403)
        offering.refresh_from_db(fields=['occupied_count','capacity_limit'])
        if offering.occupied_count>=offering.capacity_limit:raise CommandError('CAPACITY_EXHAUSTED')
        now=database_now()
        if now>=engagement.response_due_at:raise CommandError('ENGAGEMENT_EXPIRED')
        engagement.state='ACCEPTED';engagement.accepted_at=now;engagement.payment_due_at=now+timedelta(hours=PAYMENT_HOURS)
        engagement.version+=1
        engagement.save(update_fields=['state','accepted_at','payment_due_at','version','updated_at'])
        Invoice.objects.create(engagement=engagement,amount_irr=engagement.price_irr)
        enqueue_work(kind='EXPIRE_ENGAGEMENT',dedupe_key=f'payment:{engagement.pk}',resource_type='engagement',
            resource_id=engagement.pk,due_at=engagement.payment_due_at)
        record_business_event('ENGAGEMENT_ACCEPTED',actor=context.actor,resource_kind='engagement',resource_id=engagement.pk,
            metadata={'state':'ACCEPTED','revision':engagement.version})
        return CommandResult('engagement',engagement.pk)

    execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],
        operation='ACCEPT_REQUEST',request_key=request_key,payload={'engagement_id':str(engagement_id),'expected_revision':expected_revision},
        apply=apply,authorize_replay=authorize)
    return engagement_projection(own_engagement(user,engagement_id),user)


@sensitive_variables()
def close_by_party(*, user, session_id, request_key, engagement_id, expected_revision,
                   action, reason_code=None, reason_text=''):
    selected=own_engagement(user,engagement_id)
    rules={'reject':('COACH',('REQUESTED',),'REJECTED','COACH_REJECTION','REJECT_REQUEST'),
        'withdraw':('ATHLETE',('REQUESTED',),'CANCELLED','ATHLETE_WITHDRAWAL','WITHDRAW_REQUEST'),
        'cancel':(None,('ACCEPTED','ACTIVE'),'CANCELLED','PARTY_CANCELLATION','CANCEL_ENGAGEMENT')}
    role,source,state,reason,operation=rules[action]
    cipher=None
    if reason_text:
        from apps.assessments.encryption import configured_cipher, ContentEncryptionError
        try:cipher=configured_cipher()
        except ContentEncryptionError:pass

    def authorize(context,resource_type,resource_id):
        own_engagement(context.actor,resource_id)
        if role and context.actor.account_category!=role:raise CommandError('ROLE_FORBIDDEN',403)

    def apply(context):
        authorize(context,'engagement',engagement_id)
        CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
        engagement=Engagement.objects.select_for_update().get(pk=engagement_id)
        if engagement.state not in source:raise CommandError('INVALID_TRANSITION')
        if engagement.version!=expected_revision:raise CommandError('STALE_REVISION')
        if effective_lifecycle(engagement,database_now())[0]!=engagement.state:raise CommandError('ENGAGEMENT_EXPIRED')
        if action!='withdraw' and reason_code!='USER_REASON':raise CommandError('INVALID_REASON',400)
        if reason_text:
            from apps.assessments.encryption import ContentContext, ContentEncryptionError
            if cipher is None:raise ContentEncryptionError()
            engagement.private_reason=cipher.encrypt_json({'text':reason_text},
                schema={'type':'object','properties':{'text':{'type':'string','maxLength':2000}},
                    'required':['text'],'additionalProperties':False},
                context=ContentContext(engagement.pk,engagement.pk,'PRIVATE_REASON',engagement.version+1))
            engagement.save(update_fields=['private_reason','updated_at'])
        close_engagement(engagement,state=state,reason=reason,closed_at=database_now(),actor=context.actor)
        if action=='reject':
            record_business_event('ENGAGEMENT_REJECTED',actor=context.actor,resource_kind='engagement',
                resource_id=engagement.pk,metadata={'state':state,'reason_code':reason,'revision':engagement.version})
        return CommandResult('engagement',engagement.pk)

    execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,
        related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],
        operation=operation,request_key=request_key,payload={'engagement_id':str(engagement_id),
            'expected_revision':expected_revision,'reason_code':reason_code,'reason_text':reason_text},
        apply=apply,authorize_replay=authorize)
    return engagement_projection(own_engagement(user,engagement_id),user)


def execute_party_transition(*, selected, **command):
    """Commit effective expiry separately when a rejected command rolls back.

    This also handles a cutoff crossed at the SQL transition guard. Error
    receipts are unnecessary: expiry is idempotent durable domain state.
    """
    try:
        result=execute_command(**command)
    except (CommandError,IntegrityError) as error:
        if isinstance(error,CommandError) and error.code not in {'ENGAGEMENT_EXPIRED','INVALID_TRANSITION'}:
            raise
        if isinstance(error,IntegrityError) and getattr(error.__cause__,'sqlstate',None)!='23514':
            raise
        current=Engagement.objects.get(pk=selected.pk)
        if current.state in OPEN_STATES and effective_lifecycle(current,database_now())[0]!=current.state:
            materialize_expiration(current.pk)
            raise CommandError('ENGAGEMENT_EXPIRED') from None
        raise
    current=Engagement.objects.get(pk=selected.pk)
    if current.state in OPEN_STATES and effective_lifecycle(current,database_now())[0]!=current.state:
        materialize_expiration(current.pk)
    return result

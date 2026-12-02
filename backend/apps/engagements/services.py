"""Engagement ownership, immutable request submission and current projections."""
from datetime import timedelta
from uuid import uuid4

from django.db.models import Q
from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import AthleteProfile, User
from apps.accounts.services import public_account_eligible
from apps.assessments.encryption import configured_cipher, ContentContext, ContentEncryptionError
from apps.assessments.models import AssessmentSection, ConsentGrant
from apps.assessments.schemas import validate_initial, declared_age
from apps.coaching.models import CoachOffering, ServicePackage
from apps.coaching.services import public_offerings
from apps.security_audit.services import record_business_event
from .commands import CommandError, CommandResult, database_now, execute_command, domain_transaction
from .models import Engagement, EngagementState, OPEN_STATES, WorkItem
from .policy import RESPONSE_HOURS, RETENTION_DAYS


def require_athlete(user):
    if not public_account_eligible(user) or user.account_category != 'ATHLETE':
        raise CommandError('ROLE_FORBIDDEN',403)
    if not user.display_name:
        raise CommandError('PROFILE_INCOMPLETE',403)


def associated_engagements(user):
    if not public_account_eligible(user):
        raise CommandError('SESSION_INVALID',401)
    queryset = Engagement.objects.select_related('athlete_profile__user','offering__coach_profile__user')
    if user.account_category == 'ATHLETE':return queryset.filter(athlete_profile__user=user)
    if user.account_category == 'COACH':return queryset.filter(offering__coach_profile__user=user)
    raise CommandError('ROLE_FORBIDDEN',403)


def own_engagement(user, engagement_id):
    engagement = associated_engagements(user).filter(pk=engagement_id).first()
    if engagement is None:raise CommandError('NOT_FOUND',404)
    return engagement


def filter_effective_state(queryset,state):
    if state is None:return queryset
    if state not in EngagementState.values:raise CommandError('INVALID_STATE',400)
    now=database_now()
    deadlines={'REQUESTED':'response_due_at','ACCEPTED':'payment_due_at','ACTIVE':'ends_at'}
    if state in deadlines:return queryset.filter(state=state,**{deadlines[state]+'__gt':now})
    sources={'RESPONSE_EXPIRED':('REQUESTED','response_due_at'),'PAYMENT_EXPIRED':('ACCEPTED','payment_due_at'),
        'UNFULFILLED':('ACTIVE','ends_at')}
    condition=Q(state=state)
    if state in sources:
        source,cutoff=sources[state]
        condition|=Q(state=source,**{cutoff+'__lte':now})
    return queryset.filter(condition)


def effective_lifecycle(engagement, now):
    due = {'REQUESTED': ('RESPONSE_EXPIRED',engagement.response_due_at,'RESPONSE_DEADLINE'),
        'ACCEPTED': ('PAYMENT_EXPIRED',engagement.payment_due_at,'PAYMENT_DEADLINE'),
        'ACTIVE': ('UNFULFILLED',engagement.ends_at,'TERM_UNFULFILLED')}.get(engagement.state)
    if due and due[1] is not None and now >= due[1]:return due
    return engagement.state,engagement.closed_at,engagement.closure_reason


def engagement_projection(engagement, user, *, summary=False):
    now = database_now()
    state, closed_at, reason = effective_lifecycle(engagement,now)
    other = engagement.offering.coach_profile.user if user.account_category == 'ATHLETE' else engagement.athlete_profile.user
    result = {'id':str(engagement.pk),'other_party':{'id':str(other.pk),'display_name':other.display_name},
        'service_type':engagement.service_type,'package_title':engagement.commercial_snapshot['title'],
        'effective_state':state,'closure_reason':reason or None,'requested_at':engagement.requested_at,
        'response_due_at':engagement.response_due_at,'payment_due_at':engagement.payment_due_at,
        'ends_at':engagement.ends_at,'server_now':now}
    if not summary:
        from apps.finance.models import PaymentAttempt
        from apps.finance.services import financial_summary,payment_attempt_reference
        latest=PaymentAttempt.objects.filter(invoice__engagement=engagement).order_by('-created_at','-id').first() if user.account_category=='ATHLETE' else None
        actions=[]
        if state=='REQUESTED':
            actions=['withdraw'] if user.account_category=='ATHLETE' else ['accept','reject']
        elif state in ('ACCEPTED','ACTIVE'):actions=['cancel']
        result.update(revision=engagement.version, accepted_at=engagement.accepted_at, activated_at=engagement.activated_at,
            closed_at=closed_at,available_actions=actions,financial=financial_summary(engagement),
            payment_attempt=payment_attempt_reference(latest,engagement_state=state) if latest else None,
            commercial_terms={**engagement.commercial_snapshot,'package_id':str(engagement.package_id),
                'duration_days':engagement.duration_days,'price_irr':str(engagement.price_irr),
                'price_toman':str(engagement.price_irr//10),'currency':'IRR','revision_count':engagement.revision_count})
    return result


def activate_verified_engagement(engagement, now):
    """Lifecycle-owned activation inside the caller's verified hold transaction.

    Finance has already locked this aggregate and its assessment/Invoice/Attempt,
    checked current eligibility and posted its primary hold. No new transaction,
    provider IO or second capacity reservation is introduced here.
    """
    from .work import enqueue_work
    engagement.state='ACTIVE';engagement.activated_at=now
    engagement.ends_at=now+timedelta(days=engagement.duration_days);engagement.version+=1
    engagement.save(update_fields=['state','activated_at','ends_at','version','updated_at'])
    enqueue_work(kind='EXPIRE_ENGAGEMENT',dedupe_key='term:'+str(engagement.pk),
        resource_type='engagement',resource_id=engagement.pk,due_at=engagement.ends_at)
    record_business_event('ENGAGEMENT_ACTIVATED',resource_kind='engagement',resource_id=engagement.pk,
        metadata={'state':'ACTIVE','revision':engagement.version})


def close_engagement(engagement, *, state, reason, closed_at, actor=None):
    """Caller owns gate and ordered Offering/Engagement locks; provider IO is later."""
    if engagement.state not in OPEN_STATES:
        raise CommandError('TRANSITION_UNAVAILABLE',503)
    from apps.assessments.services import lock_assessment_rows
    lock_assessment_rows([engagement.pk])
    engagement.state, engagement.closure_reason, engagement.closed_at = state, reason, closed_at
    engagement.version += 1
    engagement.save(update_fields=['state','closure_reason','closed_at','version','updated_at'])
    from django.db import connection
    with connection.cursor() as cursor:
        cursor.execute('SELECT public.fcp_close_financial_obligations(%s)',[engagement.pk])
    ConsentGrant.objects.filter(section__engagement=engagement,revoked_at__isnull=True).update(revoked_at=closed_at, revocation_reason=reason)
    from django.db.models import F
    AssessmentSection.objects.filter(engagement=engagement).update(access_epoch=F('access_epoch')+1,
        purge_due_at=closed_at+timedelta(days=RETENTION_DAYS))
    WorkItem.objects.get_or_create(dedupe_key=f'retention:{engagement.pk}',defaults={'kind':'EXPIRE_RETENTION',
        'resource_type':'engagement','resource_id':engagement.pk,'due_at':closed_at+timedelta(days=RETENTION_DAYS)})
    record_business_event('ENGAGEMENT_CLOSED',actor=actor,resource_kind='engagement',resource_id=engagement.pk,
        metadata={'state':state,'reason_code':reason,'revision':engagement.version})


def expire_engagement_due(engagement, now):
    state, cutoff, reason = effective_lifecycle(engagement,now)
    if state in ('RESPONSE_EXPIRED','PAYMENT_EXPIRED','UNFULFILLED') and engagement.state in OPEN_STATES:
        close_engagement(engagement,state=state,reason=reason,closed_at=cutoff)


def expire_offering_due(offering):
    """Caller holds the domain gate and Offering lock before ordered row locks."""
    engagements=list(Engagement.objects.select_for_update().filter(offering=offering,
            state__in=OPEN_STATES).order_by('pk'))
    from apps.assessments.services import lock_assessment_rows
    lock_assessment_rows([engagement.pk for engagement in engagements])
    for engagement in engagements:
        expire_engagement_due(engagement,database_now())
    offering.refresh_from_db(fields=['occupied_count','capacity_limit'])


def materialize_expiration(engagement_id):
    """Idempotent system operation; an overdue permission never waits for this job."""
    selected=Engagement.objects.select_related('athlete_profile','offering__coach_profile').filter(pk=engagement_id).first()
    if selected is None:return True
    with domain_transaction(related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id]):
        CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
        engagement=Engagement.objects.select_for_update().get(pk=engagement_id)
        now=database_now()
        expire_engagement_due(engagement,now)
        return True


def record_underage(*, user, session_id, request_key, age):
    def apply(context):
        require_athlete(context.actor)
        profile = AthleteProfile.objects.get(user=context.actor)
        profile.participation_status='UNDERAGE_DECLARED'
        profile.participation_epoch += 1
        profile.participation_updated_at=context.now
        profile.save(update_fields=['participation_status','participation_epoch','participation_updated_at'])
        rows = Engagement.objects.filter(athlete_profile=profile,state__in=OPEN_STATES)
        list(CoachOffering.objects.select_for_update().filter(pk__in=rows.values('offering_id')).order_by('pk'))
        for engagement in rows.select_for_update().order_by('pk'):
            now=database_now()
            expire_engagement_due(engagement,now)
            if engagement.state in OPEN_STATES:
                close_engagement(engagement,state='CANCELLED',reason='UNDERAGE_DISCOVERED',closed_at=now,actor=context.actor)
        record_business_event('ELIGIBILITY_CHANGED',actor=context.actor,resource_kind='user',resource_id=context.actor.pk)
        return CommandResult('user',context.actor.pk)
    execute_command(actor_id=user.pk,session_id=session_id,operation='CHANGE_ELIGIBILITY',request_key=request_key,
        payload={'declared_age':age},apply=apply,authorize_replay=lambda context,*args:require_athlete(context.actor))


@sensitive_variables()
def submit_request(*, user, session_id, request_key, data):
    require_athlete(user)
    payload = data['initial_assessment']
    if not isinstance(payload,dict):raise CommandError('INVALID_ASSESSMENT',400)
    payload['age_years']=declared_age(payload.get('age_years'))
    if payload['age_years'] < 18:
        record_underage(user=user,session_id=session_id,request_key=request_key,age=payload['age_years'])
        raise CommandError('UNDERAGE_PARTICIPATION',403)
    consent=data['consent']
    selected=ServicePackage.objects.select_related('offering__coach_profile').filter(pk=data['package_id']).first()
    # Resolve any committed command receipt before new-request availability,
    # schema or key requirements. Local key IO still stays outside the gate.
    cipher=None
    try:cipher=configured_cipher()
    except ContentEncryptionError:pass
    engagement_id,section_id=uuid4(),uuid4()

    def authorize(context,resource_type,resource_id):
        require_athlete(context.actor)
        if not associated_engagements(context.actor).filter(pk=resource_id).exists():raise CommandError('NOT_FOUND',404)

    def apply(context):
        require_athlete(context.actor)
        if selected is None:raise CommandError('NOT_FOUND',404)
        offering=CoachOffering.objects.select_for_update().filter(pk=selected.offering_id).first()
        package=ServicePackage.objects.select_for_update().filter(pk=selected.pk).first()
        if (offering is None or package is None or not package.is_available or
                not public_offerings().filter(pk=offering.pk).exists()):raise CommandError('NOT_FOUND',404)
        if package.revision != data['package_revision'] or offering.revision != data['offering_revision']:
            raise CommandError('OFFER_CHANGED')
        if consent != {'confirmed':True,'notice_version':1,'scope':'INITIAL'} or type(consent['confirmed']) is not bool or type(consent['notice_version']) is not int:
            raise CommandError('CONSENT_REQUIRED',400)
        schema=validate_initial(payload,package.service_type)
        if cipher is None:raise ContentEncryptionError()
        encrypted=cipher.encrypt_json(payload,schema=schema,context=ContentContext(engagement_id,section_id,'INITIAL',1))
        expire_offering_due(offering)
        if offering.occupied_count >= offering.capacity_limit:raise CommandError('CAPACITY_EXHAUSTED')
        if Engagement.objects.filter(athlete_profile__user=context.actor,offering=offering,service_type=package.service_type,state__in=OPEN_STATES).exists():
            raise CommandError('OPEN_ENGAGEMENT_EXISTS')
        profile=AthleteProfile.objects.get(user=context.actor)
        if profile.participation_status != 'ADULT_DECLARED':
            profile.participation_status='ADULT_DECLARED';profile.participation_epoch+=1;profile.participation_updated_at=context.now
            profile.save(update_fields=['participation_status','participation_epoch','participation_updated_at'])
        now=database_now()
        engagement=Engagement.objects.create(id=engagement_id,athlete_profile=profile,offering=offering,package=package,
            service_type=package.service_type,commercial_snapshot={'title':package.title,'description':package.description,
                'collaboration_conditions':offering.collaboration_conditions,'package_revision':package.revision},
            price_irr=package.price_irr,duration_days=package.duration_days,revision_count=package.revision_count,
            requested_at=now,response_due_at=now+timedelta(hours=RESPONSE_HOURS))
        section=AssessmentSection.objects.create(id=section_id,engagement=engagement,kind='INITIAL',shared_payload=encrypted,shared_revision=1)
        AssessmentSection.objects.create(engagement=engagement,kind='SENSITIVE')
        ConsentGrant.objects.create(section=section,shared_revision=1,recipient_offering=offering,
            purpose='INITIAL_REVIEW_THROUGH_ACTIVE',granted_at=now)
        WorkItem.objects.create(kind='EXPIRE_ENGAGEMENT',dedupe_key=f'response:{engagement.pk}',
            resource_type='engagement',resource_id=engagement.pk,due_at=engagement.response_due_at)
        record_business_event('ENGAGEMENT_REQUESTED',actor=context.actor,resource_kind='engagement',resource_id=engagement.pk,
            metadata={'state':'REQUESTED','revision':0})
        record_business_event('ASSESSMENT_SHARED',actor=context.actor,resource_kind='assessment_section',resource_id=section.pk,
            metadata={'revision':1})
        return CommandResult('engagement',engagement.pk,201)

    result=execute_command(actor_id=user.pk,session_id=session_id,related_user_ids=[selected.offering.coach_profile.user_id] if selected else [],
        operation='SUBMIT_REQUEST',request_key=request_key,payload=data,apply=apply,authorize_replay=authorize)
    return engagement_projection(own_engagement(user,result.resource_id),user)

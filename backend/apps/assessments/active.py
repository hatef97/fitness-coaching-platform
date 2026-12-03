"""Owner-controlled active drafts; content never enters immutable receipts/audit."""
from django.views.decorators.debug import sensitive_variables

from apps.engagements.commands import CommandError,CommandResult,database_now
from apps.engagements.services import own_engagement,require_athlete,effective_lifecycle,record_underage
from apps.engagements.transitions import execute_party_transition
from apps.coaching.models import CoachOffering
from apps.coaching.services import public_offerings
from apps.engagements.models import Engagement
from apps.security_audit.services import record_business_event
from .encryption import configured_cipher,ContentContext
from .services import lock_assessment_rows,read_assessment
from .schemas import declared_age,validate_section,assessment_schema
from .models import ConsentGrant


class UnderageDraft(CommandError):
    def __init__(self,age):
        super().__init__('UNDERAGE_PARTICIPATION',403)
        self.age=age


def owned_section(user,engagement_id,kind):
    require_athlete(user)
    selected=own_engagement(user,engagement_id)
    if kind not in {'INITIAL','SENSITIVE'}:raise CommandError('NOT_FOUND',404)
    return selected


def lock_active_section(selected,kind):
    CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
    engagement=Engagement.objects.select_for_update().select_related('athlete_profile').get(pk=selected.pk)
    sections=lock_assessment_rows([engagement.pk])
    if effective_lifecycle(engagement,database_now())[0]!='ACTIVE':raise CommandError('INVALID_TRANSITION')
    if (engagement.athlete_profile.participation_status!='ADULT_DECLARED' or
            not public_offerings().filter(pk=engagement.offering_id).exists()):
        raise CommandError('PARTICIPATION_INELIGIBLE',403)
    section=next((s for s in sections if s.kind==kind and s.deletion_effective_at is None),None)
    if section is None:raise CommandError('NOT_FOUND',404)
    return engagement,section


def section_projection(user,session_id,engagement_id,kind):
    result=read_assessment(user=user,session_id=session_id,engagement_id=engagement_id)
    section=next((s for s in result['sections'] if s['kind']==kind),None)
    if section is None:raise CommandError('NOT_FOUND',404)
    return section


@sensitive_variables()
def save_draft(*,user,session_id,request_key,engagement_id,kind,expected_revision,schema_version,payload):
    selected=owned_section(user,engagement_id,kind)
    if kind=='INITIAL' and isinstance(payload,dict) and 'age_years' in payload and declared_age(payload['age_years'])<18:
        record_underage(user=user,session_id=session_id,request_key=request_key,age=declared_age(payload['age_years']))
        raise CommandError('UNDERAGE_PARTICIPATION',403)
    cipher=configured_cipher()

    def authorize(context,resource_type,resource_id):owned_section(context.actor,resource_id,kind)

    def apply(context):
        authorize(context,'engagement',engagement_id)
        engagement,section=lock_active_section(selected,kind)
        if section.draft_revision!=expected_revision:raise CommandError('STALE_REVISION')
        if schema_version!=1:raise CommandError('INVALID_ASSESSMENT',400)
        schema=validate_section(payload,kind,engagement.service_type,partial=True)
        section.draft_revision+=1
        section.draft_payload=cipher.encrypt_json(payload,schema=schema,
            context=ContentContext(engagement.pk,section.pk,kind,section.draft_revision))
        section.updated_at=database_now();section.save(update_fields=['draft_payload','draft_revision','updated_at'])
        record_business_event('ASSESSMENT_DRAFT_SAVED',actor=context.actor,resource_kind='assessment_section',
            resource_id=section.pk,metadata={'revision':section.draft_revision})
        return CommandResult('engagement',engagement.pk)

    execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,request_key=request_key,
        related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],
        operation='UPDATE_ASSESSMENT',payload={'engagement_id':str(engagement_id),'kind':kind,
            'expected_revision':expected_revision,'schema_version':schema_version,'payload':payload},
        apply=apply,authorize_replay=authorize)
    return section_projection(user,session_id,engagement_id,kind)


@sensitive_variables()
def share_draft(*,user,session_id,request_key,engagement_id,kind,draft_revision,expected_revision,attachment_ids,consent):
    selected=owned_section(user,engagement_id,kind)
    cipher=configured_cipher()

    def authorize(context,resource_type,resource_id):owned_section(context.actor,resource_id,kind)

    def apply(context):
        authorize(context,'engagement',engagement_id)
        engagement,section=lock_active_section(selected,kind)
        if section.draft_revision!=draft_revision or section.shared_revision!=expected_revision:raise CommandError('STALE_REVISION')
        if section.draft_payload is None:raise CommandError('DRAFT_REQUIRED')
        from .models import Attachment
        files=list(Attachment.objects.select_for_update().filter(section=section).exclude(state='DELETED').order_by('pk'))
        selected_ids={str(id) for id in attachment_ids}
        candidates={str(file.pk):file for file in files if file.state in ('READY','SHARED') and
            file.io_state=='SETTLED' and file.deleted_at is None and file.content_revision<=draft_revision}
        if len(selected_ids)!=len(attachment_ids) or selected_ids-set(candidates) or (kind!='SENSITIVE' and selected_ids):
            raise CommandError('INVALID_ATTACHMENT',400)
        if consent!={'confirmed':True,'notice_version':1,'scope':kind}:raise CommandError('CONSENT_REQUIRED',400)
        payload=cipher.decrypt_json(section.draft_payload,schema=assessment_schema(kind,engagement.service_type,partial=True),
            context=ContentContext(engagement.pk,section.pk,kind,section.draft_revision))
        if kind=='INITIAL' and 'age_years' in payload and declared_age(payload['age_years'])<18:
            raise UnderageDraft(declared_age(payload['age_years']))
        schema=validate_section(payload,kind,engagement.service_type)
        now=database_now()
        ConsentGrant.objects.filter(section=section,revoked_at__isnull=True).update(revoked_at=now,revocation_reason='SUPERSEDED')
        section.shared_revision+=1;section.access_epoch+=1;section.updated_at=now
        section.shared_payload=cipher.encrypt_json(payload,schema=schema,
            context=ContentContext(engagement.pk,section.pk,kind,section.shared_revision))
        section.draft_payload=None
        section.save(update_fields=['shared_payload','shared_revision','draft_payload','access_epoch','updated_at'])
        from apps.engagements.work import enqueue_work
        for file in files:
            if str(file.pk) in selected_ids:
                file.state='SHARED';file.shared_revision=section.shared_revision;file.access_epoch+=1;file.updated_at=now
                file.save(update_fields=['state','shared_revision','access_epoch','updated_at'])
            elif file.state=='SHARED':
                file.state='SUPERSEDED';file.access_epoch+=1;file.deleted_at=file.deleted_at or now;file.updated_at=now
                file.save(update_fields=['state','access_epoch','deleted_at','updated_at'])
                enqueue_work(kind='DELETE_SCOPE',dedupe_key='file:'+str(file.pk),resource_type='attachment',resource_id=file.pk,
                    scope={'section_id':str(section.pk),'file_id':str(file.pk),
                        'effective_deletion_at':file.deleted_at.isoformat(),'time_basis':'EXACT'},due_at=now)
        ConsentGrant.objects.create(section=section,shared_revision=section.shared_revision,recipient_offering_id=engagement.offering_id,
            purpose='INITIAL_REVIEW_THROUGH_ACTIVE' if kind=='INITIAL' else 'ACTIVE_COACHING',granted_at=now)
        record_business_event('ASSESSMENT_SHARED',actor=context.actor,resource_kind='assessment_section',resource_id=section.pk,
            metadata={'revision':section.shared_revision})
        return CommandResult('engagement',engagement.pk)

    try:
        execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,request_key=request_key,
            related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],
            operation='SHARE_ASSESSMENT',payload={'engagement_id':str(engagement_id),'kind':kind,'draft_revision':draft_revision,
                'expected_revision':expected_revision,'attachment_ids':attachment_ids,'consent':consent},apply=apply,authorize_replay=authorize)
    except UnderageDraft as error:
        # Commit eligibility loss after the rejected sharing transaction rolled
        # back; never publish the body or roll the closure back with the error.
        record_underage(user=user,session_id=session_id,request_key=request_key,age=error.age)
        raise CommandError('UNDERAGE_PARTICIPATION',403) from None
    return section_projection(user,session_id,engagement_id,kind)


def withdraw_sensitive_consent(*,user,session_id,request_key,engagement_id,consent_id,expected_revision):
    from .services import lock_assessment_rows
    from apps.engagements.services import engagement_projection
    selected=owned_section(user,engagement_id,'SENSITIVE')

    def authorize(context,resource_type,resource_id):owned_section(context.actor,resource_id,'SENSITIVE')

    def apply(context):
        authorize(context,'engagement',engagement_id)
        CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
        engagement=Engagement.objects.select_for_update().get(pk=engagement_id)
        section=next((s for s in lock_assessment_rows([engagement.pk]) if s.kind=='SENSITIVE' and s.deletion_effective_at is None),None)
        if section is None:raise CommandError('NOT_FOUND',404)
        if section.shared_revision!=expected_revision:raise CommandError('STALE_REVISION')
        grant=ConsentGrant.objects.filter(pk=consent_id,section=section,shared_revision=expected_revision,
            recipient_offering_id=engagement.offering_id).first()
        if grant is None:raise CommandError('NOT_FOUND',404)
        if grant.revoked_at is None:
            now=database_now();grant.revoked_at=now;grant.revocation_reason='SENSITIVE_CONSENT_WITHDRAWN'
            grant.save(update_fields=['revoked_at','revocation_reason'])
            section.access_epoch+=1;section.updated_at=now;section.save(update_fields=['access_epoch','updated_at'])
            record_business_event('CONSENT_WITHDRAWN',actor=context.actor,resource_kind='assessment_section',resource_id=section.pk,
                metadata={'revision':section.shared_revision})
        return CommandResult('engagement',engagement.pk)

    execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,request_key=request_key,
        related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],operation='WITHDRAW_CONSENT',
        payload={'engagement_id':str(engagement_id),'kind':'SENSITIVE','consent_id':str(consent_id),'expected_revision':expected_revision},
        apply=apply,authorize_replay=authorize)
    return {'engagement':engagement_projection(own_engagement(user,engagement_id),user),'consent_id':str(consent_id),'revoked':True}

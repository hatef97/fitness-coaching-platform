from datetime import timedelta
from contextlib import contextmanager

from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import User
from apps.accounts.services import public_account_eligible
from apps.public_auth.models import PublicSession
from apps.coaching.services import public_offerings
from apps.engagements.commands import CommandError, CommandContext, database_now, domain_transaction
from apps.engagements.policy import RETENTION_DAYS
from apps.engagements.services import own_engagement, effective_lifecycle
from apps.security_audit.services import record_business_event
from .encryption import configured_cipher, ContentContext
from .models import AssessmentSection,ConsentGrant
from .schemas import assessment_schema


def lock_assessment_rows(engagement_ids):
    """Caller owns gate/ordered Engagement locks; lock sections before finance."""
    sections=list(AssessmentSection.objects.select_for_update().filter(engagement_id__in=engagement_ids).order_by('pk'))
    list(ConsentGrant.objects.select_for_update(of=('self',)).filter(
        section_id__in=[section.pk for section in sections],revoked_at__isnull=True).order_by('pk'))
    return sections


def section_revision(section):
    """Opaque CAS of all current draft/shared/access changes, not clinical data."""
    return f'{section.draft_revision}:{section.shared_revision}:{section.access_epoch}'


@contextmanager
def assessment_reader(*,user_id,session_id,related_user_ids):
    """Current read authority under the gate, without taking a session lock.

    Reuses the existing assessment-read ordering. Mutation commands still own
    their session-first transaction; storage/response IO stays outside both.
    """
    with domain_transaction(related_user_ids=[user_id,*related_user_ids]):
        actor=User.objects.get(pk=user_id);now=database_now()
        if not public_account_eligible(actor) or not PublicSession.objects.filter(pk=session_id,user=actor,
                revoked_at__isnull=True,expires_at__gt=now).exists():
            raise CommandError('SESSION_INVALID',401)
        yield CommandContext(actor,now)


def withdraw_initial_consent(*,user,session_id,request_key,engagement_id,consent_id,
                             expected_revision,acknowledge_closure):
    """Withdraw the named shared INITIAL grant; retain the owner's content."""
    from apps.coaching.models import CoachOffering
    from apps.engagements.commands import CommandResult
    from apps.engagements.models import Engagement,OPEN_STATES
    from apps.engagements.services import close_engagement,engagement_projection,expire_engagement_due
    from apps.engagements.transitions import execute_party_transition
    selected=own_engagement(user,engagement_id)
    if user.account_category!='ATHLETE':raise CommandError('ROLE_FORBIDDEN',403)
    if acknowledge_closure is not True:raise CommandError('CLOSURE_ACKNOWLEDGEMENT_REQUIRED',400)

    def authorize(context,resource_type,resource_id):
        own_engagement(context.actor,resource_id)
        if context.actor.account_category!='ATHLETE':raise CommandError('ROLE_FORBIDDEN',403)

    def apply(context):
        authorize(context,'engagement',engagement_id)
        CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
        engagement=Engagement.objects.select_for_update().get(pk=engagement_id)
        sections=lock_assessment_rows([engagement.pk])
        expire_engagement_due(engagement,database_now())
        section=next((section for section in sections if section.kind=='INITIAL' and section.deletion_effective_at is None),None)
        if section is None:raise CommandError('NOT_FOUND',404)
        if section.shared_revision!=expected_revision:raise CommandError('STALE_REVISION')
        grant=ConsentGrant.objects.select_for_update().filter(pk=consent_id,section=section,
            shared_revision=section.shared_revision,recipient_offering_id=engagement.offering_id).first()
        if grant is None:raise CommandError('NOT_FOUND',404)
        if grant.revoked_at is None:
            now=database_now()
            if engagement.state in OPEN_STATES:
                close_engagement(engagement,state='CANCELLED',reason='ESSENTIAL_CONSENT_WITHDRAWN',closed_at=now,actor=context.actor)
            else:
                grant.revoked_at=now;grant.revocation_reason='ESSENTIAL_CONSENT_WITHDRAWN'
                grant.save(update_fields=['revoked_at','revocation_reason'])
                section.access_epoch+=1;section.save(update_fields=['access_epoch'])
            record_business_event('CONSENT_WITHDRAWN',actor=context.actor,resource_kind='assessment_section',resource_id=section.pk,
                metadata={'revision':section.shared_revision})
        return CommandResult('engagement',engagement.pk)

    execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,
        related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id],
        operation='WITHDRAW_CONSENT',request_key=request_key,payload={'engagement_id':str(engagement_id),'kind':'INITIAL',
            'consent_id':str(consent_id),'expected_revision':expected_revision,'acknowledge_closure':acknowledge_closure},
        apply=apply,authorize_replay=authorize)
    return {'engagement':engagement_projection(own_engagement(user,engagement_id),user),
        'consent_id':str(consent_id),'revoked':True}


@sensitive_variables()
def read_assessment(*, user, session_id, engagement_id):
    selected=own_engagement(user,engagement_id)
    cipher=configured_cipher()  # Local file IO stays outside the short domain gate.
    with assessment_reader(user_id=user.pk,session_id=session_id,
            related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id]) as context:
        actor=context.actor;now=context.now
        engagement=own_engagement(actor,engagement_id)
        state,closed_at,_=effective_lifecycle(engagement,now)
        owner=actor.account_category=='ATHLETE'
        retention_due=closed_at+timedelta(days=RETENTION_DAYS) if closed_at else None
        if owner and retention_due and now>=retention_due:raise CommandError('RETENTION_EXPIRED',410)
        if not owner and (state not in ('REQUESTED','ACCEPTED','ACTIVE') or
                not public_offerings().filter(pk=engagement.offering_id).exists() or
                not public_account_eligible(engagement.athlete_profile.user) or
                engagement.athlete_profile.participation_status!='ADULT_DECLARED'):
            raise CommandError('ASSESSMENT_ACCESS_ENDED',403)
        values=[]
        for section in engagement.assessment_sections.filter(deletion_effective_at__isnull=True).order_by('kind'):
            if not section.shared_payload and not (owner and (state=='ACTIVE' or section.draft_payload)):continue
            if not owner and (section.kind=='SENSITIVE' and state!='ACTIVE'):continue
            consent=ConsentGrant.objects.filter(section=section,shared_revision=section.shared_revision,
                recipient_offering=engagement.offering).order_by('-granted_at').first()
            if not owner and (not section.shared_payload or consent is None or consent.revoked_at is not None):continue
            from .files import file_projection
            attachments=[file_projection(file) for file in section.attachments.filter(state='SHARED',io_state='SETTLED',
                shared_revision=section.shared_revision,deleted_at__isnull=True).order_by('created_at','id')]
            if consent is None or consent.revoked_at is not None:attachments=[]
            values.append((section,section.shared_payload,consent,attachments))
            record_business_event('ASSESSMENT_ACCESS_AUTHORIZED',actor=actor,resource_kind='assessment_section',resource_id=section.pk,
                metadata={'revision':section.shared_revision})
    # The request was authorized under the gate; no streaming or file IO under it.
    sections=[]
    for section,envelope,consent,attachments in values:
        payload=cipher.decrypt_json(envelope,schema=assessment_schema(section.kind,engagement.service_type),
            context=ContentContext(engagement.pk,section.pk,section.kind,section.shared_revision)) if envelope else {}
        value={'id':str(section.pk),'kind':section.kind,'schema_version':section.schema_version,
            'shared_revision':section.shared_revision,'payload':payload,'attachments':attachments,
            'consent':{'id':str(consent.pk),'purpose':consent.purpose,
                'recipient_display_name':engagement.offering.coach_profile.user.display_name,
                'notice_version':consent.notice_version,'granted_at':consent.granted_at,
                'access_until':engagement.ends_at or engagement.payment_due_at or engagement.response_due_at,
                'revoked_at':consent.revoked_at} if consent else None}
        if owner:
            draft=cipher.decrypt_json(section.draft_payload,schema=assessment_schema(section.kind,engagement.service_type,partial=True),
                context=ContentContext(engagement.pk,section.pk,section.kind,section.draft_revision)) if section.draft_payload else None
            value.update(draft_payload=draft,draft_revision=section.draft_revision,current_revision=section_revision(section))
        sections.append(value)
    return {'sections':sections,'retention_due_at':retention_due,'server_now':now}

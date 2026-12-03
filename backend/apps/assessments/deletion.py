"""Logical assessment deletion precedes simple durable, verifiable cleanup."""
from datetime import timedelta
from django.views.decorators.debug import sensitive_variables

from apps.engagements.commands import CommandError,CommandResult,database_now,domain_transaction
from apps.engagements.transitions import execute_party_transition
from apps.engagements.services import own_engagement,close_engagement,expire_engagement_due,engagement_projection,effective_lifecycle
from apps.engagements.models import Engagement,OPEN_STATES,WorkItem,CommandReceipt
from apps.engagements.work import enqueue_work
from apps.engagements.policy import RETENTION_DAYS
from apps.coaching.models import CoachOffering
from apps.security_audit.services import record_business_event
from .active import owned_section
from .services import lock_assessment_rows,assessment_reader,section_revision,read_assessment
from .files import party_ids,retained_owner_guard,purge_attachment,lock_file_parent
from .models import AssessmentSection,Attachment,ConsentGrant
from .schemas import assessment_schema
from .encryption import configured_cipher,ContentContext


def mark_deleted(section,*,effective_at,actor=None):
    """Caller owns gate/ordered parent+section/grant locks, before file locks."""
    if section.deletion_effective_at is None:
        section.deletion_effective_at=effective_at;section.draft_payload=None;section.shared_payload=None
        section.access_epoch+=1;section.updated_at=database_now()
        section.save(update_fields=['deletion_effective_at','draft_payload','shared_payload','access_epoch','updated_at'])
        ConsentGrant.objects.filter(section=section,revoked_at__isnull=True).update(
            revoked_at=effective_at,revocation_reason='ASSESSMENT_DELETED')
        for file in Attachment.objects.select_for_update().filter(section=section).exclude(state='DELETED').order_by('pk'):
            # Existing file deletion time is immutable. The section retains its
            # own earlier cutoff for C07; never rewrite an established marker.
            file.state='DELETE_PENDING';file.deleted_at=file.deleted_at or effective_at
            file.access_epoch+=1;file.updated_at=database_now()
            file.save(update_fields=['state','deleted_at','access_epoch','updated_at'])
        # Retire medical-body fingerprints, not commercial/payment evidence or
        # the non-medical deletion command needed for idempotent recovery.
        retire_assessment_receipts(section)
        record_business_event('ASSESSMENT_DELETED',actor=actor,resource_kind='assessment_section',resource_id=section.pk,
            metadata={'revision':section.access_epoch})
    dedupe='section:'+str(section.pk)
    existing=WorkItem.objects.filter(dedupe_key=dedupe).first()
    if existing is not None:
        if existing.kind!='DELETE_SCOPE' or existing.resource_type!='assessment_section' or existing.resource_id!=section.pk:
            raise ValueError('Deletion work identity mismatch')
        return existing
    return enqueue_work(kind='DELETE_SCOPE',dedupe_key=dedupe,resource_type='assessment_section',
        resource_id=section.pk,scope={'section_id':str(section.pk),'access_epoch':section.access_epoch,
            'effective_deletion_at':section.deletion_effective_at.isoformat(),'time_basis':'EXACT'},due_at=database_now())


@sensitive_variables()
def delete_section(*,user,session_id,request_key,engagement_id,kind,current_revision,acknowledge_closure=False):
    selected=owned_section(user,engagement_id,kind)
    def authorize(context,resource_type,resource_id):
        owned_section(context.actor,engagement_id,kind)
        if not WorkItem.objects.filter(pk=resource_id,resource_type='assessment_section',
                resource_id__in=AssessmentSection.objects.filter(engagement_id=engagement_id,kind=kind).values('pk')).exists():
            raise CommandError('NOT_FOUND',404)
    def apply(context):
        owned_section(context.actor,engagement_id,kind);retained_owner_guard(selected)
        CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
        engagement=Engagement.objects.select_for_update().get(pk=engagement_id)
        sections=lock_assessment_rows([engagement.pk])
        section=next((s for s in sections if s.kind==kind),None)
        if section is None:raise CommandError('NOT_FOUND',404)
        # Validate the reviewed content before our own expiry transition changes
        # access counters. A late worker must not cause an endless stale retry.
        if section.deletion_effective_at is None and section_revision(section)!=current_revision:
            raise CommandError('STALE_REVISION')
        expire_engagement_due(engagement,database_now());section.refresh_from_db()
        if section.deletion_effective_at is None:
            if kind=='INITIAL' and engagement.state in OPEN_STATES:
                if acknowledge_closure is not True:raise CommandError('CLOSURE_ACKNOWLEDGEMENT_REQUIRED',400)
                close_engagement(engagement,state='CANCELLED',reason='ESSENTIAL_CONSENT_WITHDRAWN',closed_at=database_now(),actor=context.actor)
                section.refresh_from_db()
        work=mark_deleted(section,effective_at=section.deletion_effective_at or database_now(),actor=context.actor)
        return CommandResult('deletion_scope',work.pk,202)
    result=execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,request_key=request_key,
        related_user_ids=party_ids(selected),operation='DELETE_ASSESSMENT',
        payload={'engagement_id':str(engagement_id),'kind':kind,'current_revision':current_revision,'acknowledge_closure':acknowledge_closure},
        apply=apply,authorize_replay=authorize)
    work=WorkItem.objects.get(pk=result.resource_id)
    return {'deletion_status':'VERIFIED' if work.state=='DONE' else 'PENDING','scope':str(work.pk),
        'status_url':f'/api/v1/engagements/{engagement_id}/deletion-status/',
        'engagement':engagement_projection(own_engagement(user,engagement_id),user)},200 if work.state=='DONE' else 202


def deletion_status(*,user,session_id,engagement_id):
    selected=owned_section(user,engagement_id,'INITIAL')
    with assessment_reader(user_id=user.pk,session_id=session_id,related_user_ids=party_ids(selected)) as context:
        owned_section(context.actor,engagement_id,'INITIAL')
        sections={s.pk:s for s in AssessmentSection.objects.filter(engagement_id=engagement_id)}
        scopes=[]
        for work in WorkItem.objects.filter(kind='DELETE_SCOPE',resource_type='assessment_section',resource_id__in=sections).order_by('created_at','pk'):
            section=sections[work.resource_id]
            scopes.append({'id':str(work.pk),'kind':section.kind,'status':'VERIFIED' if work.state=='DONE' else 'PENDING',
                'field_code':work.scope.get('field_code'),
                'cleanup_state':work.state,
                'requested_at':work.created_at,
                'effective_deletion_at':work.scope.get('effective_deletion_at') or section.deletion_effective_at,
                'time_basis':work.scope.get('time_basis','UNKNOWN'),
                'physical_verified_at':work.completed_at if work.state=='DONE' else None})
        engagement=own_engagement(context.actor,engagement_id)
        return {'scopes':scopes,'retention_due_at':engagement.closed_at+timedelta(days=RETENTION_DAYS) if engagement.closed_at else None,
            'server_now':database_now()}


def purge_section(section_id):
    section=AssessmentSection.objects.select_related('engagement__athlete_profile','engagement__offering__coach_profile').get(pk=section_id)
    engagement=section.engagement
    with domain_transaction(related_user_ids=party_ids(engagement)):
        lock_file_parent(engagement);section.refresh_from_db()
        if section.deletion_effective_at is None or section.draft_payload is not None or section.shared_payload is not None:return False
        files=list(Attachment.objects.filter(section=section).exclude(state='DELETED').values_list('pk',flat=True))
    for file_id in files:
        if not purge_attachment(file_id):return False
    with domain_transaction(related_user_ids=party_ids(engagement)):
        lock_file_parent(engagement);section.refresh_from_db()
        return (section.deletion_effective_at is not None and section.draft_payload is None and section.shared_payload is None and
            not Attachment.objects.filter(section=section).exclude(state='DELETED').exists())


def process_deletion(item):
    if item.resource_type=='attachment':return purge_attachment(item.resource_id)
    if item.resource_type=='assessment_section':return purge_section(item.resource_id)
    if item.resource_type=='engagement':
        from .recovery import recover_orphan_scope
        return recover_orphan_scope(item)
    return False


def expire_retention(item):
    selected=Engagement.objects.select_related('athlete_profile','offering__coach_profile').get(pk=item.resource_id)
    with domain_transaction(related_user_ids=party_ids(selected)):
        CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
        engagement=Engagement.objects.select_for_update().get(pk=selected.pk)
        sections=lock_assessment_rows([engagement.pk])
        expire_engagement_due(engagement,database_now())
        if engagement.closed_at is None:return False
        cutoff=engagement.closed_at+timedelta(days=RETENTION_DAYS)
        if database_now()<cutoff:return False
        ids=[]
        for section in sections:
            section.refresh_from_db()
            mark_deleted(section,effective_at=section.deletion_effective_at or cutoff)
            ids.append(section.pk)
    # Delayed processing never postpones the effective privacy/backup deadline.
    # Actual object IO is outside the domain transaction; incomplete writers or
    # failed cleanup keep durable work pending rather than claiming success.
    complete=True
    for section_id in ids:
        if not purge_section(section_id):complete=False
    return complete


def retire_assessment_receipts(section):
    operations=['UPDATE_ASSESSMENT','SHARE_ASSESSMENT']
    if section.kind=='INITIAL':operations.append('SUBMIT_REQUEST')
    CommandReceipt.objects.filter(resource_type='engagement',resource_id=section.engagement_id,
        operation__in=operations).update(request_hmac=None)


@sensitive_variables()
def delete_optional_field(*,user,session_id,request_key,engagement_id,kind,field,expected_revision):
    selected=owned_section(user,engagement_id,kind)
    schema=assessment_schema(kind,selected.service_type)
    optional=set(schema['properties'])-set(schema.get('required',[]))
    if field not in optional:raise CommandError('OPTIONAL_FIELD_REQUIRED',400)
    projection=read_assessment(user=user,session_id=session_id,engagement_id=engagement_id)
    snapshot=next((s for s in projection['sections'] if s['kind']==kind),None)
    if snapshot is None:raise CommandError('NOT_FOUND',404)
    source=snapshot['draft_payload'] if snapshot.get('draft_payload') is not None else snapshot['payload']
    cleaned={key:value for key,value in source.items() if key!=field}
    cipher=configured_cipher()

    def authorize(context,resource_type,resource_id):
        owned_section(context.actor,engagement_id,kind)
        if not WorkItem.objects.filter(pk=resource_id,resource_type='assessment_section',
                resource_id=snapshot['id'],scope__field_code=field).exists():raise CommandError('NOT_FOUND',404)

    def apply(context):
        owned_section(context.actor,engagement_id,kind);retained_owner_guard(selected)
        CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
        engagement=Engagement.objects.select_for_update().get(pk=engagement_id)
        sections=lock_assessment_rows([engagement.pk])
        section=next((s for s in sections if s.kind==kind and s.deletion_effective_at is None),None)
        if section is None:raise CommandError('NOT_FOUND',404)
        current=section_revision(section)
        if current!=expected_revision or current!=snapshot['current_revision']:raise CommandError('STALE_REVISION')
        if kind=='INITIAL' and effective_lifecycle(engagement,database_now())[0] in ('REQUESTED','ACCEPTED'):
            # Owner-approved D24: fixed submitted review before activation;
            # whole deletion with closure acknowledgment remains available.
            raise CommandError('INITIAL_ASSESSMENT_FIXED',409)
        now=database_now();section.draft_revision+=1;section.access_epoch+=1
        section.draft_payload=cipher.encrypt_json(cleaned,schema=assessment_schema(kind,engagement.service_type,partial=True),
            context=ContentContext(engagement.pk,section.pk,kind,section.draft_revision))
        section.shared_payload=None;section.updated_at=now
        section.save(update_fields=['draft_payload','shared_payload','draft_revision','access_epoch','updated_at'])
        ConsentGrant.objects.filter(section=section,revoked_at__isnull=True).update(revoked_at=now,revocation_reason='OPTIONAL_FIELD_DELETED')
        # Other attachments were not deleted. They return to owner-private
        # status and require explicit selection with new consent to be shared.
        for file in Attachment.objects.select_for_update().filter(section=section,state='SHARED').order_by('pk'):
            file.state='READY';file.shared_revision=None;file.access_epoch+=1;file.updated_at=now
            file.save(update_fields=['state','shared_revision','access_epoch','updated_at'])
        retire_assessment_receipts(section)
        work=enqueue_work(kind='DELETE_SCOPE',dedupe_key=f'field:{section.pk}:{field}:{section.access_epoch}',
            resource_type='assessment_section',resource_id=section.pk,
            scope={'section_id':str(section.pk),'field_code':field,'revision':section.draft_revision,'access_epoch':section.access_epoch,
                'effective_deletion_at':now.isoformat(),'time_basis':'EXACT'})
        # Both application-controlled body slots have been rewritten/cleared in
        # this transaction. Unrelated file contents remain private, not erased.
        work.state='DONE';work.completed_at=database_now();work.updated_at=work.completed_at
        work.save(update_fields=['state','completed_at','updated_at'])
        record_business_event('ASSESSMENT_DELETED',actor=context.actor,resource_kind='assessment_section',resource_id=section.pk,
            metadata={'revision':section.access_epoch})
        return CommandResult('deletion_scope',work.pk)

    result=execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,request_key=request_key,
        related_user_ids=party_ids(selected),operation='DELETE_ASSESSMENT',payload={'engagement_id':str(engagement_id),
            'kind':kind,'field':field,'expected_revision':expected_revision},apply=apply,authorize_replay=authorize)
    return {'deletion_status':'VERIFIED','scope':str(result.resource_id),'status_url':f'/api/v1/engagements/{engagement_id}/deletion-status/',
        'engagement':engagement_projection(own_engagement(user,engagement_id),user)}

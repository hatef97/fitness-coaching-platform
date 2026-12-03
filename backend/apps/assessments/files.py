"""Owner file operations: short DB guards surround bounded private storage IO."""
from datetime import timedelta
import hashlib
import json
from uuid import uuid4

from django.db.models import Sum
from django.utils.crypto import salted_hmac
from django.views.decorators.debug import sensitive_variables

from apps.engagements.commands import CommandError,CommandResult,database_now,domain_transaction
from apps.engagements.transitions import execute_party_transition
from apps.engagements.work import enqueue_work
from apps.engagements.models import Engagement,WorkItem,CommandReceipt
from apps.engagements.policy import RETENTION_DAYS
from apps.engagements.services import effective_lifecycle,require_athlete
from apps.coaching.models import CoachOffering
from apps.security_audit.services import record_business_event
from .active import owned_section,lock_active_section
from .services import lock_assessment_rows,assessment_reader
from .models import Attachment
from .media import validate_file_bytes
from .encryption import configured_cipher,ContentContext
from .object_store import configured_object_store,PrivateStorageUnavailable


def file_projection(file):
    return {'id':str(file.pk),'media_type':file.media_type,'size_bytes':file.plaintext_bytes,
        'section_revision':file.shared_revision if file.state=='SHARED' else file.content_revision,
        'state':file.state,'revision':file.access_epoch,'created_at':file.created_at}


def engagement_quota(engagement_id):
    files=Attachment.objects.filter(section__engagement_id=engagement_id).exclude(state='DELETED')
    total=files.aggregate(value=Sum('reserved_bytes'))['value'] or 0
    pending=files.exclude(io_state='SETTLED').aggregate(value=Sum('reserved_bytes'))['value'] or 0
    return {'retained_count':files.count(),'retained_bytes':total,'reserved_bytes':pending,
        'max_count':10,'max_bytes':50*1024*1024}


def owner_files(*,user,session_id,engagement_id):
    selected=owned_section(user,engagement_id,'SENSITIVE')
    with assessment_reader(user_id=user.pk,session_id=session_id,related_user_ids=party_ids(selected)) as context:
        owned_section(context.actor,engagement_id,'SENSITIVE')
        retained_owner_guard(selected)
        return {'items':[file_projection(file) for file in Attachment.objects.filter(
            section__engagement_id=engagement_id).exclude(state='DELETED').order_by('created_at','id')],
            'quota':engagement_quota(engagement_id)}


def party_ids(engagement):
    return [engagement.athlete_profile.user_id,engagement.offering.coach_profile.user_id]


def retained_owner_guard(selected):
    current=Engagement.objects.get(pk=selected.pk)
    _,closed_at,_=effective_lifecycle(current,database_now())
    if closed_at and database_now()>=closed_at+timedelta(days=RETENTION_DAYS):
        raise CommandError('RETENTION_EXPIRED',410)
    return current


def lock_file_parent(engagement):
    CoachOffering.objects.select_for_update().get(pk=engagement.offering_id)
    Engagement.objects.select_for_update().get(pk=engagement.pk)
    lock_assessment_rows([engagement.pk])


def pending_cleanup(file_id,*,io_state):
    selected=Attachment.objects.select_related('section__engagement__athlete_profile','section__engagement__offering__coach_profile').get(pk=file_id)
    engagement=selected.section.engagement
    with domain_transaction(related_user_ids=party_ids(engagement)):
        lock_file_parent(engagement)
        file=Attachment.objects.select_for_update().get(pk=file_id)
        if file.state=='DELETED':return
        file.state='DELETE_PENDING';file.io_state=io_state;file.access_epoch+=1
        file.deleted_at=file.deleted_at or database_now();file.updated_at=database_now()
        file.save(update_fields=['state','io_state','access_epoch','deleted_at','updated_at'])


@sensitive_variables()
def upload_file(*,user,session_id,request_key,engagement_id,draft_revision,media_type,uploaded_file):
    selected=owned_section(user,engagement_id,'SENSITIVE')
    parties=party_ids(selected)
    # No protected media decoder/key/storage access until the live actor and
    # engagement have been checked. The API has already enforced CSRF.
    with domain_transaction(actor_id=user.pk,session_id=session_id,related_user_ids=parties) as context:
        owned_section(context.actor,engagement_id,'SENSITIVE')
        engagement,section=lock_active_section(selected,'SENSITIVE')
        if section.draft_revision!=draft_revision:raise CommandError('STALE_REVISION')
        if section.draft_payload is None:raise CommandError('DRAFT_REQUIRED')
        section_id=section.pk;section_epoch=section.access_epoch
    try:content=uploaded_file.read(10*1024*1024+1)
    finally:uploaded_file.close()
    processed=validate_file_bytes(content,media_type=media_type)
    cipher=configured_cipher();store=configured_object_store();file_id=uuid4()
    envelope=cipher.encrypt_file(processed,context=ContentContext(engagement_id,section_id,'SENSITIVE',draft_revision,file_id))
    encrypted=json.dumps(envelope,sort_keys=True,separators=(',',':')).encode('ascii')
    digest=salted_hmac('hamghadam.attachment-upload',content,algorithm='sha256').hexdigest()

    def authorize(context,resource_type,resource_id):
        owned_section(context.actor,engagement_id,'SENSITIVE')
        if not Attachment.objects.filter(pk=resource_id,section__engagement_id=engagement_id).exists():
            raise CommandError('NOT_FOUND',404)

    def apply(context):
        owned_section(context.actor,engagement_id,'SENSITIVE')
        current,current_section=lock_active_section(selected,'SENSITIVE')
        if current_section.draft_revision!=draft_revision or current_section.access_epoch!=section_epoch:
            raise CommandError('STALE_REVISION')
        quota=engagement_quota(current.pk)
        if quota['retained_count']>=10 or quota['retained_bytes']+len(processed)>quota['max_bytes']:
            raise CommandError('ATTACHMENT_QUOTA_EXCEEDED',409)
        now=database_now()
        Attachment.objects.create(id=file_id,section=current_section,content_revision=draft_revision,
            state='STAGED',io_state='UPLOADING',media_type=media_type,reserved_bytes=len(processed),
            plaintext_bytes=len(processed),object_key=store.object_key(engagement_id,file_id),
            encryption_kid=envelope['kid'],nonce=envelope['nonce'],ciphertext_sha256=hashlib.sha256(encrypted).hexdigest(),
            upload_digest=digest,reservation_due_at=now+timedelta(minutes=15),created_at=now,updated_at=now)
        enqueue_work(kind='CLEAN_ORPHAN',dedupe_key='upload:'+str(file_id),resource_type='attachment',resource_id=file_id,
            scope={'section_id':str(section_id),'file_id':str(file_id)},due_at=now+timedelta(minutes=15))
        return CommandResult('attachment',file_id,201)

    result=execute_party_transition(selected=selected,actor_id=user.pk,session_id=session_id,related_user_ids=parties,
        operation='UPLOAD_ATTACHMENT',request_key=request_key,payload={'engagement_id':str(engagement_id),
            'draft_revision':draft_revision,'media_type':media_type,'upload_digest':digest},apply=apply,authorize_replay=authorize)
    if result.replayed:
        file=Attachment.objects.get(pk=result.resource_id)
        return file_projection(file),201 if file.state in ('READY','SHARED') else 202
    try:store.put(store.object_key(engagement_id,file_id),encrypted)
    except PrivateStorageUnavailable:
        pending_cleanup(file_id,io_state='UNCERTAIN')
        return file_projection(Attachment.objects.get(pk=file_id)),202
    try:
        with domain_transaction(actor_id=user.pk,session_id=session_id,related_user_ids=parties) as context:
            owned_section(context.actor,engagement_id,'SENSITIVE')
            _,current_section=lock_active_section(selected,'SENSITIVE')
            file=Attachment.objects.select_for_update().get(pk=file_id)
            if (current_section.draft_revision!=draft_revision or current_section.access_epoch!=section_epoch or
                    file.state!='STAGED' or file.deleted_at is not None):raise CommandError('STALE_REVISION')
            file.state='READY';file.io_state='SETTLED';file.updated_at=database_now()
            file.save(update_fields=['state','io_state','updated_at'])
            record_business_event('FILE_UPLOADED',actor=context.actor,resource_kind='attachment',resource_id=file.pk,
                metadata={'section_id':section_id,'file_id':file_id,'revision':draft_revision})
            WorkItem.objects.filter(dedupe_key='upload:'+str(file_id)).update(state='DONE',completed_at=database_now(),
                updated_at=database_now(),last_error_code='')
    except CommandError:
        pending_cleanup(file_id,io_state='SETTLED')
        raise
    return file_projection(file),201


def owned_attachment(user,file_id):
    require_athlete(user)
    file=Attachment.objects.select_related('section__engagement__athlete_profile',
        'section__engagement__offering__coach_profile').filter(pk=file_id,
            section__engagement__athlete_profile__user_id=user.pk).first()
    if file is None:raise CommandError('NOT_FOUND',404)
    return file


def file_status(*,user,session_id,file_id):
    selected=owned_attachment(user,file_id)
    with assessment_reader(user_id=user.pk,session_id=session_id,related_user_ids=party_ids(selected.section.engagement)) as context:
        owned_attachment(context.actor,file_id)
        retained_owner_guard(selected.section.engagement)
        file=Attachment.objects.get(pk=file_id)
        return {**file_projection(file),'deletion_status':'COMPLETE' if file.state=='DELETED' else
            'PENDING' if file.deleted_at else 'NOT_REQUESTED','physical_verified_at':file.physical_verified_at}


def delete_file(*,user,session_id,request_key,file_id,expected_revision):
    selected=owned_attachment(user,file_id);engagement=selected.section.engagement

    def authorize(context,resource_type,resource_id):
        owned_attachment(context.actor,resource_id);retained_owner_guard(engagement)

    def apply(context):
        owned_attachment(context.actor,file_id)
        retained_owner_guard(engagement);lock_file_parent(engagement)
        file=Attachment.objects.select_for_update().get(pk=file_id)
        if file.state!='DELETED':
            if file.access_epoch!=expected_revision:raise CommandError('STALE_REVISION')
            file.state='DELETE_PENDING';file.deleted_at=file.deleted_at or database_now()
            file.access_epoch+=1;file.updated_at=database_now()
            file.save(update_fields=['state','deleted_at','access_epoch','updated_at'])
            enqueue_work(kind='DELETE_SCOPE',dedupe_key='delete-file:'+str(file_id),resource_type='attachment',resource_id=file_id,
                scope={'section_id':str(file.section_id),'file_id':str(file_id),
                    'effective_deletion_at':file.deleted_at.isoformat(),'time_basis':'EXACT'})
            record_business_event('FILE_DELETED',actor=context.actor,resource_kind='attachment',resource_id=file_id,
                metadata={'section_id':file.section_id,'file_id':file_id,'revision':file.access_epoch})
        return CommandResult('attachment',file_id,202)

    execute_party_transition(selected=engagement,actor_id=user.pk,session_id=session_id,related_user_ids=party_ids(engagement),
        operation='DELETE_ATTACHMENT',request_key=request_key,payload={'file_id':str(file_id),'expected_revision':expected_revision},
        apply=apply,authorize_replay=authorize)
    complete=purge_attachment(file_id)
    return file_status(user=user,session_id=session_id,file_id=file_id),200 if complete else 202


def purge_attachment(file_id):
    """Owning domain confirmation shared by owner DELETE and the simple worker.

    An unfinished/uncertain writer retains budget. Never force it SETTLED merely
    because an absent-object observation happens to succeed.
    """
    selected=Attachment.objects.select_related('section__engagement__athlete_profile',
        'section__engagement__offering__coach_profile').get(pk=file_id)
    engagement=selected.section.engagement
    with domain_transaction(related_user_ids=party_ids(engagement)):
        lock_file_parent(engagement);file=Attachment.objects.select_for_update().get(pk=file_id)
        if file.state=='DELETED':return True
        if file.deleted_at is None or file.state not in ('DELETE_PENDING','SUPERSEDED') or file.io_state!='SETTLED':return False
        key=file.object_key;epoch=file.access_epoch
    try:absent=configured_object_store().remove_all_versions(key)
    except PrivateStorageUnavailable:return False
    if not absent:return False
    with domain_transaction(related_user_ids=party_ids(engagement)):
        lock_file_parent(engagement);file=Attachment.objects.select_for_update().get(pk=file_id)
        if file.state=='DELETED':return True
        if file.io_state!='SETTLED' or file.deleted_at is None or file.access_epoch!=epoch:return False
        file.state='DELETED';file.reserved_bytes=0;file.plaintext_bytes=None;file.shared_revision=None
        file.encryption_kid=None;file.nonce=None;file.ciphertext_sha256=None;file.upload_digest=None
        file.physical_verified_at=database_now();file.updated_at=database_now()
        file.save(update_fields=['state','reserved_bytes','plaintext_bytes','shared_revision','encryption_kid',
            'nonce','ciphertext_sha256','upload_digest','physical_verified_at','updated_at'])
        CommandReceipt.objects.filter(resource_type='attachment',resource_id=file_id,
            operation='UPLOAD_ATTACHMENT').update(request_hmac=None)
        # A running worker completes its own row after this actual confirmation.
        WorkItem.objects.filter(resource_type='attachment',resource_id=file_id).exclude(state__in=['DONE','RUNNING']).update(
            state='DONE',completed_at=database_now(),updated_at=database_now(),last_error_code='')
        return True

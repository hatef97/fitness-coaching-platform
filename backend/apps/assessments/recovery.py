"""Small local maintenance operations; no time-based proof of writer settlement."""
import os
import re
from itertools import islice
from uuid import UUID
from django.db.models import Exists,OuterRef,Q
from django.db import transaction

from apps.engagements.commands import database_now,domain_transaction
from apps.engagements.work import enqueue_work
from apps.engagements.models import WorkItem
from apps.security_audit.services import record_business_event
from .models import Attachment,AssessmentSection
from .files import party_ids,lock_file_parent,purge_attachment
from .object_store import configured_object_store,configured_maintenance_store


def require_environment(environment):
    if not isinstance(environment,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}',environment) or environment!=os.environ.get('FCP_DATA_ENVIRONMENT_ID'):
        raise ValueError('Exact configured data environment is required')


def retry_storage_work(work_id):
    with transaction.atomic():
        work=WorkItem.objects.select_for_update().get(pk=work_id)
        if work.kind not in ('DELETE_SCOPE','CLEAN_ORPHAN') or work.resource_type not in ('attachment','assessment_section','engagement'):
            raise ValueError('Only existing storage cleanup work can be retried here')
        if work.state!='BLOCKED' or work.last_error_code=='MULTIPART_UNVERIFIED':return False
        now=database_now()
        work.state='PENDING';work.attempts=0;work.due_at=now;work.last_error_code='';work.updated_at=now
        work.save(update_fields=['state','attempts','due_at','last_error_code','updated_at'])
        return True


def recover_attachment(item):
    if item.resource_type!='attachment':return False
    file=Attachment.objects.filter(pk=item.resource_id).first()
    if file is None:return False
    if file.state in ('READY','SHARED','DELETED'):return True
    if file.io_state!='SETTLED' or file.deleted_at is None:return False
    return purge_attachment(file.pk)


def scan_storage_work(*,limit):
    """Repair bounded missing work only; never silently rearm a blocked job."""
    if type(limit) is not int or not 1<=limit<=500:raise ValueError('Invalid scan limit')
    cleanup=WorkItem.objects.filter(resource_type='attachment',resource_id=OuterRef('pk'),
        kind__in=['DELETE_SCOPE','CLEAN_ORPHAN']).exclude(state='DONE')
    files=Attachment.objects.filter(Q(state__in=['DELETE_PENDING','SUPERSEDED'])|
        Q(state='STAGED',reservation_due_at__lte=database_now())).alias(has_cleanup=Exists(cleanup)).filter(has_cleanup=False)
    ids=list(files.order_by('reservation_due_at','pk').values_list('pk',flat=True)[:limit])
    for file_id in ids:
        selected=Attachment.objects.select_related('section__engagement__athlete_profile',
            'section__engagement__offering__coach_profile').get(pk=file_id)
        engagement=selected.section.engagement
        with domain_transaction(related_user_ids=party_ids(engagement)):
            lock_file_parent(engagement);file=Attachment.objects.select_for_update().get(pk=file_id)
            if file.state not in ('STAGED','DELETE_PENDING','SUPERSEDED'):continue
            if file.deleted_at is None:
                if file.reservation_due_at>database_now():continue
                enqueue_work(kind='CLEAN_ORPHAN',dedupe_key='recover-upload:'+str(file.pk),resource_type='attachment',resource_id=file.pk,
                    scope={'section_id':str(file.section_id),'file_id':str(file.pk)})
            else:
                enqueue_work(kind='DELETE_SCOPE',dedupe_key='recover-file:'+str(file.pk),resource_type='attachment',resource_id=file.pk,
                    scope={'section_id':str(file.section_id),'file_id':str(file.pk),
                        'effective_deletion_at':file.deleted_at.isoformat(),'time_basis':'EXACT'})
    cleanup=WorkItem.objects.filter(kind='DELETE_SCOPE',resource_type='assessment_section',resource_id=OuterRef('pk'),scope__field_code__isnull=True)
    ids=list(AssessmentSection.objects.filter(deletion_effective_at__isnull=False).alias(has_cleanup=Exists(cleanup))
        .filter(has_cleanup=False).order_by('deletion_effective_at','pk').values_list('pk',flat=True)[:limit])
    from .deletion import mark_deleted
    for section_id in ids:
        section=AssessmentSection.objects.select_related('engagement__athlete_profile','engagement__offering__coach_profile').get(pk=section_id)
        with domain_transaction(related_user_ids=party_ids(section.engagement)):
            lock_file_parent(section.engagement);section.refresh_from_db()
            mark_deleted(section,effective_at=section.deletion_effective_at)


def recover_orphan_scope(item):
    """Retry only an exact orphan identity recorded during quiescent maintenance."""
    if item.resource_type!='engagement' or set(item.scope)!={'file_id','effective_deletion_at','time_basis'}:return False
    if item.last_error_code=='MULTIPART_UNVERIFIED':return False
    store=configured_object_store();key=store.object_key(item.resource_id,item.scope['file_id'])
    with domain_transaction():
        if Attachment.objects.filter(object_key=key).exists():return False
    return store.remove_all_versions(key)


def clean_orphans(*,environment,engagement_id,limit,after_key=None):
    require_environment(environment)
    engagement_id=UUID(str(engagement_id))
    if type(limit) is not int or not 1<=limit<=500:raise ValueError('Invalid scan limit')
    store=configured_object_store();operator=configured_maintenance_store();inspected=deleted=0
    partial,truncated=operator.incomplete_keys(engagement_id,limit=limit)
    # Bound raw version records as well as distinct operations. A version-only
    # key behind a delete marker still needs all-version cleanup.
    completed=list(islice(store.list_keys(engagement_id,after_key=after_key,include_versions=True),limit))
    keys=list(dict.fromkeys(completed))
    recorded=list(WorkItem.objects.filter(kind='DELETE_SCOPE',resource_type='engagement',resource_id=engagement_id,
        state='BLOCKED',last_error_code='MULTIPART_UNVERIFIED').order_by('created_at','pk')[:limit])
    pending={store.object_key(engagement_id,item.scope['file_id']) for item in recorded}
    extra=sorted((set(partial)|pending)-set(keys))
    selected=keys+extra[:limit-len(keys)]
    for key in selected:
        inspected+=1;file_id=UUID(key.rsplit('/',1)[1])
        with domain_transaction():
            if Attachment.objects.filter(object_key=key).exists():continue
            dedupe=f'orphan-file:{engagement_id}:{file_id}'
            work=WorkItem.objects.filter(dedupe_key=dedupe).first()
            if work is None:
                work=enqueue_work(kind='DELETE_SCOPE',dedupe_key=dedupe,resource_type='engagement',resource_id=engagement_id,
                    scope={'file_id':str(file_id),'effective_deletion_at':database_now().isoformat(),'time_basis':'EXACT'})
            elif work.kind!='DELETE_SCOPE' or work.resource_type!='engagement' or work.resource_id!=engagement_id or work.scope.get('file_id')!=str(file_id):
                raise ValueError('Orphan deletion identity mismatch')
            # Interrupted multipart clearance must never become an automatic
            # object-only deletion success. Repeat this operator operation.
            work.state='BLOCKED';work.completed_at=None;work.last_error_code='MULTIPART_UNVERIFIED';work.updated_at=database_now()
            work.save(update_fields=['state','completed_at','last_error_code','updated_at'])
        if not operator.abort_incomplete(key):continue
        work.state='PENDING';work.last_error_code='';work.updated_at=database_now()
        work.save(update_fields=['state','last_error_code','updated_at'])
        if recover_orphan_scope(work):
            WorkItem.objects.filter(pk=work.pk).update(state='DONE',completed_at=database_now(),updated_at=database_now(),last_error_code='')
            deleted+=1
    return {'inspected_count':inspected,'deleted_count':deleted,
        'scan_limit_reached':len(completed)==limit or truncated or len(recorded)==limit or len(extra)>limit-len(keys),
        'next_after':completed[-1] if len(completed)==limit else None}


def settle_abandoned_upload(file_id,*,environment,writers_stopped,storage_quiescent):
    require_environment(environment)
    if writers_stopped is not True or storage_quiescent is not True:
        raise ValueError('Stop all upload writers and establish storage quiescence first')
    selected=Attachment.objects.select_related('section__engagement__athlete_profile',
        'section__engagement__offering__coach_profile').get(pk=file_id)
    engagement=selected.section.engagement
    if selected.state=='DELETED':return True
    if selected.state not in ('STAGED','DELETE_PENDING','SUPERSEDED'):
        raise ValueError('Published live files cannot be abandoned by this command')
    if selected.deleted_at is None and selected.reservation_due_at>database_now():
        raise ValueError('Unexpired upload reservation cannot be abandoned')
    if not configured_maintenance_store().abort_incomplete(selected.object_key):return False
    with domain_transaction(related_user_ids=party_ids(engagement)):
        lock_file_parent(engagement);file=Attachment.objects.select_for_update().get(pk=file_id)
        if file.state=='DELETED':return True
        if file.state not in ('STAGED','DELETE_PENDING','SUPERSEDED'):
            raise ValueError('Published live files cannot be abandoned by this command')
        if file.access_epoch!=selected.access_epoch:raise ValueError('Attachment changed during maintenance; review current state')
        now=database_now()
        if file.deleted_at is None and file.reservation_due_at>now:
            raise ValueError('Unexpired upload reservation cannot be abandoned')
        file.state='DELETE_PENDING';file.io_state='SETTLED';file.deleted_at=file.deleted_at or now
        file.access_epoch+=1;file.updated_at=now
        file.save(update_fields=['state','io_state','deleted_at','access_epoch','updated_at'])
        enqueue_work(kind='DELETE_SCOPE',dedupe_key='recover-file:'+str(file.pk),resource_type='attachment',resource_id=file.pk,
            scope={'section_id':str(file.section_id),'file_id':str(file.pk),
                'effective_deletion_at':file.deleted_at.isoformat(),'time_basis':'EXACT'})
        record_business_event('FILE_DELETED',resource_kind='attachment',resource_id=file.pk,
            metadata={'section_id':file.section_id,'file_id':file.pk,'revision':file.access_epoch})
    # Explicit operator evidence establishes settlement, not elapsed time or a
    # possibly transient absent-object observation. Actual absence still follows.
    return purge_attachment(file_id)

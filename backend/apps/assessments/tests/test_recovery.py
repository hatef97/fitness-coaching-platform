"""Ordinary maintenance command boundary, real isolated PostgreSQL and SILO."""
import json
import os
from io import StringIO
from uuid import uuid4

import pytest
from django.core.management import call_command,CommandError
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration
from .test_uploads import upload_scenario,png,storage_environment

pytestmark=pytest.mark.skipif(os.environ.get('FCP_STORAGE_TEST')!='1',reason='Requires isolated approved SILO')


@pytest.mark.django_db(transaction=True)
def test_uncertain_upload_keeps_quota_until_explicit_quiescent_operator_cleanup_verifies_absence(demo_operator,storage_environment,monkeypatch):
    from apps.assessments.object_store import configured_object_store,configured_maintenance_store,PrivateObjectStore,PrivateStorageUnavailable
    from apps.engagements.models import WorkItem
    from apps.engagements.commands import database_now
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    store=configured_object_store();original=PrivateObjectStore.put
    with monkeypatch.context() as network:
        def lost_response(self,key,ciphertext):
            original(self,key,ciphertext)
            raise PrivateStorageUnavailable()
        network.setattr(PrivateObjectStore,'put',lost_response)
        uploaded=athlete.post(f'/api/v1/engagements/{engagement_id}/assessment-files/',
            {'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',png(),content_type='image/png')},
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert uploaded.status_code==202
    file_id=uploaded.json()['id'];key=store.object_key(engagement_id,file_id)
    operator=configured_maintenance_store()
    partial=operator.client._create_multipart_upload(operator.bucket,key,{})
    operator.client._upload_part(operator.bucket,key,b'Synthetic abandoned partial bytes',None,partial,1)
    try:
        assert len(operator.client._list_parts(operator.bucket,key,partial).parts)==1
        assert key in operator.incomplete_keys(engagement_id)[0]
        base=f'/api/v1/assessment-files/{file_id}/status/'
        assert store.get(key) is not None
        WorkItem.objects.filter(kind='CLEAN_ORPHAN',resource_id=file_id).update(due_at=database_now())
        call_command('run_phase2_work',once=True,max_items=20,stdout=StringIO())
        pending=athlete.get(base,**headers).json()
        assert pending['state']=='DELETE_PENDING' and pending['deletion_status']=='PENDING'
        assert pending['physical_verified_at'] is None
        assert athlete.get(f'/api/v1/engagements/{engagement_id}/assessment-files/',**headers).json()['quota']['retained_bytes']>0
        with pytest.raises(CommandError):
            call_command('maintain_phase2_storage',environment='fcp-p2-test',settle_upload=file_id,stdout=StringIO())
        assert store.get(key) is not None
        with monkeypatch.context() as missing_operator:
            missing_operator.delenv('FCP_STORAGE_MAINTENANCE_ACCESS_KEY_FILE')
            with pytest.raises(CommandError):
                call_command('maintain_phase2_storage',environment='fcp-p2-test',settle_upload=file_id,
                    confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=StringIO())
        assert athlete.get(base,**headers).json()['deletion_status']=='PENDING'
        assert key in operator.incomplete_keys(engagement_id)[0]
        output=StringIO()
        call_command('maintain_phase2_storage',environment='fcp-p2-test',settle_upload=file_id,
            confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=output)
        assert json.loads(output.getvalue())['physical_verified'] is True
        complete=athlete.get(base,**headers).json()
        assert complete['state']=='DELETED' and complete['deletion_status']=='COMPLETE'
        assert complete['physical_verified_at']
        assert athlete.get(f'/api/v1/engagements/{engagement_id}/assessment-files/',**headers).json()['quota']['retained_bytes']==0
        assert store.get(key) is None
        assert key not in operator.incomplete_keys(engagement_id)[0]
    finally:
        operator.client._abort_multipart_upload(operator.bucket,key,partial)
        assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('missing_job',[False,True])
def test_worker_recovers_settled_upload_after_concurrent_closure_without_deleting_other_live_files(missing_job,demo_operator,storage_environment,monkeypatch):
    from apps.assessments.object_store import configured_object_store,PrivateObjectStore
    from apps.engagements.models import WorkItem
    from apps.engagements.commands import database_now
    from .test_file_access import uploaded_scenario
    other,other_csrf,other_headers,_,_,other_id,live=uploaded_scenario()
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    store=configured_object_store();original=PrivateObjectStore.put
    live_key=store.object_key(other_id,live['id']);orphan_key=None
    try:
        with monkeypatch.context() as concurrent:
            def close_after_put(self,key,ciphertext):
                original(self,key,ciphertext)
                detail=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
                closed=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',
                    {'expected_revision':detail['revision'],'reason_code':'USER_REASON'},content_type='application/json',
                    HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
                assert closed.status_code==200
            concurrent.setattr(PrivateObjectStore,'put',close_after_put)
            uploaded=athlete.post(f'/api/v1/engagements/{engagement_id}/assessment-files/',
                {'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',png(),content_type='image/png')},
                HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
            assert uploaded.status_code==409
        files=athlete.get(f'/api/v1/engagements/{engagement_id}/assessment-files/',**headers).json()
        pending=files['items'][0];orphan_key=store.object_key(engagement_id,pending['id'])
        assert pending['state']=='DELETE_PENDING' and store.get(orphan_key) is not None
        if missing_job:WorkItem.objects.filter(kind='CLEAN_ORPHAN',resource_id=pending['id']).delete()
        else:WorkItem.objects.filter(kind='CLEAN_ORPHAN',resource_id=pending['id']).update(due_at=database_now())
        call_command('run_phase2_work',once=True,max_items=30,stdout=StringIO())
        result=athlete.get(f'/api/v1/assessment-files/{pending["id"]}/status/',**headers).json()
        assert result['state']=='DELETED' and result['physical_verified_at']
        assert store.get(orphan_key) is None and store.get(live_key) is not None
        assert other.get(f'/api/v1/assessment-files/{live["id"]}/status/',**other_headers).json()['state']=='READY'
    finally:
        assert store.remove_all_versions(live_key)
        if orphan_key:assert store.remove_all_versions(orphan_key)


@pytest.mark.django_db(transaction=True)
def test_bounded_namespace_orphan_cleanup_preserves_registered_objects_and_refuses_other_environments(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store,configured_maintenance_store
    from .test_file_access import uploaded_scenario
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();live=store.object_key(engagement_id,file['id'])
    orphan=store.object_key(engagement_id,uuid4())
    incomplete=store.object_key(engagement_id,uuid4());operator=configured_maintenance_store()
    store.put(orphan,store.get(live)) # Real encrypted synthetic bytes; never expose contents.
    upload=operator.client._create_multipart_upload(operator.bucket,incomplete,{})
    operator.client._upload_part(operator.bucket,incomplete,b'Synthetic incomplete-only orphan',None,upload,1)
    try:
        assert incomplete in operator.incomplete_keys(engagement_id)[0] and store.get(incomplete) is None
        with pytest.raises(CommandError):
            call_command('maintain_phase2_storage',environment='unrelated-environment',clean_orphans=True,engagement_id=engagement_id,
                confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=StringIO())
        assert store.get(orphan) is not None and store.get(live) is not None
        output=StringIO()
        call_command('maintain_phase2_storage',environment='fcp-p2-test',clean_orphans=True,engagement_id=engagement_id,limit=100,
            confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=output)
        report=json.loads(output.getvalue())
        assert report['deleted_count']>=2 and report['inspected_count']<=100
        assert store.get(orphan) is None and store.get(live) is not None
        assert incomplete not in operator.incomplete_keys(engagement_id)[0]
        assert athlete.get(f'/api/v1/assessment-files/{file["id"]}/status/',**headers).json()['state']=='READY'
    finally:
        operator.client._abort_multipart_upload(operator.bucket,incomplete,upload)
        assert store.remove_all_versions(orphan)
        assert store.remove_all_versions(live)


@pytest.mark.django_db(transaction=True)
def test_operator_status_reports_non_sensitive_pending_work_and_capacity_without_mutating_it(demo_operator,storage_environment):
    from .test_file_access import uploaded_scenario
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        output=StringIO();call_command('phase2_status',environment='fcp-p2-test',stdout=output)
        report=json.loads(output.getvalue())
        assert report['environment']=='fcp-p2-test' and report['capacity_mismatches']==0
        assert report['attachments'][0]['count']==1
        assert not {'payload','nonce','object_key','download_url','scope','request_hmac'}&set(report)
        assert athlete.get(f'/api/v1/assessment-files/{file["id"]}/status/',**headers).json()['state']=='READY'
        assert store.get(key) is not None
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_worker_recreates_missing_lifecycle_and_retention_work_without_reopening_service(demo_operator,storage_environment):
    from .test_file_access import uploaded_scenario
    from apps.assessments.object_store import configured_object_store
    from apps.engagements.models import WorkItem
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        WorkItem.objects.filter(kind='EXPIRE_ENGAGEMENT',resource_id=engagement_id).delete()
        call_command('run_phase2_work',once=True,max_items=20,stdout=StringIO())
        assert WorkItem.objects.filter(dedupe_key='term:'+engagement_id).count()==1
        detail=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
        assert detail['effective_state']=='ACTIVE'
        closed=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',
            {'expected_revision':detail['revision'],'reason_code':'USER_REASON'},content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert closed.status_code==200
        WorkItem.objects.filter(kind='EXPIRE_RETENTION',resource_id=engagement_id).delete()
        call_command('run_phase2_work',once=True,max_items=20,stdout=StringIO())
        assert WorkItem.objects.filter(dedupe_key='retention:'+engagement_id).count()==1
        assert athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()['effective_state']=='CANCELLED'
        assert coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).status_code==403
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_operator_retry_only_requeues_blocked_storage_work_and_keeps_physical_status_pending(demo_operator,storage_environment):
    from .test_file_access import uploaded_scenario
    from apps.assessments.object_store import configured_object_store
    from apps.engagements.models import WorkItem
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        base=f'/api/v1/engagements/{engagement_id}/'
        section=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='SENSITIVE')
        deleted=athlete.delete(base+'assessment/SENSITIVE/',{'current_revision':section['current_revision']},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert deleted.status_code==202
        work_id=deleted.json()['scope']
        WorkItem.objects.filter(pk=work_id).update(state='BLOCKED',last_error_code='HANDLER_FAILED',attempts=10)
        output=StringIO();call_command('maintain_phase2_storage',environment='fcp-p2-test',retry_work=work_id,stdout=output)
        assert json.loads(output.getvalue())['retry_scheduled'] is True
        pending=athlete.get(base+'deletion-status/',**headers).json()['scopes'][0]
        assert pending['status']=='PENDING' and pending['physical_verified_at'] is None and store.get(key) is not None
        call_command('run_phase2_work',once=True,max_items=20,stdout=StringIO())
        assert athlete.get(base+'deletion-status/',**headers).json()['scopes'][0]['status']=='VERIFIED'
        assert store.get(key) is None
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_retry_cannot_bypass_multipart_clearance_or_target_finance(demo_operator,storage_environment):
    from apps.engagements.work import enqueue_work
    from apps.engagements.models import WorkItem
    resource=uuid4()
    blocked=enqueue_work(kind='DELETE_SCOPE',dedupe_key='orphan-test:'+str(resource),resource_type='engagement',resource_id=uuid4(),
        scope={'file_id':str(resource),'effective_deletion_at':'2026-12-03T00:00:00+00:00','time_basis':'EXACT'})
    WorkItem.objects.filter(pk=blocked.pk).update(state='BLOCKED',last_error_code='MULTIPART_UNVERIFIED')
    output=StringIO();call_command('maintain_phase2_storage',environment='fcp-p2-test',retry_work=str(blocked.pk),stdout=output)
    assert json.loads(output.getvalue())['retry_scheduled'] is False
    blocked.refresh_from_db();assert blocked.state=='BLOCKED' and blocked.last_error_code=='MULTIPART_UNVERIFIED'
    financial=enqueue_work(kind='VERIFY_PAYMENT',dedupe_key='payment-test:'+str(uuid4()),resource_type='payment_attempt',resource_id=uuid4())
    WorkItem.objects.filter(pk=financial.pk).update(state='BLOCKED')
    with pytest.raises(CommandError):call_command('maintain_phase2_storage',environment='fcp-p2-test',retry_work=str(financial.pk),stdout=StringIO())
    financial.refresh_from_db();assert financial.state=='BLOCKED'


@pytest.mark.django_db(transaction=True)
def test_operator_resumes_recorded_multipart_only_orphan_after_process_interrupts_following_abort(storage_environment,monkeypatch):
    from apps.assessments.object_store import configured_maintenance_store,MaintenanceObjectStore
    from apps.engagements.models import WorkItem
    operator=configured_maintenance_store();engagement_id=uuid4();file_id=uuid4()
    key=operator.object_key(engagement_id,file_id)
    upload=operator.client._create_multipart_upload(operator.bucket,key,{})
    operator.client._upload_part(operator.bucket,key,b'Synthetic interrupted orphan',None,upload,1)
    original=MaintenanceObjectStore.abort_incomplete
    try:
        with monkeypatch.context() as interrupted:
            def abort_then_interrupt(self,target):
                assert original(self,target) is True
                raise KeyboardInterrupt()
            interrupted.setattr(MaintenanceObjectStore,'abort_incomplete',abort_then_interrupt)
            with pytest.raises(KeyboardInterrupt):
                call_command('maintain_phase2_storage',environment='fcp-p2-test',clean_orphans=True,engagement_id=str(engagement_id),
                    confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=StringIO())
        work=WorkItem.objects.get(dedupe_key=f'orphan-file:{engagement_id}:{file_id}')
        assert work.state=='BLOCKED' and work.last_error_code=='MULTIPART_UNVERIFIED'
        effective=work.scope['effective_deletion_at']
        assert operator.incomplete_keys(engagement_id)[0]==[] and operator.get(key) is None
        call_command('maintain_phase2_storage',environment='fcp-p2-test',clean_orphans=True,engagement_id=str(engagement_id),
            confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=StringIO())
        work.refresh_from_db();assert work.state=='DONE' and work.completed_at
        assert work.scope['effective_deletion_at']==effective
    finally:
        operator.client._abort_multipart_upload(operator.bucket,key,upload)
        assert operator.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_operator_discovers_and_removes_version_only_orphan_in_new_isolated_bucket(storage_environment,monkeypatch):
    from io import BytesIO
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from minio.versioningconfig import VersioningConfig,ENABLED
    from apps.assessments.object_store import configured_maintenance_store
    operator=configured_maintenance_store();bucket='fcp-p2020-'+uuid4().hex
    engagement_id=uuid4();file_id=uuid4();key=operator.object_key(engagement_id,file_id)
    keys=sorted([key,operator.object_key(engagement_id,uuid4())])
    operator.client.make_bucket(bucket)
    try:
        operator.client.set_bucket_versioning(bucket,VersioningConfig(ENABLED))
        ciphertext=AESGCM(AESGCM.generate_key(bit_length=256)).encrypt(os.urandom(12),b'Synthetic version fixture',b'isolated')
        for key in keys:
            operator.client.put_object(bucket,key,BytesIO(ciphertext),len(ciphertext))
            operator.client.remove_object(bucket,key)
            assert list(operator.client.list_objects(bucket,prefix=key,recursive=True))==[]
            assert len(list(operator.client.list_objects(bucket,prefix=key,recursive=True,include_version=True)))==2
        # This process is the privileged operator test seam, not a web account.
        with monkeypatch.context() as isolated:
            isolated.setenv('FCP_STORAGE_BUCKET',bucket)
            isolated.setenv('FCP_STORAGE_ACCESS_KEY_FILE',os.environ['FCP_STORAGE_MAINTENANCE_ACCESS_KEY_FILE'])
            isolated.setenv('FCP_STORAGE_SECRET_KEY_FILE',os.environ['FCP_STORAGE_MAINTENANCE_SECRET_KEY_FILE'])
            output=StringIO()
            call_command('maintain_phase2_storage',environment='fcp-p2-test',clean_orphans=True,engagement_id=str(engagement_id),limit=1,
                confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=output)
            first=json.loads(output.getvalue());assert first['inspected_count']==1 and first['next_after']==keys[0]
            assert list(operator.client.list_objects(bucket,prefix=keys[0],recursive=True,include_version=True))==[]
            assert len(list(operator.client.list_objects(bucket,prefix=keys[1],recursive=True,include_version=True)))==2
            call_command('maintain_phase2_storage',environment='fcp-p2-test',clean_orphans=True,engagement_id=str(engagement_id),limit=1,
                after_key=first['next_after'],confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=StringIO())
        assert list(operator.client.list_objects(bucket,recursive=True,include_version=True))==[]
    finally:
        for version in operator.client.list_objects(bucket,recursive=True,include_version=True):
            operator.client.remove_object(bucket,version.object_name,version_id=version.version_id)
        operator.client.remove_bucket(bucket) # Only the fresh disposable bucket above.


@pytest.mark.django_db(transaction=True)
def test_recorded_orphan_backlog_reports_partial_until_all_scopes_are_reverified(storage_environment):
    from apps.engagements.work import enqueue_work
    from apps.engagements.models import WorkItem
    engagement_id=uuid4();ids=[]
    # Durable post-abort fixtures: storage is already absent, but each
    # interrupted operator obligation still needs actual re-verification.
    for _ in range(2):
        file_id=uuid4()
        item=enqueue_work(kind='DELETE_SCOPE',dedupe_key=f'orphan-file:{engagement_id}:{file_id}',
            resource_type='engagement',resource_id=engagement_id,
            scope={'file_id':str(file_id),'effective_deletion_at':'2026-12-03T00:00:00+00:00','time_basis':'EXACT'})
        WorkItem.objects.filter(pk=item.pk).update(state='BLOCKED',last_error_code='MULTIPART_UNVERIFIED')
        ids.append(item.pk)
    output=StringIO()
    call_command('maintain_phase2_storage',environment='fcp-p2-test',clean_orphans=True,engagement_id=str(engagement_id),limit=1,
        confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=output)
    report=json.loads(output.getvalue())
    assert report['deleted_count']==1 and report['scan_limit_reached'] is True
    assert WorkItem.objects.filter(pk__in=ids,state='BLOCKED').count()==1
    call_command('maintain_phase2_storage',environment='fcp-p2-test',clean_orphans=True,engagement_id=str(engagement_id),limit=1,
        confirm_writers_stopped=True,confirm_storage_quiescent=True,stdout=StringIO())
    assert WorkItem.objects.filter(pk__in=ids,state='DONE').count()==2

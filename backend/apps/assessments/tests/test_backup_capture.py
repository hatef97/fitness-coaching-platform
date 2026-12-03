"""Real DB/object acquisition at the approved operator checkpoint seam."""
from datetime import datetime,timedelta
from uuid import uuid4
import pytest

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration
from .test_uploads import storage_environment


@pytest.mark.django_db(transaction=True)
def test_capture_keeps_pending_deleted_object_and_proves_db_erasure_without_extending_effective_deadline(demo_operator,storage_environment):
    from .test_file_access import uploaded_scenario,share_file
    from apps.assessments.backup_capture import capture_checkpoint_state
    from apps.assessments.backups import checkpoint_expiry
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        shared=share_file(athlete,csrf,headers,engagement_id,file['id']);assert shared.status_code==200
        deleted=athlete.delete(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/',
            {'current_revision':shared.json()['current_revision']},content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert deleted.status_code==202
        captured=capture_checkpoint_state(environment='fcp-p2-test')
        assert captured['objects'][key]==store.get(key)
        section=next(row for row in captured['deletions'] if row['resource_id']==shared.json()['id'])
        assert section['db_excluded'] is True and section['objects_excluded'] is False
        effective=section['effective_deletion_at']
        assert checkpoint_expiry(created_at=effective+timedelta(days=6),deletions=captured['deletions'])==effective+timedelta(days=7)
        assert len(captured['database_fingerprint'])==64
        assert store.remove_all_versions(key)
        cleaned=capture_checkpoint_state(environment='fcp-p2-test')
        section=next(row for row in cleaned['deletions'] if row['resource_id']==shared.json()['id'])
        assert section['db_excluded'] is True and section['objects_excluded'] is True
        assert key not in cleaned['objects']
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_capture_refuses_unknown_objects_and_mismatched_registered_ciphertext(demo_operator,storage_environment):
    from .test_file_access import uploaded_scenario
    from apps.assessments.backup_capture import capture_checkpoint_state
    from apps.assessments.backups import BackupUnavailable
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id']);unknown=store.object_key(engagement_id,uuid4())
    original=store.get(key)
    try:
        store.put(unknown,b'Synthetic unexplained object fixture')
        with pytest.raises(BackupUnavailable):capture_checkpoint_state(environment='fcp-p2-test')
        assert store.get(unknown) is not None # Observation never silently cleans.
        assert store.remove_all_versions(unknown)
        store.put(key,b'Synthetic incorrect generation fixture')
        with pytest.raises(BackupUnavailable):capture_checkpoint_state(environment='fcp-p2-test')
        store.put(key,original)
        assert capture_checkpoint_state(environment='fcp-p2-test')['objects'][key]==original
    finally:
        assert store.remove_all_versions(unknown)
        assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_erased_field_is_excluded_and_later_independently_shared_content_does_not_resurrect_erased_version(demo_operator,storage_environment):
    from .test_active_sections import active_scenario
    from .test_file_access import share_file
    from apps.assessments.backup_capture import capture_checkpoint_state
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    saved=athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':'Synthetic erased field'}},
        HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert saved.status_code==200
    shared=share_file(athlete,csrf,headers,engagement_id,None);assert shared.status_code==200
    deleted=athlete.delete(base+'SENSITIVE/fields/injuries/',{'expected_revision':shared.json()['current_revision']},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert deleted.status_code==200
    old=capture_checkpoint_state(environment='fcp-p2-test')
    assert old['deletions'][0]['db_excluded'] is True and old['deletions'][0]['objects_excluded'] is True
    saved=athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':'Synthetic independently entered content'}},
        HTTP_IF_MATCH='2',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert saved.status_code==200
    shared=share_file(athlete,csrf,headers,engagement_id,None,draft_revision=3,shared_revision=1);assert shared.status_code==200
    current=capture_checkpoint_state(environment='fcp-p2-test')
    assert current['deletions'][0]['db_excluded'] is True

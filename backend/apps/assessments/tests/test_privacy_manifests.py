"""Authenticated current-state export at the approved operator/real DB seam."""
import base64
from datetime import datetime,timedelta
from copy import deepcopy
import json
import secrets
from uuid import uuid4

import pytest

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration,request_scenario
from .test_uploads import storage_environment


@pytest.fixture
def manifest_key(tmp_path,monkeypatch,assessment_keys):
    path=tmp_path/'manifest_key'
    path.write_text(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip('='),encoding='ascii')
    monkeypatch.setenv('FCP_PRIVACY_MANIFEST_KEY_FILE',str(path))


@pytest.mark.django_db(transaction=True)
def test_manifest_binds_checkpoint_target_and_current_revocations_not_signature_alone(demo_operator,storage_environment,manifest_key):
    from apps.assessments.privacy_manifests import export_current_manifest,verify_current_manifest
    from apps.assessments.privacy import current_privacy_metadata
    from apps.assessments.backups import BackupUnavailable
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert submitted.status_code==201
    base=f'/api/v1/engagements/{submitted.json()["id"]}/'
    checkpoint_id=str(uuid4());digest='a'*64
    args={'checkpoint_id':checkpoint_id,'checkpoint_digest':digest,'target_environment':'restore-synthetic'}
    document=export_current_manifest(**args)
    verified=verify_current_manifest(document,source_environment='fcp-p2-test',current_state=current_privacy_metadata(),**args)
    assert verified['privacy_revision']
    assert all(value not in json.dumps(document) for value in ('@example.test','Synthetic fitness goal','ciphertext','nonce','payload'))
    tampered=deepcopy(document);tampered['claims']['target_environment_id']='another-target'
    with pytest.raises(BackupUnavailable):
        verify_current_manifest(tampered,source_environment='fcp-p2-test',current_state=current_privacy_metadata(),**args)
    section=athlete.get(base+'assessment/',**headers).json()['sections'][0]
    exported=next(row for row in verified['state']['consents'] if row['id']==section['consent']['id'])
    assert datetime.fromisoformat(exported['granted_at'])==datetime.fromisoformat(section['consent']['granted_at'])
    withdrawn=athlete.post(base+'assessment/INITIAL/withdraw-consent/',
        {'consent_id':section['consent']['id'],'expected_revision':section['shared_revision'],'acknowledge_closure':True},
        content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert withdrawn.status_code==200
    with pytest.raises(BackupUnavailable):
        verify_current_manifest(document,source_environment='fcp-p2-test',current_state=current_privacy_metadata(),**args)
    current=export_current_manifest(**args)
    verified=verify_current_manifest(current,source_environment='fcp-p2-test',current_state=current_privacy_metadata(),**args)
    causes={item['cause'] for item in verified['private_access_revocations']}
    assert {'ENGAGEMENT_CLOSURE','CONSENT_WITHDRAWAL'}<=causes


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('loss',['ATHLETE_INACTIVE','COACH_INACTIVE','COACH_ELIGIBILITY_REVOKED','UNDERAGE_DISCOVERED'])
def test_current_manifest_identifies_participation_loss_without_reopening_or_medical_values(loss,demo_operator,storage_environment,manifest_key):
    from apps.assessments.privacy_manifests import export_current_manifest
    from apps.accounts.models import User
    from apps.coaching.models import CoachOffering
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert submitted.status_code==201
    if loss=='UNDERAGE_DISCOVERED':
        payload['initial_assessment']['age_years']=17
        assert athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==403
    else:
        coach_id=coach.get('/api/v1/me/',**coach_headers).json()['id']
        if loss=='COACH_ELIGIBILITY_REVOKED':CoachOffering.objects.filter(coach_profile__user_id=coach_id).update(eligibility='REVOKED')
        else:
            actor_id=athlete.get('/api/v1/me/',**headers).json()['id'] if loss=='ATHLETE_INACTIVE' else coach_id
            User.objects.filter(pk=actor_id).update(is_active=False) # Real eligibility trigger on disposable fixture.
    document=export_current_manifest(checkpoint_id=str(uuid4()),checkpoint_digest='b'*64,target_environment='restore-synthetic')
    losses=[row for row in document['claims']['private_access_revocations'] if row['cause']=='PARTICIPATION_ELIGIBILITY_LOSS']
    assert len(losses)==1 and losses[0]['reason_code']==loss
    assert losses[0]['engagement_id']==submitted.json()['id'] and losses[0]['actor_id']


@pytest.mark.django_db(transaction=True)
def test_manifest_records_superseded_shared_version_without_copying_medical_values(demo_operator,storage_environment,manifest_key):
    from .test_active_sections import active_scenario
    from .test_file_access import share_file
    from apps.assessments.privacy_manifests import export_current_manifest
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    for revision in (0,1):
        saved=athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':f'Synthetic medical version {revision}'}},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IF_MATCH=str(revision),HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert saved.status_code==200
        shared=share_file(athlete,csrf,headers,engagement_id,None,draft_revision=revision+1,shared_revision=revision)
        assert shared.status_code==200
        if revision==0:old=shared.json()['consent']['id']
    document=export_current_manifest(checkpoint_id=str(uuid4()),checkpoint_digest='c'*64,target_environment='restore-synthetic')
    replaced=[row for row in document['claims']['private_access_revocations'] if row['cause']=='SUPERSEDED_ASSESSMENT_VERSION']
    assert len(replaced)==1 and replaced[0]['resource_id']==old and replaced[0]['revision']==1
    assert 'Synthetic medical version' not in json.dumps(document)


@pytest.mark.django_db(transaction=True)
def test_current_manifest_rejects_signed_incomplete_state_and_inconsistent_generation_time(demo_operator,storage_environment,manifest_key):
    import hmac,hashlib
    from apps.assessments.privacy_manifests import export_current_manifest,verify_current_manifest,canonical,manifest_key as load_key
    from apps.assessments.privacy import current_privacy_metadata
    from apps.assessments.backups import BackupUnavailable
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert submitted.status_code==201
    args={'checkpoint_id':str(uuid4()),'checkpoint_digest':'2'*64,'target_environment':'restore-synthetic'}
    document=export_current_manifest(**args)
    changed=deepcopy(document);changed['claims']['generated_at']='2026-01-01T00:00:00+00:00'
    changed['hmac_sha256']=hmac.new(load_key(),canonical(changed['claims']),hashlib.sha256).hexdigest()
    with pytest.raises(BackupUnavailable):verify_current_manifest(changed,source_environment='fcp-p2-test',current_state=current_privacy_metadata(),**args)
    incomplete=deepcopy(document);incomplete['claims']['state']['consents']=[]
    incomplete['hmac_sha256']=hmac.new(load_key(),canonical(incomplete['claims']),hashlib.sha256).hexdigest()
    with pytest.raises(BackupUnavailable):verify_current_manifest(incomplete,source_environment='fcp-p2-test',current_state=current_privacy_metadata(),**args)


@pytest.mark.django_db(transaction=True)
def test_manifest_keeps_exact_field_deletion_scope_and_revocation_without_erased_values(demo_operator,storage_environment,manifest_key):
    from .test_active_sections import active_scenario
    from .test_file_access import share_file
    from apps.assessments.privacy_manifests import export_current_manifest
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    saved=athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':'Synthetic erased medical value','medical_limitations':'Synthetic retained value'}},
        HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert saved.status_code==200
    shared=share_file(athlete,csrf,headers,engagement_id,None);assert shared.status_code==200
    deleted=athlete.delete(base+'SENSITIVE/fields/injuries/',{'expected_revision':shared.json()['current_revision']},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert deleted.status_code==200
    status=athlete.get(deleted.json()['status_url'],**headers).json()['scopes'][0]
    document=export_current_manifest(checkpoint_id=str(uuid4()),checkpoint_digest='d'*64,target_environment='restore-synthetic')
    scope=next(row for row in document['claims']['deletions'] if row['resource_id']==shared.json()['id'])
    assert scope['scope']['field_code']=='injuries' and scope['scope']['revision']==2
    assert datetime.fromisoformat(scope['effective_deletion_at'])==datetime.fromisoformat(status['effective_deletion_at'])
    assert scope['time_basis']=='EXACT'
    assert any(row['cause']=='EXPLICIT_DELETION' for row in document['claims']['private_access_revocations'])
    assert 'Synthetic erased medical value' not in json.dumps(document) and 'Synthetic retained value' not in json.dumps(document)


@pytest.mark.django_db(transaction=True)
def test_manifest_covers_whole_section_and_its_pending_private_file_without_claiming_physical_success(demo_operator,storage_environment,manifest_key):
    from .test_file_access import uploaded_scenario,share_file
    from apps.assessments.object_store import configured_object_store
    from apps.assessments.privacy_manifests import export_current_manifest,verify_current_manifest
    from apps.assessments.privacy import current_privacy_metadata
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        shared=share_file(athlete,csrf,headers,engagement_id,file['id']);assert shared.status_code==200
        deleted=athlete.delete(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/',
            {'current_revision':shared.json()['current_revision']},content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert deleted.status_code==202 and store.get(key) is not None
        args={'checkpoint_id':str(uuid4()),'checkpoint_digest':'e'*64,'target_environment':'restore-synthetic'}
        document=export_current_manifest(**args)
        claims=verify_current_manifest(document,source_environment='fcp-p2-test',current_state=current_privacy_metadata(),**args)
        assert {row['resource_id'] for row in claims['deletions']}>={shared.json()['id'],file['id']}
        metadata=next(row for row in claims['state']['attachments'] if row['id']==file['id'])
        assert metadata['state']=='DELETE_PENDING' and metadata['physical_verified_at'] is None
        assert store.get(key) is not None
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('offset',[-1,0,1])
def test_manifest_observes_response_deadline_even_before_background_materialization(offset,demo_operator,storage_environment,manifest_key,monkeypatch):
    from apps.assessments.privacy_manifests import export_current_manifest
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert submitted.status_code==201
    due=datetime.fromisoformat(submitted.json()['response_due_at'])
    # Only the exporter policy-time seam is controlled. DB/session/storage
    # clocks are unchanged; this is not a naturally elapsed72hour test.
    monkeypatch.setattr('apps.assessments.privacy.database_now',lambda:due+timedelta(microseconds=offset))
    document=export_current_manifest(checkpoint_id=str(uuid4()),checkpoint_digest='f'*64,target_environment='restore-synthetic')
    closed=[r for r in document['claims']['private_access_revocations'] if r['cause']=='ENGAGEMENT_CLOSURE' and r['resource_type']=='engagement']
    assert len(closed)==(0 if offset<0 else 1)
    if offset>=0:
        assert closed[0]['terminal_state']=='RESPONSE_EXPIRED' and closed[0]['reason_code']=='RESPONSE_DEADLINE'
        assert datetime.fromisoformat(closed[0]['effective_at'])==due
    assert athlete.get(f'/api/v1/engagements/{submitted.json()["id"]}/',**headers).json()['effective_state']=='REQUESTED'


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('offset',[-1,0,1])
def test_manifest_observes_retention_cutoff_without_claiming_delayed_cleanup_already_finished(offset,demo_operator,storage_environment,manifest_key,monkeypatch):
    from apps.assessments.privacy_manifests import export_current_manifest
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert submitted.status_code==201
    base=f'/api/v1/engagements/{submitted.json()["id"]}/'
    closed=athlete.post(base+'withdraw/',{'expected_revision':0},content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert closed.status_code==200
    cutoff=datetime.fromisoformat(closed.json()['closed_at'])+timedelta(days=30)
    monkeypatch.setattr('apps.assessments.privacy.database_now',lambda:cutoff+timedelta(microseconds=offset))
    document=export_current_manifest(checkpoint_id=str(uuid4()),checkpoint_digest='1'*64,target_environment='restore-synthetic')
    deletions=document['claims']['deletions']
    assert len(deletions)==(0 if offset<0 else 2)
    for row in deletions:assert datetime.fromisoformat(row['effective_deletion_at'])==cutoff
    assert all(row['deletion_effective_at'] is None for row in document['claims']['state']['sections'])

"""Fail-closed restored API and current-privacy replay at approved seams."""
from uuid import uuid4
import pytest

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration,request_scenario
from .test_uploads import storage_environment


@pytest.mark.django_db(transaction=True)
def test_restored_instance_without_verified_private_readiness_rejects_new_protected_requests(demo_operator,storage_environment,monkeypatch,tmp_path):
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert submitted.status_code==201
    path=f'/api/v1/engagements/{submitted.json()["id"]}/assessment/'
    before=athlete.get(path,**headers);assert before.status_code==200
    monkeypatch.setenv('FCP_RESTORE_TARGET_ID','fcp-p2-restore-'+uuid4().hex)
    monkeypatch.setenv('FCP_RESTORE_CHECKPOINT_DIGEST','a'*64)
    monkeypatch.setenv('FCP_RESTORE_READINESS_FILE',str(tmp_path/'missing-readiness.json'))
    denied=athlete.get(path,**headers)
    assert denied.status_code==503 and denied.json()['code']=='RESTORE_NOT_READY'
    assert 'Synthetic fitness goal' not in denied.content.decode()


@pytest.mark.django_db(transaction=True)
def test_operator_readiness_proof_is_bound_to_instance_checkpoint_and_every_new_request(demo_operator,storage_environment,monkeypatch,tmp_path,settings):
    import json,hmac,hashlib
    from datetime import datetime,timezone
    from apps.assessments.backups import canonical_json
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert submitted.status_code==201
    path=f'/api/v1/engagements/{submitted.json()["id"]}/assessment/'
    target='fcp-p2-restore-'+uuid4().hex;marker=tmp_path/'readiness.json';digest='b'*64
    database=settings.DATABASES['default']['NAME']
    for key,value in {'FCP_RESTORE_TARGET_ID':target,'FCP_RESTORE_CHECKPOINT_DIGEST':digest,
            'FCP_RESTORE_DATABASE':database,'FCP_RESTORE_READINESS_FILE':str(marker)}.items():monkeypatch.setenv(key,value)
    # Synthetic operator-proof fixture tests only the new-request boundary.
    # It is not evidence that current privacy replay/SQL restore occurred.
    claims={'version':1,'target_environment':target,'data_environment':'fcp-p2-test','database':database,
        'checkpoint_id':str(uuid4()),'checkpoint_digest':digest,'privacy_revision':'c'*64,
        'applied_at':datetime.now(timezone.utc).isoformat(),'private_access_ready':True}
    monkeypatch.setenv('FCP_RESTORE_CHECKPOINT_ID',claims['checkpoint_id'])
    def signed():return {'claims':claims,'hmac_sha256':hmac.new(settings.SECRET_KEY.encode(),b'hamghadam-local-restore-ready-v1\0'+canonical_json(claims),hashlib.sha256).hexdigest()}
    marker.write_text(json.dumps(signed()),encoding='utf-8')
    ready=athlete.get(path,**headers);assert ready.status_code==200
    changed=signed();changed['claims']={**claims,'checkpoint_digest':'d'*64};marker.write_text(json.dumps(changed),encoding='utf-8')
    denied=athlete.get(path,**headers);assert denied.status_code==503
    marker.write_text(json.dumps(signed()),encoding='utf-8')
    monkeypatch.setenv('FCP_RESTORE_CHECKPOINT_ID',str(uuid4()))
    denied=athlete.get(path,**headers);assert denied.status_code==503
    monkeypatch.setenv('FCP_RESTORE_CHECKPOINT_ID',claims['checkpoint_id'])
    monkeypatch.setenv('FCP_RESTORE_TARGET_ID','fcp-p2-restore-'+uuid4().hex)
    denied=athlete.get(path,**headers);assert denied.status_code==503
    monkeypatch.setenv('FCP_RESTORE_TARGET_ID',target);marker.unlink()
    denied=athlete.get(path,**headers);assert denied.status_code==503


def test_restore_database_namespace_without_its_required_instance_configuration_is_not_ready(monkeypatch,settings):
    from apps.assessments.restore_readiness import private_restore_ready
    monkeypatch.delenv('FCP_RESTORE_TARGET_ID',raising=False)
    # Pure configuration seam: no connection or test target is selected/opened.
    monkeypatch.setitem(settings.DATABASES['default'],'NAME','fcp_p2_restore_'+uuid4().hex)
    assert private_restore_ready() is False

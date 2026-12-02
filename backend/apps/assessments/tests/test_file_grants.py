"""Signed application grants are identity/version bindings, never authority."""
from uuid import uuid4

import pytest


def test_grant_requires_the_same_current_actor_session_attachment_and_epoch():
    from dataclasses import replace
    from apps.assessments.file_grants import FileGrantContext,issue_file_grant,verify_file_grant
    from apps.engagements.commands import CommandError
    current=FileGrantContext(uuid4(),uuid4(),uuid4(),3,2)
    ticket=issue_file_grant(current)
    verify_file_grant(ticket,current)
    for changed in [replace(current,actor_id=uuid4()),replace(current,session_id=uuid4()),
            replace(current,attachment_id=uuid4()),replace(current,access_epoch=4),replace(current,shared_revision=3)]:
        with pytest.raises(CommandError):verify_file_grant(ticket,changed)
    with pytest.raises(CommandError):verify_file_grant(ticket+'altered',current)


def test_expired_signed_grant_cannot_authorize_a_new_request(monkeypatch):
    from django.core import signing
    from apps.assessments.file_grants import FileGrantContext,issue_file_grant,verify_file_grant,FILE_GRANT_SECONDS
    from apps.engagements.commands import CommandError
    clock=[1000000.0]
    monkeypatch.setattr(signing.time,'time',lambda:clock[0])
    current=FileGrantContext(uuid4(),uuid4(),uuid4(),3,2)
    ticket=issue_file_grant(current);clock[0]+=FILE_GRANT_SECONDS+1
    with pytest.raises(CommandError):verify_file_grant(ticket,current)


from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration


@pytest.mark.django_db(transaction=True)
def test_real_gateway_fixture_rechecks_current_consent_and_closure_for_old_links(demo_operator,assessment_keys):
    import os
    if os.environ.get('FCP_STORAGE_TEST')!='1':pytest.skip('Requires real isolated approved SILO')
    from django.test import override_settings
    from apps.assessments.tests.test_active_sections import active_scenario
    from apps.assessments.models import AssessmentSection
    from apps.assessments.file_grants import FileGrantContext,issue_file_grant
    from apps.assessments.object_store import configured_object_store
    from apps.assessments.encryption import configured_cipher,ContentContext
    from apps.public_auth.models import PublicSession
    import json
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    assert athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':'Synthetic fixture'}},
        HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    shared=athlete.post(base+'SENSITIVE/share/',{'draft_revision':1,'expected_revision':0,'attachment_ids':[],
        'consent':{'confirmed':True,'notice_version':1,'scope':'SENSITIVE'}},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    section=AssessmentSection.objects.get(pk=shared['id']);attachment=uuid4()
    session=PublicSession.objects.get(user_id=coach.get('/api/v1/me/',**coach_headers).json()['id'],revoked_at__isnull=True)
    ticket=issue_file_grant(FileGrantContext(session.user_id,session.pk,attachment,section.access_epoch,section.shared_revision))
    store=configured_object_store({**os.environ,'FCP_DATA_ENVIRONMENT_ID':'fcp-p2-test'})
    key=store.object_key(engagement_id,attachment)
    cipher=configured_cipher();context=ContentContext(section.engagement_id,section.pk,'SENSITIVE',1,attachment)
    encrypted=json.dumps(cipher.encrypt_file(b'synthetic fixture content',context=context)).encode()
    store.put(key,encrypted)
    route=f'/api/v1/test-only-gateway/{engagement_id}/{attachment}/?grant={ticket}'
    try:
        with override_settings(ROOT_URLCONF='apps.assessments.tests.file_gateway_fixture'):
            opened=coach.get(route,**coach_headers)
            assert opened.status_code==200 and opened.content==encrypted
            assert opened['Cache-Control']=='no-store, private'
            assert athlete.get(route,**headers).status_code==403
            withdrawn=athlete.post(base+'SENSITIVE/withdraw-consent/',{'consent_id':shared['consent']['id'],'expected_revision':1},
                HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
            assert withdrawn.status_code==200
            assert coach.get(route,HTTP_RANGE='bytes=0-8',**coach_headers).status_code==403
            closed=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
                HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
            assert closed.status_code==200
            assert coach.get(route,**coach_headers).status_code==403
    finally:assert store.remove_all_versions(key)

"""Actual owner deletion, durable worker and private storage boundaries."""
import os
from uuid import uuid4
import pytest

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration
from .test_uploads import storage_environment
from .test_file_access import uploaded_scenario,access_grant,share_file

pytestmark=pytest.mark.skipif(os.environ.get('FCP_STORAGE_TEST')!='1',reason='Requires real isolated approved SILO')


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('accepted',[False,True])
def test_initial_optional_fields_remain_fixed_before_activation_but_acknowledged_whole_deletion_closes(accepted,demo_operator,assessment_keys):
    from apps.engagements.tests.test_requests import request_scenario
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    payload['initial_assessment'].update(gender='Synthetic optional gender',dietary_preferences='Synthetic preference',food_budget_toman=500000)
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert submitted.status_code==201
    engagement_id=submitted.json()['id'];base=f'/api/v1/engagements/{engagement_id}/'
    if accepted:
        coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
        assert coach.post(base+'accept/',{'expected_revision':0},content_type='application/json',
            HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code==200
    initial=athlete.get(base+'assessment/',**headers).json()['sections'][0]
    before=athlete.get(base,**headers).json()
    for field in ('gender','dietary_preferences','food_budget_toman'):
        denied=athlete.delete(base+f'assessment/INITIAL/fields/{field}/',{'expected_revision':initial['current_revision']},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert denied.status_code==409 and denied.json()['code']=='INITIAL_ASSESSMENT_FIXED'
    assert athlete.get(base+'assessment/',**headers).json()['sections'][0]==initial
    after=athlete.get(base,**headers).json()
    assert after['revision']==before['revision'] and after['effective_state']==before['effective_state']
    if before['financial'] is None:assert after['financial'] is None
    else:assert {key:value for key,value in after['financial'].items() if key!='server_now'}=={key:value for key,value in before['financial'].items() if key!='server_now'}
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    denied=athlete.delete(base+'assessment/INITIAL/',{'current_revision':initial['current_revision']},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert denied.status_code==400
    deleted=athlete.delete(base+'assessment/INITIAL/',{'current_revision':initial['current_revision'],'acknowledge_closure':True},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert deleted.status_code==202 and deleted.json()['engagement']['effective_state']=='CANCELLED'
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0


@pytest.mark.django_db(transaction=True)
def test_closed_owner_can_erase_initial_optional_fields_without_changing_closed_commercial_history(demo_operator,assessment_keys):
    from apps.engagements.tests.test_requests import request_scenario
    athlete,csrf,headers,coach,coach_headers,payload=request_scenario()
    payload['initial_assessment'].update(gender='Synthetic optional gender',dietary_preferences='Synthetic preference',food_budget_toman=500000)
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    submitted=athlete.post('/api/v1/athlete/engagements/',payload,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert submitted.status_code==201
    base=f'/api/v1/engagements/{submitted.json()["id"]}/'
    closed=athlete.post(base+'withdraw/',{'expected_revision':0},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert closed.status_code==200
    for field in ('gender','dietary_preferences','food_budget_toman'):
        section=athlete.get(base+'assessment/',**headers).json()['sections'][0]
        result=athlete.delete(base+f'assessment/INITIAL/fields/{field}/',{'expected_revision':section['current_revision']},
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        assert result.status_code==200
    current=athlete.get(base+'assessment/',**headers).json()['sections'][0]
    assert current['draft_payload']=={key:value for key,value in payload['initial_assessment'].items()
        if key not in ('gender','dietary_preferences','food_budget_toman')}
    detail=athlete.get(base,**headers).json()
    assert detail['effective_state']=='CANCELLED' and detail['revision']==closed.json()['revision']
    assert detail['commercial_terms']==closed.json()['commercial_terms'] and detail['financial'] is None
    assert coach.get(base+'assessment/',**coach_headers).status_code==403


@pytest.mark.django_db(transaction=True)
def test_optional_section_deletion_denies_immediately_and_worker_verifies_actual_absence_without_closing(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        base=f'/api/v1/engagements/{engagement_id}/'
        section=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='SENSITIVE')
        link=access_grant(athlete,csrf,headers,file['id']).json()['download_url']
        command=str(uuid4())
        def remove():
            return athlete.delete(base+'assessment/SENSITIVE/',{'current_revision':section['current_revision']},
                content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=command,**headers)
        result=remove();assert result.status_code==202
        assert result.json()['deletion_status']=='PENDING'
        denied=athlete.get(link,**headers);assert denied.status_code==403
        assert all(s['kind']!='SENSITIVE' for s in athlete.get(base+'assessment/',**headers).json()['sections'])
        status=athlete.get(result.json()['status_url'],**headers);assert status.status_code==200
        assert any(scope['status']=='PENDING' for scope in status.json()['scopes'])
        with singleton_worker() as worker:process_due_work(worker,max_items=20)
        status=athlete.get(result.json()['status_url'],**headers);assert status.status_code==200
        assert all(scope['status']=='VERIFIED' for scope in status.json()['scopes'])
        assert store.get(key) is None and list(store.list_keys(engagement_id))==[]
        assert remove().status_code==200
        detail=athlete.get(base,**headers).json()
        assert detail['effective_state']=='ACTIVE' and detail['financial']['held_irr']=='1000000'
        assert detail['financial']['refund_due_irr']=='0'
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('offset_microseconds',[-1,0,1])
def test_owner_access_and_cleanup_immediately_before_exactly_at_and_after_retention_cutoff(offset_microseconds,demo_operator,storage_environment,monkeypatch):
    from datetime import timedelta
    from django.core.management import call_command
    from apps.assessments.object_store import configured_object_store
    from apps.assessments.models import AssessmentSection
    from apps.engagements.models import Engagement
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        closed_retention_fixture(engagement_id)
        cutoff=Engagement.objects.get(pk=engagement_id).closed_at+timedelta(days=30)
        observed=cutoff+timedelta(microseconds=offset_microseconds)
        # Only the application policy clock seam is controlled. Actual database,
        # constraints, session/JWT clock and storage remain real and isolated.
        for module in ['services','files','deletion']:
            monkeypatch.setattr('apps.assessments.'+module+'.database_now',lambda:observed)
        base=f'/api/v1/engagements/{engagement_id}/'
        read=athlete.get(base+'assessment/',**headers)
        grant=access_grant(athlete,csrf,headers,file['id'])
        expected=200 if offset_microseconds<0 else 410
        assert read.status_code==expected and grant.status_code==expected
        call_command('run_phase2_work',once=True,max_items=20)
        sections=AssessmentSection.objects.filter(engagement_id=engagement_id)
        if offset_microseconds<0:
            assert all(section.deletion_effective_at is None for section in sections)
            assert store.get(key) is not None
        else:
            assert all(section.deletion_effective_at==cutoff for section in sections)
            assert store.get(key) is None
        assert athlete.get(base,**headers).status_code==200
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_failed_cleanup_remains_pending_and_a_new_worker_invocation_confirms_real_absence(demo_operator,storage_environment,monkeypatch):
    import time
    from django.core.management import call_command
    from apps.assessments.object_store import configured_object_store,PrivateObjectStore,PrivateStorageUnavailable
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        base=f'/api/v1/engagements/{engagement_id}/'
        section=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='SENSITIVE')
        result=athlete.delete(base+'assessment/SENSITIVE/',{'current_revision':section['current_revision']},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert result.status_code==202
        original=PrivateObjectStore.remove_all_versions
        def unavailable(self,object_key):
            assert self.get(object_key) is not None  # Actual storage still has ciphertext.
            raise PrivateStorageUnavailable()
        with monkeypatch.context() as patch:
            patch.setattr(PrivateObjectStore,'remove_all_versions',unavailable)
            call_command('run_phase2_work',once=True,max_items=20)
        pending=athlete.get(result.json()['status_url'],**headers).json()
        assert pending['scopes'][0]['status']=='PENDING' and pending['scopes'][0]['physical_verified_at'] is None
        assert store.get(key) is not None
        assert all(s['kind']!='SENSITIVE' for s in athlete.get(base+'assessment/',**headers).json()['sections'])
        time.sleep(2.1)  # Real finite retry deadline; do not manipulate policy clocks or Redis.
        call_command('run_phase2_work',once=True,max_items=20)
        complete=athlete.get(result.json()['status_url'],**headers).json()
        assert complete['scopes'][0]['status']=='VERIFIED' and complete['scopes'][0]['physical_verified_at']
        assert store.get(key) is None
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_essential_deletion_requires_consequence_ack_and_closes_with_full_pending_refund(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        base=f'/api/v1/engagements/{engagement_id}/'
        initial=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='INITIAL')
        args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
        denied=athlete.delete(base+'assessment/INITIAL/',{'current_revision':initial['current_revision']},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        assert denied.status_code==400
        assert athlete.get(base,**headers).json()['effective_state']=='ACTIVE'
        command=str(uuid4());body={'current_revision':initial['current_revision'],'acknowledge_closure':True}
        result=athlete.delete(base+'assessment/INITIAL/',body,HTTP_IDEMPOTENCY_KEY=command,**args)
        assert result.status_code==202 and result.json()['engagement']['effective_state']=='CANCELLED'
        financial=result.json()['engagement']['financial']
        assert financial['held_irr']=='0' and financial['refund_due_irr']=='1000000' and financial['refund_status']=='PENDING'
        assert coach.get(base+'assessment/',**coach_headers).status_code==403
        assert all(s['kind']!='INITIAL' for s in athlete.get(base+'assessment/',**headers).json()['sections'])
        replay=athlete.delete(base+'assessment/INITIAL/',body,HTTP_IDEMPOTENCY_KEY=command,**args)
        assert replay.status_code==202 and replay.json()['scope']==result.json()['scope']
    finally:assert store.remove_all_versions(key)


def closed_retention_fixture(engagement_id):
    """Age only this disposable test history, never host clocks/live data."""
    from django.db import connection,transaction
    from apps.engagements.tests.test_active_closure import age_synthetic_active_term
    from apps.engagements.services import materialize_expiration
    assert connection.settings_dict['NAME']=='test_fcp_identity'
    age_synthetic_active_term(engagement_id)
    with transaction.atomic(),connection.cursor() as cursor:
        cursor.execute('ALTER TABLE engagements_engagement DISABLE TRIGGER engagement_guard')
        cursor.execute('ALTER TABLE engagements_engagement DISABLE TRIGGER engagement_history_guard')
        cursor.execute("UPDATE engagements_engagement SET requested_at=requested_at-interval '30 days',response_due_at=response_due_at-interval '30 days',accepted_at=accepted_at-interval '30 days',payment_due_at=payment_due_at-interval '30 days',activated_at=activated_at-interval '30 days',ends_at=ends_at-interval '30 days' WHERE id=%s",[engagement_id])
        cursor.execute('SET CONSTRAINTS ALL IMMEDIATE')
        cursor.execute('ALTER TABLE engagements_engagement ENABLE TRIGGER engagement_history_guard')
        cursor.execute('ALTER TABLE engagements_engagement ENABLE TRIGGER engagement_guard')
    assert materialize_expiration(engagement_id)


@pytest.mark.django_db(transaction=True)
def test_due_retention_worker_erases_assessments_and_actual_objects_using_effective_cutoff(demo_operator,storage_environment):
    from datetime import timedelta
    from apps.assessments.models import AssessmentSection
    from apps.assessments.object_store import configured_object_store
    from apps.engagements.models import Engagement
    from apps.engagements.work import singleton_worker,process_due_work
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        closed_retention_fixture(engagement_id)
        before=athlete.get(f'/api/v1/engagements/{engagement_id}/assessment/',**headers)
        assert before.status_code==410
        with singleton_worker() as worker:process_due_work(worker,max_items=30)
        engagement=Engagement.objects.get(pk=engagement_id);cutoff=engagement.closed_at+timedelta(days=30)
        sections=AssessmentSection.objects.filter(engagement_id=engagement_id)
        assert all(s.deletion_effective_at==cutoff and s.draft_payload is None and s.shared_payload is None for s in sections)
        assert store.get(key) is None and list(store.list_keys(engagement_id))==[]
        status=athlete.get(f'/api/v1/engagements/{engagement_id}/deletion-status/',**headers)
        assert status.status_code==200 and len(status.json()['scopes'])==2
        assert all(scope['status']=='VERIFIED' for scope in status.json()['scopes'])
        assert athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).status_code==200
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_retention_preserves_an_existing_file_deletion_marker_while_recording_the_earlier_section_cutoff(demo_operator,storage_environment,monkeypatch):
    from datetime import timedelta
    from apps.assessments.models import Attachment,AssessmentSection
    from apps.assessments.object_store import configured_object_store,PrivateObjectStore,PrivateStorageUnavailable
    from apps.engagements.models import Engagement
    from django.core.management import call_command
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        with monkeypatch.context() as outage:
            def unavailable(*args):raise PrivateStorageUnavailable()
            outage.setattr(PrivateObjectStore,'remove_all_versions',unavailable)
            deleted=athlete.delete(f'/api/v1/assessment-files/{file["id"]}/',{'expected_revision':file['revision']},
                content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
            assert deleted.status_code==202
        marker=Attachment.objects.get(pk=file['id']).deleted_at
        # Disposable aged history models an earlier effective retention cutoff
        # than an already recorded cleanup marker. Neither marker may be moved
        # later, nor may cleanup fail by rewriting immutable file history.
        closed_retention_fixture(engagement_id)
        cutoff=Engagement.objects.get(pk=engagement_id).closed_at+timedelta(days=30)
        assert cutoff<marker
        call_command('run_phase2_work',once=True,max_items=30)
        current=Attachment.objects.get(pk=file['id'])
        assert current.state=='DELETED' and current.deleted_at==marker
        assert AssessmentSection.objects.get(pk=current.section_id).deletion_effective_at==cutoff
        assert store.get(key) is None
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_active_optional_field_deletion_preserves_other_draft_values_and_requires_fresh_consent(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        base=f'/api/v1/engagements/{engagement_id}/'
        args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
        saved=athlete.put(base+'assessment/SENSITIVE/draft/',{'schema_version':1,
            'payload':{'injuries':'Synthetic optional value to erase','medical_limitations':'Synthetic retained value'}},
            HTTP_IF_MATCH='1',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert saved.status_code==200
        shared=share_file(athlete,csrf,headers,engagement_id,file['id'],draft_revision=2);assert shared.status_code==200
        coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
        old=access_grant(coach,coach_csrf,coach_headers,file['id']).json()['download_url']
        command=str(uuid4());body={'expected_revision':shared.json()['current_revision']}
        def remove():return athlete.delete(base+'assessment/SENSITIVE/fields/injuries/',body,HTTP_IDEMPOTENCY_KEY=command,**args)
        result=remove();assert result.status_code==200 and result.json()['deletion_status']=='VERIFIED'
        from datetime import datetime
        scope=next(scope for scope in athlete.get(result.json()['status_url'],**headers).json()['scopes'] if scope['field_code']=='injuries')
        assert datetime.fromisoformat(scope['physical_verified_at'])>=datetime.fromisoformat(scope['requested_at'])
        current=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='SENSITIVE')
        assert current['payload']=={} and current['draft_payload']=={'medical_limitations':'Synthetic retained value'}
        assert current['consent']['revoked_at']
        assert all(s['kind']!='SENSITIVE' for s in coach.get(base+'assessment/',**coach_headers).json()['sections'])
        denied=coach.get(old,**coach_headers);assert denied.status_code==403
        assert athlete.get(base,**headers).json()['effective_state']=='ACTIVE'
        reshared=share_file(athlete,csrf,headers,engagement_id,file['id'],draft_revision=current['draft_revision'],shared_revision=1)
        assert reshared.status_code==200
        fresh=next(s for s in coach.get(base+'assessment/',**coach_headers).json()['sections'] if s['kind']=='SENSITIVE')
        assert fresh['payload']=={'medical_limitations':'Synthetic retained value'}
        assert remove().status_code==200
        assert next(s for s in coach.get(base+'assessment/',**coach_headers).json()['sections'] if s['kind']=='SENSITIVE')['payload']==fresh['payload']
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_active_initial_optional_field_erasure_keeps_service_and_essential_values(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        base=f'/api/v1/engagements/{engagement_id}/assessment/'
        initial=next(s for s in athlete.get(base,**headers).json()['sections'] if s['kind']=='INITIAL')
        core=initial['payload'];payload={**core,'gender':'Synthetic optional gender'}
        args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
        saved=athlete.put(base+'INITIAL/draft/',{'schema_version':1,'payload':payload},
            HTTP_IF_MATCH=str(initial['draft_revision']),HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert saved.status_code==200
        shared=athlete.post(base+'INITIAL/share/',{'draft_revision':saved.json()['draft_revision'],
            'expected_revision':initial['shared_revision'],'attachment_ids':[],
            'consent':{'confirmed':True,'notice_version':1,'scope':'INITIAL'}},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        assert shared.status_code==200
        result=athlete.delete(base+'INITIAL/fields/gender/',{'expected_revision':shared.json()['current_revision']},
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert result.status_code==200
        current=next(s for s in athlete.get(base,**headers).json()['sections'] if s['kind']=='INITIAL')
        assert current['draft_payload']==core and current['payload']=={}
        detail=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
        assert detail['effective_state']=='ACTIVE' and detail['financial']['held_irr']=='1000000'
        assert all(s['kind']!='INITIAL' for s in coach.get(base,**coach_headers).json()['sections'])
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_deletion_enforces_owner_role_csrf_current_revision_and_optional_field_boundary(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    from apps.coaching.tests.test_profiles import coach_browser
    from tests.test_security import gateway_client
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        base=f'/api/v1/engagements/{engagement_id}/'
        section=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='SENSITIVE')
        args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        stale=athlete.delete(base+'assessment/SENSITIVE/',{'current_revision':'0:0:0'},**args);assert stale.status_code==409
        denied=athlete.delete(base+'assessment/SENSITIVE/',{'current_revision':section['current_revision']},
            content_type='application/json',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert denied.status_code==403
        coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
        denied=coach.delete(base+'assessment/SENSITIVE/',{'current_revision':section['current_revision']},
            content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers);assert denied.status_code==403
        other,other_csrf,other_headers,_=coach_browser()
        denied=other.get(base+'deletion-status/',**other_headers);assert denied.status_code==403
        anonymous=gateway_client().get(base+'deletion-status/');assert anonymous.status_code==401
        initial=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='INITIAL')
        required=athlete.delete(base+'assessment/INITIAL/fields/age_years/',{'expected_revision':initial['current_revision']},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert required.status_code==400
        coach_initial=next(s for s in coach.get(base+'assessment/',**coach_headers).json()['sections'] if s['kind']=='INITIAL')
        assert not {'current_revision','draft_revision','draft_payload'}&set(coach_initial)
        assert store.get(key) is not None
        assert athlete.get(base+'deletion-status/',**headers).json()['scopes']==[]
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_explicit_owner_deletion_can_materialize_an_ended_term_without_stale_retry_loop(demo_operator,storage_environment):
    from apps.engagements.tests.test_active_closure import age_synthetic_active_term
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        age_synthetic_active_term(engagement_id)
        base=f'/api/v1/engagements/{engagement_id}/'
        section=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='SENSITIVE')
        result=athlete.delete(base+'assessment/SENSITIVE/',{'current_revision':section['current_revision']},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert result.status_code==202 and result.json()['engagement']['effective_state']=='UNFULFILLED'
        assert result.json()['engagement']['financial']['refund_due_irr']=='1000000'
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_draft_only_field_erasure_exports_exact_immutable_effective_time_for_backup_deadline(demo_operator,storage_environment):
    from datetime import datetime,timedelta
    from django.db import transaction,IntegrityError
    from apps.engagements.models import WorkItem
    from apps.engagements.commands import database_now
    from apps.assessments.privacy import current_privacy_metadata
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        base=f'/api/v1/engagements/{engagement_id}/assessment/'
        args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
        saved=athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':'Synthetic draft-only erased value'}},
            HTTP_IF_MATCH='1',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        assert saved.status_code==200 and saved.json()['consent'] is None
        before=database_now()
        deleted=athlete.delete(base+'SENSITIVE/fields/injuries/',{'expected_revision':saved.json()['current_revision']},
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args);assert deleted.status_code==200
        after=database_now();work=WorkItem.objects.get(pk=deleted.json()['scope'])
        effective=datetime.fromisoformat(work.scope['effective_deletion_at'])
        assert before<=effective<=after and work.scope['time_basis']=='EXACT'
        exported=next(item for item in current_privacy_metadata()['deletion_work'] if item['id']==str(work.pk))
        assert exported['scope']['effective_deletion_at']==work.scope['effective_deletion_at']
        delayed={**work.scope,'effective_deletion_at':(effective+timedelta(days=1)).isoformat()}
        with pytest.raises(IntegrityError),transaction.atomic():WorkItem.objects.filter(pk=work.pk).update(scope=delayed)
        with pytest.raises(IntegrityError),transaction.atomic():WorkItem.objects.filter(pk=work.pk).delete()
        work.refresh_from_db();assert work.scope['effective_deletion_at']==exported['scope']['effective_deletion_at']
    finally:assert store.remove_all_versions(key)

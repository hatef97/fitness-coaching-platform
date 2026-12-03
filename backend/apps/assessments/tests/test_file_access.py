"""Current authorization through the real API, PostgreSQL and private SILO."""
import os
from uuid import uuid4

from django.core.files.uploadedfile import SimpleUploadedFile
import pytest

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration
from .test_uploads import upload_scenario,png,storage_environment

pytestmark=pytest.mark.skipif(os.environ.get('FCP_STORAGE_TEST')!='1',reason='Requires real isolated approved SILO')


def uploaded_scenario(content=None,media_type='image/png'):
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    result=athlete.post(f'/api/v1/engagements/{engagement_id}/assessment-files/',
        {'draft_revision':'1','media_type':media_type,'file':SimpleUploadedFile('synthetic.png',png() if content is None else content,content_type=media_type)},
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert result.status_code==201
    return athlete,csrf,headers,coach,coach_headers,engagement_id,result.json()


def access_grant(client,csrf,headers,file_id):
    return client.post(f'/api/v1/assessment-files/{file_id}/access-grant/',{},content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,**headers)


@pytest.mark.django_db(transaction=True)
def test_owner_private_download_requires_session_and_current_grant_and_deletion_revokes_old_link(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    from tests.test_security import gateway_client
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        grant=access_grant(athlete,csrf,headers,file['id']);assert grant.status_code==200
        link=grant.json()['download_url'];assert link.startswith('/api/v1/assessment-files/') and 'grant=' in link
        assert 'silo' not in link and '9000' not in link
        response=athlete.get(link,**headers);assert response.status_code==200
        assert response.content.startswith(b'\x89PNG\r\n\x1a\n')
        assert 'no-store' in response['Cache-Control'] and response['X-Content-Type-Options']=='nosniff'
        assert response['Content-Disposition'].startswith('attachment;')
        anonymous=gateway_client().get(link);assert anonymous.status_code==401
        assert coach.get(link,**coach_headers).status_code==403
        assert athlete.get(link.replace('grant=','grant=invalid'),**headers).status_code==403
        assert access_grant(athlete,'invalid',headers,file['id']).status_code==403
        deleted=athlete.delete(f"/api/v1/assessment-files/{file['id']}/",{'expected_revision':file['revision']},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert deleted.status_code==200
        assert athlete.get(link,**headers).status_code in (403,410)
        assert athlete.get(link,HTTP_RANGE='bytes=0-1',**headers).status_code in (403,410)
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('outcome',['CANCEL','EXPIRE','COACH_REVOKED','ATHLETE_INACTIVE','COACH_INACTIVE','UNDERAGE','ESSENTIAL_WITHDRAWAL'])
def test_all_terminal_outcomes_revoke_existing_links_without_erasing_owner_retention(outcome,demo_operator,storage_environment):
    from django.core.management import call_command
    from apps.accounts.models import User
    from apps.engagements.tests.test_active_closure import age_synthetic_active_term
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    try:
        shared=share_file(athlete,csrf,headers,engagement_id,file['id']);assert shared.status_code==200
        old_owner=access_grant(athlete,csrf,headers,file['id']).json()['download_url']
        old_coach=access_grant(coach,coach_csrf,coach_headers,file['id']).json()['download_url']
        base=f'/api/v1/engagements/{engagement_id}/'
        if outcome=='EXPIRE':age_synthetic_active_term(engagement_id)
        elif outcome=='COACH_REVOKED':
            user_id=coach.get('/api/v1/me/',**coach_headers).json()['id']
            call_command('provision_phase2_demo_coach',user_id=user_id,operator_id='synthetic-operator',confirm_synthetic=True,revoke=True)
        elif outcome in ('ATHLETE_INACTIVE','COACH_INACTIVE'):
            client,auth=(athlete,headers) if outcome=='ATHLETE_INACTIVE' else (coach,coach_headers)
            user_id=client.get('/api/v1/me/',**auth).json()['id']
            User.objects.filter(pk=user_id).update(is_active=False)
            User.objects.filter(pk=user_id).update(is_active=True)
        elif outcome=='UNDERAGE':
            initial=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='INITIAL')
            payload={**initial['payload'],'age_years':17}
            rejected=athlete.put(base+'assessment/INITIAL/draft/',{'schema_version':1,'payload':payload},
                content_type='application/json',HTTP_IF_MATCH=str(initial['draft_revision']),
                HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
            assert rejected.status_code==403
        elif outcome=='ESSENTIAL_WITHDRAWAL':
            initial=next(s for s in athlete.get(base+'assessment/',**headers).json()['sections'] if s['kind']=='INITIAL')
            result=athlete.post(base+'assessment/INITIAL/withdraw-consent/',
                {'consent_id':initial['consent']['id'],'expected_revision':initial['shared_revision'],'acknowledge_closure':True},
                content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
            assert result.status_code==200
        else:
            revision=athlete.get(base,**headers).json()['revision']
            result=athlete.post(base+'cancel/',{'expected_revision':revision,'reason_code':'USER_REASON'},
                content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert result.status_code==200
        owner_denied=athlete.get(old_owner,**headers);assert owner_denied.status_code in (401,403)
        coach_denied=coach.get(old_coach,HTTP_RANGE='bytes=0-15',**coach_headers);assert coach_denied.status_code in (401,403)
        listing=coach.get(base+'assessment-files/',**coach_headers);assert listing.status_code==403
        # Reactivation did not reopen anything; current owner can still request
        # a NEW authenticated link within retention, independent of participation.
        fresh=access_grant(athlete,csrf,headers,file['id']);assert fresh.status_code==200
        downloaded=athlete.get(fresh.json()['download_url'],**headers);assert downloaded.status_code==200
    finally:assert store.remove_all_versions(key)


def share_file(athlete,csrf,headers,engagement_id,file_id,*,draft_revision=1,shared_revision=0):
    return athlete.post(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/share/',
        {'draft_revision':draft_revision,'expected_revision':shared_revision,'attachment_ids':[file_id] if file_id else [],
            'consent':{'confirmed':True,'notice_version':1,'scope':'SENSITIVE'}},
        content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)


@pytest.mark.django_db(transaction=True)
def test_coach_sees_only_explicitly_shared_files_and_withdrawal_and_supersession_revoke_old_links(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/'
    try:
        before=coach.get(route,**coach_headers);assert before.status_code==200
        assert before.json()['items']==[] and before.json()['quota']['retained_count']==0
        shared=share_file(athlete,csrf,headers,engagement_id,file['id']);assert shared.status_code==200
        assert [item['id'] for item in shared.json()['attachments']]==[file['id']]
        listing=coach.get(route,**coach_headers);assert listing.status_code==200
        assert [item['id'] for item in listing.json()['items']]==[file['id']]
        grant=access_grant(coach,coach_csrf,coach_headers,file['id']);assert grant.status_code==200
        link=grant.json()['download_url'];authorized_response=coach.get(link,**coach_headers);assert authorized_response.status_code==200
        withdrawn=athlete.post(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/withdraw-consent/',
            {'consent_id':shared.json()['consent']['id'],'expected_revision':1},content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert withdrawn.status_code==200 and withdrawn.json()['engagement']['effective_state']=='ACTIVE'
        assert coach.get(link,**coach_headers).status_code==403
        # CP2-01 permits an already authorized response/copy to finish. It does
        # not promise remote erasure of bytes already returned to the recipient.
        assert authorized_response.content.startswith(b'\x89PNG\r\n\x1a\n')
        assert coach.get(route,**coach_headers).json()['items']==[]
        assert access_grant(athlete,csrf,headers,file['id']).status_code==200
        saved=athlete.put(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/draft/',
            {'schema_version':1,'payload':{}},content_type='application/json',HTTP_IF_MATCH='1',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert saved.status_code==200
        reshared=share_file(athlete,csrf,headers,engagement_id,file['id'],draft_revision=2,shared_revision=1)
        assert reshared.status_code==200
        fresh=access_grant(coach,coach_csrf,coach_headers,file['id']);assert fresh.status_code==200
        assert coach.get(fresh.json()['download_url'],**coach_headers).status_code==200
        assert coach.get(link,**coach_headers).status_code==403
        saved=athlete.put(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/draft/',
            {'schema_version':1,'payload':{}},content_type='application/json',HTTP_IF_MATCH='2',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert saved.status_code==200
        replaced=share_file(athlete,csrf,headers,engagement_id,None,draft_revision=3,shared_revision=2)
        assert replaced.status_code==200
        assert coach.get(fresh.json()['download_url'],**coach_headers).status_code==403
        assert coach.get(route,**coach_headers).json()['items']==[]
        assert access_grant(athlete,csrf,headers,file['id']).status_code==403
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_closure_during_real_storage_get_is_rechecked_before_new_response(demo_operator,storage_environment,monkeypatch):
    from django.db import connection
    from apps.assessments.object_store import configured_object_store,PrivateObjectStore
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    try:
        assert share_file(athlete,csrf,headers,engagement_id,file['id']).status_code==200
        grant=access_grant(coach,coach_csrf,coach_headers,file['id']).json()['download_url']
        original_get=PrivateObjectStore.get;closed=False
        def actual_get_then_close(self,object_key):
            nonlocal closed
            assert not connection.in_atomic_block
            content=original_get(self,object_key)
            if not closed:
                closed=True;base=f'/api/v1/engagements/{engagement_id}/'
                revision=athlete.get(base,**headers).json()['revision']
                result=athlete.post(base+'cancel/',{'expected_revision':revision,'reason_code':'USER_REASON'},
                    content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
                assert result.status_code==200
            return content
        monkeypatch.setattr(PrivateObjectStore,'get',actual_get_then_close)
        denied=coach.get(grant,**coach_headers);assert denied.status_code==403
        again=coach.get(grant,**coach_headers);assert again.status_code==403
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_file_grants_bind_actor_session_resource_expiry_and_actual_ciphertext(demo_operator,storage_environment,monkeypatch):
    from apps.assessments.object_store import configured_object_store
    from apps.coaching.tests.test_profiles import coach_browser
    from apps.accounts.models import User
    from apps.public_auth.sessions import create_session
    from apps.security_audit.models import Event
    import time
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        link=access_grant(athlete,csrf,headers,file['id']).json()['download_url']
        unrelated,other_csrf,other_headers,_=coach_browser()
        denied=unrelated.get(link,**other_headers);assert denied.status_code==404
        denied=access_grant(unrelated,other_csrf,other_headers,file['id']);assert denied.status_code==404
        denied=athlete.get(link.replace(file['id'],str(uuid4())),**headers);assert denied.status_code==404
        original_time=time.time
        with monkeypatch.context() as patch:
            patch.setattr('django.core.signing.time.time',lambda:original_time()-61)
            old=access_grant(athlete,csrf,headers,file['id']).json()['download_url']
        expired=athlete.get(old,**headers);assert expired.status_code==403
        user=User.objects.get(pk=athlete.get('/api/v1/me/',**headers).json()['id'])
        issued=create_session(user);new_headers={'HTTP_AUTHORIZATION':'Bearer '+issued.access_token}
        denied=athlete.get(link,**new_headers);assert denied.status_code==403
        fresh=access_grant(athlete,csrf,new_headers,file['id']);assert fresh.status_code==200
        downloaded=athlete.get(fresh.json()['download_url'],**new_headers);assert downloaded.status_code==200
        ciphertext=store.get(key);store.put(key,b'corrupted synthetic stored bytes')
        try:
            unavailable=athlete.get(fresh.json()['download_url'],**new_headers);assert unavailable.status_code==503
        finally:store.put(key,ciphertext)
        events=list(Event.objects.filter(action='P2_FILE_ACCESSED',resource_reference=file['id']).values('metadata','reason'))
        assert events and all(set(item['metadata'])<={'revision','section_id','file_id'} for item in events)
        assert all('grant=' not in str(item) and 'synthetic.png' not in str(item) for item in events)
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('media_type',['image/jpeg','application/pdf'])
def test_other_formats_download_with_safe_generated_names_including_exact_maximum_pdf(media_type,demo_operator,storage_environment):
    from io import BytesIO
    from PIL import Image
    from .test_media import exact_static_pdf
    from apps.assessments.object_store import configured_object_store
    if media_type=='application/pdf':raw=exact_static_pdf(10*1024*1024)
    else:
        output=BytesIO();Image.new('RGB',(16,16),(40,120,80)).save(output,format='JPEG');raw=output.getvalue()
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario(raw,media_type)
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        link=access_grant(athlete,csrf,headers,file['id']).json()['download_url']
        response=athlete.get(link,HTTP_ACCEPT='*/*',**headers);assert response.status_code==200
        assert response['Content-Type']==media_type and response['Content-Disposition'].startswith('attachment;')
        assert 'sandbox' in response['Content-Security-Policy'] and response['Referrer-Policy']=='no-referrer'
        assert 'synthetic.png' not in response['Content-Disposition'] and len(response.content)==file['size_bytes']
        if media_type=='application/pdf':assert len(response.content)==10485760 and response.content.startswith(b'%PDF-')
        else:assert response.content.startswith(b'\xff\xd8\xff')
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_unavailable_or_duplicate_attachment_selection_cannot_create_consent(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id'])
    try:
        missing=share_file(athlete,csrf,headers,engagement_id,str(uuid4()));assert missing.status_code==400
        duplicate=athlete.post(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/share/',
            {'draft_revision':1,'expected_revision':0,'attachment_ids':[file['id'],file['id']],
                'consent':{'confirmed':True,'notice_version':1,'scope':'SENSITIVE'}},content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers);assert duplicate.status_code==400
        before=coach.get(f'/api/v1/engagements/{engagement_id}/assessment-files/',**coach_headers)
        assert before.status_code==200 and before.json()['items']==[]
        shared=share_file(athlete,csrf,headers,engagement_id,file['id']);assert shared.status_code==200
        assert shared.json()['shared_revision']==1
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_file_request_waiting_for_business_gate_does_not_reserve_session_row(demo_operator,storage_environment):
    """Real concurrent request/SQL lock boundary, added after TP5 review fix."""
    from concurrent.futures import ThreadPoolExecutor
    from queue import Queue
    import time
    from django.db import connection,transaction,OperationalError
    from tests.test_security import gateway_client
    from apps.public_auth.models import PublicSession
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id,file=uploaded_scenario()
    store=configured_object_store();key=store.object_key(engagement_id,file['id']);pool=ThreadPoolExecutor(max_workers=1)
    try:
        link=access_grant(athlete,csrf,headers,file['id']).json()['download_url']
        user_id=athlete.get('/api/v1/me/',**headers).json()['id']
        session_id=PublicSession.objects.get(user_id=user_id,revoked_at__isnull=True).pk
        pid_queue=Queue()
        def actual_request():
            connection.ensure_connection();pid_queue.put(connection.connection.info.backend_pid)
            try:return gateway_client().get(link,**headers).status_code
            finally:connection.close()
        with transaction.atomic(),connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_xact_lock(21472,2)')
            future=pool.submit(actual_request);pid=pid_queue.get(timeout=5)
            waiting=False;until=time.monotonic()+5
            while time.monotonic()<until:
                cursor.execute('SELECT pg_stat_clear_snapshot()')
                cursor.execute('SELECT wait_event FROM pg_stat_activity WHERE pid=%s',[pid])
                row=cursor.fetchone()
                if row and row[0]=='advisory':waiting=True;break
                time.sleep(.02)
            assert waiting,'Real file request did not reach the gate'
            try:
                with transaction.atomic():
                    cursor.execute('SELECT id FROM public_auth_publicsession WHERE id=%s FOR UPDATE NOWAIT',[session_id])
                    assert cursor.fetchone()
                session_available=True
            except OperationalError:session_available=False
        status=future.result(timeout=20)
        assert session_available,'A waiting file read retained the session row lock'
        assert status==200
    finally:
        pool.shutdown(wait=True)
        assert store.remove_all_versions(key)

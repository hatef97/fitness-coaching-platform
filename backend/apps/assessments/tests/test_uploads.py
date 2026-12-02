"""Real authenticated API + PostgreSQL + approved private SILO seam."""
from io import BytesIO
import os
from uuid import uuid4

from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
import pytest

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration
from apps.assessments.tests.test_active_sections import active_scenario

pytestmark=pytest.mark.skipif(os.environ.get('FCP_STORAGE_TEST')!='1',reason='Requires real isolated approved SILO')


@pytest.fixture
def storage_environment(assessment_keys,monkeypatch):
    monkeypatch.setenv('FCP_DATA_ENVIRONMENT_ID','fcp-p2-test')


def png():
    output=BytesIO();Image.new('RGB',(16,16),(40,120,80)).save(output,format='PNG');return output.getvalue()


def upload_scenario():
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    saved=athlete.put(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/draft/',
        {'schema_version':1,'payload':{}},content_type='application/json',HTTP_X_CSRFTOKEN=csrf,
        HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert saved.status_code==200
    return athlete,csrf,headers,coach,coach_headers,engagement_id


def constraint_attachment(base_section,size=80,**changes):
    """Database-only fixture, never a claim of an existing/readable object."""
    from datetime import timedelta
    from apps.assessments.models import Attachment
    from apps.engagements.commands import database_now
    id=uuid4();values={'id':id,'section':base_section,'content_revision':1,'state':'READY','io_state':'SETTLED',
        'media_type':'image/png','reserved_bytes':size,'plaintext_bytes':size,
        'object_key':f'fcp-p2-test/{base_section.engagement_id}/{id}','encryption_kid':'data-v1',
        'nonce':'a'*16,'ciphertext_sha256':'b'*64,'upload_digest':'c'*64,
        'reservation_due_at':database_now()+timedelta(minutes=15)}
    values.update(changes);return Attachment.objects.create(**values)


@pytest.mark.django_db(transaction=True)
def test_active_owner_uploads_validated_encrypted_private_file_and_replay_does_not_duplicate(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    from apps.assessments.encryption import configured_cipher,ContentContext
    import json
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/';key=str(uuid4());raw=png()
    def upload():
        return athlete.post(route,{'draft_revision':'1','media_type':'image/png',
            'file':SimpleUploadedFile('synthetic-private-name.png',raw,content_type='image/png')},
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=key,**headers)
    result=upload();assert result.status_code==201
    file=result.json();assert file['state']=='READY' and file['media_type']=='image/png'
    assert 'object_key' not in file and 'synthetic-private-name' not in json.dumps(file)
    assert upload().json()['id']==file['id']
    listing=athlete.get(route,**headers).json()
    assert len(listing['items'])==1 and listing['quota']['retained_count']==1
    assert listing['quota']['retained_bytes']==file['size_bytes']
    store=configured_object_store();object_key=store.object_key(engagement_id,file['id'])
    try:
        encrypted=store.get(object_key);assert encrypted and raw not in encrypted
        section=next(s for s in athlete.get(f'/api/v1/engagements/{engagement_id}/assessment/',**headers).json()['sections'] if s['kind']=='SENSITIVE')
        plain=configured_cipher().decrypt_file(json.loads(encrypted),context=ContentContext(engagement_id,section['id'],'SENSITIVE',1,file['id']))
        with Image.open(BytesIO(plain)) as image:assert image.size==(16,16)
    finally:assert store.remove_all_versions(object_key)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('kind',['image/jpeg','application/pdf'])
def test_other_approved_formats_upload_through_real_private_adapter(kind,demo_operator,storage_environment):
    import pikepdf
    from apps.assessments.object_store import configured_object_store
    output=BytesIO()
    if kind=='image/jpeg':Image.new('RGB',(16,16),(40,120,80)).save(output,format='JPEG')
    else:
        with pikepdf.Pdf.new() as pdf:pdf.add_blank_page(page_size=(72,72));pdf.save(output)
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    response=athlete.post(f'/api/v1/engagements/{engagement_id}/assessment-files/',
        {'draft_revision':'1','media_type':kind,'file':SimpleUploadedFile('synthetic',output.getvalue(),content_type=kind)},
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert response.status_code==201 and response.json()['media_type']==kind
    store=configured_object_store();key=store.object_key(engagement_id,response.json()['id'])
    try:assert store.get(key) is not None
    finally:assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_upload_auth_csrf_ownership_draft_and_magic_failures_create_no_storage_objects(demo_operator,storage_environment):
    from tests.test_security import gateway_client
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/'
    def data(**extra):return {'draft_revision':'1','media_type':'image/png',
        'file':SimpleUploadedFile('synthetic.png',b'not an image',content_type='image/png'),**extra}
    guest=gateway_client();guest_csrf=guest.get('/api/v1/auth/csrf/').json()['csrfToken']
    assert guest.post(route,data(),HTTP_X_CSRFTOKEN=guest_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4())).status_code==401
    assert athlete.post(route,data(),HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==403
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    assert coach.post(route,data(),HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code==403
    assert athlete.post(route,data(draft_revision='2'),HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==409
    for bad in [data(),data(owner_id=str(uuid4())),data(media_type='image/svg+xml'),data(draft_revision='1.0'),
            data(file=[SimpleUploadedFile('a.png',png()),SimpleUploadedFile('b.png',png())])]:
        assert athlete.post(route,bad,HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==400
    assert list(configured_object_store().list_keys(engagement_id))==[]
    assert athlete.get(route,**headers).json()['quota']['retained_count']==0


@pytest.mark.django_db(transaction=True)
def test_retained_file_count_and_processed_bytes_are_authoritative(demo_operator,storage_environment):
    from PIL.PngImagePlugin import PngInfo
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/'
    output=BytesIO();metadata=PngInfo();metadata.add_text('Description','s'*100000)
    Image.new('RGB',(16,16),(40,120,80)).save(output,format='PNG',pnginfo=metadata)
    raw=output.getvalue();store=configured_object_store();files=[]
    try:
        for _ in range(10):
            created=athlete.post(route,{'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',raw)},
                HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
            assert created.status_code==201
            files.append(created.json());assert files[-1]['size_bytes']<len(raw)
        excess=athlete.post(route,{'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',raw)},
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert excess.status_code==409 and excess.json()['code']=='ATTACHMENT_QUOTA_EXCEEDED'
        quota=athlete.get(route,**headers).json()['quota']
        assert quota['retained_count']==10 and quota['retained_bytes']==sum(file['size_bytes'] for file in files)
        assert len(list(store.list_keys(engagement_id)))==10
    finally:
        for file in files:assert store.remove_all_versions(store.object_key(engagement_id,file['id']))


@pytest.mark.django_db(transaction=True)
def test_unknown_storage_outcome_keeps_private_cleanup_and_quota_without_duplicate_put(demo_operator,storage_environment,monkeypatch):
    from minio import Minio
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    original=Minio.put_object;calls=[]
    def uncertain(*args,**kwargs):
        value=original(*args,**kwargs);calls.append(True)
        raise TimeoutError('Synthetic lost storage response')
    monkeypatch.setattr(Minio,'put_object',uncertain)
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/';key=str(uuid4())
    def upload():return athlete.post(route,{'draft_revision':'1','media_type':'image/png',
        'file':SimpleUploadedFile('synthetic.png',png())},HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=key,**headers)
    first=upload();assert first.status_code==202 and first.json()['state']=='DELETE_PENDING'
    store=configured_object_store();object_key=store.object_key(engagement_id,first.json()['id'])
    try:
        assert store.get(object_key) is not None
        assert upload().status_code==202 and len(calls)==1
        assert athlete.get(route,**headers).json()['quota']['retained_count']==1
    finally:assert store.remove_all_versions(object_key)


@pytest.mark.django_db(transaction=True)
def test_closure_during_real_put_cannot_publish_ready_file_or_hold_refund_and_capacity(demo_operator,storage_environment,monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from django.db import connections
    from minio import Minio
    from tests.test_security import gateway_client
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    worker=gateway_client();worker.cookies=athlete.cookies.copy();written=Event();release=Event();original=Minio.put_object
    def delayed(*args,**kwargs):
        result=original(*args,**kwargs);written.set()
        if not release.wait(10):raise TimeoutError('Synthetic timing boundary expired')
        return result
    monkeypatch.setattr(Minio,'put_object',delayed)
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/'
    def upload():
        try:return worker.post(route,{'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',png())},
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code
        finally:connections.close_all()
    store=configured_object_store()
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(upload)
            try:
                assert written.wait(10)
                cancelled=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
                    content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
                assert cancelled.status_code==200 and cancelled.json()['financial']['refund_due_irr']=='1000000'
            finally:release.set()
            assert future.result(timeout=10)==409
        files=athlete.get(route,**headers).json()['items']
        assert len(files)==1 and files[0]['state']=='DELETE_PENDING'
        assert coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).status_code==403
    finally:
        release.set()
        for key in store.list_keys(engagement_id):assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_owner_can_revoke_and_physically_delete_a_settled_optional_file_without_cancelling(demo_operator,storage_environment):
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/'
    created=athlete.post(route,{'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',png())},
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert created.status_code==201
    file=created.json();store=configured_object_store();object_key=store.object_key(engagement_id,file['id'])
    try:
        key=str(uuid4())
        def remove():return athlete.delete(f'/api/v1/assessment-files/{file["id"]}/',{'expected_revision':file['revision']},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=key,**headers)
        removed=remove()
        assert removed.status_code==200 and removed.json()['state']=='DELETED'
        assert remove().status_code==200
        assert store.get(object_key) is None
        assert athlete.get(route,**headers).json()['quota']['retained_count']==0
        assert athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()['effective_state']=='ACTIVE'
    finally:assert store.remove_all_versions(object_key)


@pytest.mark.django_db(transaction=True)
def test_concurrent_last_retained_slot_has_only_one_successful_owner_upload(demo_operator,storage_environment):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    import time
    from django.db import connections
    from tests.test_security import gateway_client
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/'
    def data():return {'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',png())}
    store=configured_object_store()
    try:
        for _ in range(9):assert athlete.post(route,data(),HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==201
        ready=Barrier(2)
        def race(_):
            client=gateway_client();client.cookies=athlete.cookies.copy();key=str(uuid4())
            try:
                ready.wait(timeout=5)
                for _ in range(40):
                    response=client.post(route,data(),HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=key,**headers)
                    if response.status_code!=503:return response.status_code
                    time.sleep(.05)
                return response.status_code
            finally:connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:assert sorted(pool.map(race,range(2)))==[201,409]
        assert athlete.get(route,**headers).json()['quota']['retained_count']==10
        assert len(list(store.list_keys(engagement_id)))==10
    finally:
        for key in store.list_keys(engagement_id):assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_lost_delete_confirmation_remains_pending_until_absence_is_actually_verified(demo_operator,storage_environment,monkeypatch):
    from minio import Minio
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/'
    file=athlete.post(route,{'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',png())},
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    original=Minio.remove_object
    def lost(*args,**kwargs):original(*args,**kwargs);raise TimeoutError('Synthetic lost deletion response')
    monkeypatch.setattr(Minio,'remove_object',lost);key=str(uuid4())
    def remove():return athlete.delete(f'/api/v1/assessment-files/{file["id"]}/',{'expected_revision':file['revision']},
        content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=key,**headers)
    response=remove();assert response.status_code==202 and response.json()['physical_verified_at'] is None
    assert athlete.get(route,**headers).json()['quota']['retained_count']==1
    monkeypatch.setattr(Minio,'remove_object',original)
    assert remove().status_code==200
    assert athlete.get(route,**headers).json()['quota']['retained_count']==0
    assert configured_object_store().get(configured_object_store().object_key(engagement_id,file['id'])) is None


@pytest.mark.django_db(transaction=True)
def test_fifty_mib_processed_aggregate_limit_with_real_encrypted_multipart_objects(demo_operator,storage_environment):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    import time
    from django.db import connections
    from tests.test_security import gateway_client
    from apps.assessments.object_store import configured_object_store
    from apps.assessments.tests.test_media import exact_static_pdf
    raw=exact_static_pdf(10485760)
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/';store=configured_object_store();sizes=[]
    def upload():return athlete.post(route,{'draft_revision':'1','media_type':'application/pdf','file':SimpleUploadedFile('synthetic.pdf',raw)},
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    try:
        for _ in range(4):
            response=upload();assert response.status_code==201;sizes.append(response.json()['size_bytes'])
        ready=Barrier(2)
        def race(_):
            client=gateway_client();client.cookies=athlete.cookies.copy();request_key=str(uuid4())
            try:
                ready.wait(timeout=5)
                for _ in range(40):
                    result=client.post(route,{'draft_revision':'1','media_type':'application/pdf','file':SimpleUploadedFile('synthetic.pdf',raw)},
                        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=request_key,**headers)
                    if result.status_code!=503:return result.status_code,result.json()
                    time.sleep(.05)
                return result.status_code,result.json()
            finally:connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:outcomes=list(pool.map(race,range(2)))
        assert sorted(status for status,_ in outcomes)==[201,409]
        sizes.append(next(value['size_bytes'] for status,value in outcomes if status==201))
        assert next(value['code'] for status,value in outcomes if status==409)=='ATTACHMENT_QUOTA_EXCEEDED'
        quota=athlete.get(route,**headers).json()['quota']
        assert sizes==[10485760]*5
        assert quota['retained_count']==5 and quota['retained_bytes']==52428800
        overflow=athlete.post(route,{'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',png())},
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert overflow.status_code==409
        assert len(list(store.list_keys(engagement_id)))==5
    finally:
        for key in store.list_keys(engagement_id):assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_database_rejects_invalid_file_associations_budget_changes_and_unverified_deletion(demo_operator,storage_environment):
    from django.db import IntegrityError,transaction
    from apps.assessments.models import AssessmentSection,Attachment
    from apps.engagements.commands import domain_transaction
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    section=AssessmentSection.objects.get(engagement_id=engagement_id,kind='SENSITIVE')
    initial=AssessmentSection.objects.get(engagement_id=engagement_id,kind='INITIAL')
    store=configured_object_store()
    # Constraint-only fixtures deliberately have no object and establish no
    # application/file-read acceptance. They are discarded with this test DB.
    def insert(**changes):return constraint_attachment(section,**changes)
    with domain_transaction():
        for invalid in [{'section':initial},{'media_type':'image/svg+xml'},{'plaintext_bytes':None},
                {'reserved_bytes':10485761,'plaintext_bytes':10485761},{'reserved_bytes':81},
                {'object_key':'fcp-p2-test/'+str(uuid4())+'/'+str(uuid4())}]:
            with pytest.raises(IntegrityError):
                with transaction.atomic():insert(**invalid)
        first=insert()
        for _ in range(9):insert()
        with pytest.raises(IntegrityError):
            with transaction.atomic():insert()
        for mutation in [{'plaintext_bytes':79,'reserved_bytes':79},{'state':'DELETED','reserved_bytes':0,'plaintext_bytes':None}]:
            with pytest.raises(IntegrityError):
                with transaction.atomic():Attachment.objects.filter(pk=first.pk).update(**mutation)


@pytest.mark.django_db(transaction=True)
def test_database_accepts_exact_fifty_mib_budget_and_rejects_one_additional_byte(demo_operator,storage_environment):
    from django.db import IntegrityError,transaction,connection
    from apps.assessments.models import AssessmentSection
    from apps.engagements.commands import domain_transaction
    *_,engagement_id=upload_scenario()
    section=AssessmentSection.objects.get(engagement_id=engagement_id,kind='SENSITIVE')
    with domain_transaction():
        for _ in range(5):constraint_attachment(section,size=10485760)
        with connection.cursor() as cursor:
            cursor.execute('SELECT count(*),sum(reserved_bytes) FROM assessments_attachment WHERE section_id=%s',[section.pk])
            assert cursor.fetchone()==(5,52428800)
        with pytest.raises(IntegrityError):
            with transaction.atomic():constraint_attachment(section,size=1)


@pytest.mark.django_db(transaction=True)
def test_exact_ten_mib_valid_input_is_normalized_and_one_byte_larger_is_rejected(demo_operator,storage_environment):
    from PIL.PngImagePlugin import PngInfo
    from apps.assessments.object_store import configured_object_store
    from apps.assessments.tests.test_media import compact_static_pdf
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/';store=configured_object_store()
    def raw_at(size):
        metadata=PngInfo();metadata.add_text('Description','s'*(size-len(png())-24))
        output=BytesIO();Image.new('RGB',(16,16),(40,120,80)).save(output,format='PNG',pnginfo=metadata)
        assert len(output.getvalue())==size
        return output.getvalue()
    try:
        for size,expected in [(10485760,201),(10485761,400)]:
            response=athlete.post(route,{'draft_revision':'1','media_type':'image/png','file':SimpleUploadedFile('synthetic.png',raw_at(size))},
                HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
            assert response.status_code==expected
        processed_over=athlete.post(route,{'draft_revision':'1','media_type':'application/pdf',
            'file':SimpleUploadedFile('synthetic-expanding.pdf',compact_static_pdf(10485761))},
            HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert processed_over.status_code==400
        assert athlete.get(route,**headers).json()['quota']['retained_count']==1
        assert len(list(store.list_keys(engagement_id)))==1
    finally:
        for key in store.list_keys(engagement_id):assert store.remove_all_versions(key)


@pytest.mark.django_db(transaction=True)
def test_private_file_ownership_and_purged_upload_receipt_prevent_cross_account_access_or_recreation(demo_operator,storage_environment):
    from apps.engagements.tests.test_requests import request_scenario
    from apps.assessments.object_store import configured_object_store
    athlete,csrf,headers,coach,coach_headers,engagement_id=upload_scenario()
    route=f'/api/v1/engagements/{engagement_id}/assessment-files/';request_key=str(uuid4())
    def upload(content=None):return athlete.post(route,{'draft_revision':'1','media_type':'image/png',
        'file':SimpleUploadedFile('synthetic.png',content if content is not None else png())},
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=request_key,**headers)
    file=upload().json();store=configured_object_store();object_key=store.object_key(engagement_id,file['id'])
    try:
        other,other_csrf,other_headers,*_=request_scenario()
        detail=f'/api/v1/assessment-files/{file["id"]}/'
        assert other.get(detail+'status/',**other_headers).status_code==404
        assert other.delete(detail,{'expected_revision':0},content_type='application/json',HTTP_X_CSRFTOKEN=other_csrf,
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**other_headers).status_code==404
        assert coach.get(detail+'status/',**coach_headers).status_code==403
        assert athlete.delete(detail,{'expected_revision':0},content_type='application/json',
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==403
        assert athlete.delete(detail,{'expected_revision':1},content_type='application/json',HTTP_X_CSRFTOKEN=csrf,
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==409
        changed=BytesIO();Image.new('RGB',(16,16),(80,40,120)).save(changed,format='PNG')
        assert upload(changed.getvalue()).status_code==409
        assert len(list(store.list_keys(engagement_id)))==1
        removed=athlete.delete(detail,{'expected_revision':0},content_type='application/json',HTTP_X_CSRFTOKEN=csrf,
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert removed.status_code==200 and removed.json()['state']=='DELETED'
        assert upload().status_code==410
        assert list(store.list_keys(engagement_id))==[]
    finally:assert store.remove_all_versions(object_key)

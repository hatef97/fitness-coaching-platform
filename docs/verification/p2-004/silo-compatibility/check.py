"""Ordinary isolated S3 compatibility only; no vulnerability reproductions.

No database, external host, application route or historic evaluation script.
Print bounded results only, never credentials, signed requests or payloads.
"""
import base64
from datetime import datetime,timezone
from io import BytesIO
import json
import os
from pathlib import Path
import re
from uuid import uuid4

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from importlib.metadata import version
from minio import Minio,MinioAdmin
from minio.credentials import StaticProvider
from minio.error import S3Error
from minio.versioningconfig import VersioningConfig,ENABLED
from PIL import Image
import pikepdf
import urllib3

from apps.assessments.encryption import AssessmentCipher,ContentContext

POOL=urllib3.PoolManager(timeout=urllib3.Timeout(connect=3,read=10),retries=False)
BUCKET='hamghadam-compatibility-private'


def secret(name):return (Path('/run/secrets')/name).read_text().strip()


def sdk(host,root=False):
    return Minio(host+':9000',access_key=secret('root_user' if root else 'app_user'),
        secret_key=secret('root_password' if root else 'app_password'),secure=False,region='us-east-1',http_client=POOL)


def download(store,bucket,key,version_id=None):
    response=store.get_object(bucket,key,version_id=version_id)
    try:return response.read()
    finally:response.close();response.release_conn()


def missing(store,bucket,key):
    try:download(store,bucket,key)
    except S3Error as error:
        if error.code=='NoSuchKey':return True
        raise
    raise AssertionError('Expected object absence')


def bootstrap(host):
    assert POOL.request('GET','http://'+host+':9000/minio/health/ready').status==200
    root=sdk(host,True)
    if not root.bucket_exists(BUCKET):root.make_bucket(BUCKET)
    assert root.get_bucket_versioning(BUCKET).status is None
    try:root.get_bucket_policy(BUCKET)
    except S3Error as error:assert error.code=='NoSuchBucketPolicy'
    else:raise AssertionError('Expected private bucket without public policy')
    policy={'Version':'2012-10-17','Statement':[
        {'Effect':'Allow','Action':['s3:GetBucketLocation','s3:ListBucket','s3:ListBucketVersions'],
            'Resource':['arn:aws:s3:::'+BUCKET]},
        {'Effect':'Allow','Action':['s3:PutObject','s3:GetObject','s3:DeleteObject','s3:GetObjectVersion','s3:DeleteObjectVersion'],
            'Resource':['arn:aws:s3:::'+BUCKET+'/*']}]}
    admin=MinioAdmin(endpoint=host+':9000',credentials=StaticProvider(secret('root_user'),secret('root_password')),
        secure=False,http_client=POOL)
    admin.user_add(secret('app_user'),secret('app_password'))
    admin.policy_add('hamghadam-private-only',policy=policy)
    admin.policy_set('hamghadam-private-only',user=secret('app_user'))
    return root


def samples():
    files={}
    for extension,format in [('jpg','JPEG'),('png','PNG')]:
        output=BytesIO();Image.new('RGB',(16,16),(40,120,80)).save(output,format=format)
        files[extension]=output.getvalue()
    output=BytesIO()
    with pikepdf.Pdf.new() as pdf:pdf.add_blank_page(page_size=(72,72));pdf.save(output)
    files['pdf']=output.getvalue()
    return files


def main():
    project=os.environ.get('FCP_COMPAT_PROJECT','')
    assert re.fullmatch(r'fcp-silo-compat-[a-f0-9]{12}',project)
    assert json.loads(Path('/proof/target.json').read_text())=={'purpose':'silo-ordinary-compatibility','project':project,'synthetic_only':True}
    assert not any(os.environ.get(k) for k in ['DATABASE_URL','DATABASE_HOST','DATABASE_NAME','MINIO_ENDPOINT'])
    root=bootstrap('storage');bootstrap('recovery')
    store,recovered=sdk('storage'),sdk('recovery')
    data_key=base64.urlsafe_b64decode(secret('assessment_key')+'=')
    backup_key=base64.urlsafe_b64decode(secret('backup_key')+'=')
    assert len(data_key)==32 and len(backup_key)==32 and data_key!=backup_key
    cipher=AssessmentCipher(key=data_key,environment=project)
    prefix='synthetic/'+uuid4().hex+'/'
    records=[]
    for extension,plaintext in samples().items():
        key=prefix+uuid4().hex+'.encrypted'
        context=ContentContext(uuid4(),uuid4(),'SENSITIVE',1,uuid4())
        envelope=cipher.encrypt_file(plaintext,context=context)
        body=json.dumps(envelope).encode('ascii')
        result=store.put_object(BUCKET,key,BytesIO(body),len(body),content_type='application/octet-stream')
        assert result.version_id is None
        assert download(store,BUCKET,key)==body
        assert cipher.decrypt_file(json.loads(download(store,BUCKET,key)),context=context)==plaintext
        assert POOL.request('GET','http://storage:9000/'+BUCKET+'/'+key).status==403
        records.append((key,body,context,plaintext,extension))
    assert {item.object_name for item in store.list_objects(BUCKET,prefix=prefix,recursive=True)}=={r[0] for r in records}

    # Quiescent logical checkpoint primitive: this isolated probe is sole writer.
    # Full DB+ALL-Mock checkpoint/current manifest/expiry belong P2-021/022.
    archive=json.dumps({'project':project,'objects':[{'key':r[0],'body':base64.b64encode(r[1]).decode()} for r in records]}).encode()
    nonce=os.urandom(12);encrypted=AESGCM(backup_key).encrypt(nonce,archive,project.encode())
    restored_archive=json.loads(AESGCM(backup_key).decrypt(nonce,encrypted,project.encode()))
    assert restored_archive['project']==project
    for record in restored_archive['objects']:
        body=base64.b64decode(record['body']);recovered.put_object(BUCKET,record['key'],BytesIO(body),len(body))
    for key,body,context,plaintext,extension in records:
        assert download(recovered,BUCKET,key)==body
        assert cipher.decrypt_file(json.loads(download(recovered,BUCKET,key)),context=context)==plaintext
        for client in (store,recovered):client.remove_object(BUCKET,key);assert missing(client,BUCKET,key)
    assert list(store.list_objects(BUCKET,prefix=prefix,include_version=True,recursive=True))==[]
    assert list(recovered.list_objects(BUCKET,prefix=prefix,include_version=True,recursive=True))==[]

    version_bucket='compat-versions-'+uuid4().hex
    root.make_bucket(version_bucket);root.set_bucket_versioning(version_bucket,VersioningConfig(ENABLED))
    for payload in [b'synthetic first version',b'synthetic next version']:
        root.put_object(version_bucket,'sample',BytesIO(payload),len(payload))
    root.remove_object(version_bucket,'sample')
    versions=list(root.list_objects(version_bucket,include_version=True))
    assert len(versions)==3 and sum(item.is_delete_marker for item in versions)==1
    for item in versions:root.remove_object(version_bucket,item.object_name,version_id=item.version_id)
    assert list(root.list_objects(version_bucket,include_version=True))==[]
    root.remove_bucket(version_bucket)
    return {'date':datetime.now(timezone.utc).isoformat(),'project':project,'minio_sdk':version('minio'),
        'private_bucket_and_bucket_scoped_credentials':True,'unauthenticated_read_status':403,
        'synthetic_formats':['JPEG','PNG','PDF'],'authenticated_put_get_list_delete':True,
        'existing_application_cipher_roundtrip':True,'default_versioning_disabled':True,
        'separate_enabled_version_probe_versions':2,'separate_enabled_version_probe_delete_markers':1,
        'all_explicit_versions_and_markers_removed':True,'encrypted_logical_backup_to_separate_instance':True,
        'deleted_objects_absent_via_get_and_all_version_listing':True,
        'limits':['Not a vulnerability test','Not completed Django gateway/adapter integration',
            'Not full PostgreSQL/Mock/current-manifest restore or seven-day expiry acceptance',
            'API-visible absence is not forensic disk erasure']}


if __name__=='__main__':
    try:print(json.dumps(main(),sort_keys=True))
    except Exception as error:
        print(json.dumps({'verification':'failed','error_type':type(error).__name__,
            's3_code':error.code if isinstance(error,S3Error) else None}))
        raise SystemExit(1)

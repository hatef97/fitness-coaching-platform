"""Guarded isolated SILO provisioning; never touches rejected MinIO volumes."""
import json
import os
from pathlib import Path
import sys

from phase2_test_target import require_target,EXPECTED


def main():
    phone=sys.argv[1:]==['--phone-demo']
    prefix='fcp-p2-test'
    bucket=EXPECTED['bucket']
    if phone:
        required={'FCP_ENVIRONMENT':'demo','FCP_LOCAL_PROFILE':'phone-demo',
            'FCP_PHONE_DEMO_ENABLED':'1','FCP_DATA_ENVIRONMENT_ID':'fcp-phone-demo'}
        if any(os.environ.get(name)!=value for name,value in required.items()):raise ValueError('Guarded phone setup required')
        if any(os.environ.get(name) for name in ('DATABASE_HOST','DATABASE_NAME','DATABASE_USER','DATABASE_PASSWORD','DATABASE_PASSWORD_FILE','DATABASE_URL')):
            raise ValueError('Storage setup has no database authority')
        path=Path('/run/phone-phase2-extension.json')
        if path.is_symlink() or not path.is_file() or path.stat().st_size>16384:raise ValueError('Invalid extension marker')
        marker=json.loads(path.read_text(encoding='utf-8'))
        if (marker.get('purpose')!='guarded-phone-phase2-extension' or marker.get('version')!=1 or
                marker.get('synthetic_only') is not True or marker.get('data_environment')!='fcp-phone-demo' or
                marker.get('bucket')!='fcp-phone-demo-private'):raise ValueError('Foreign extension marker')
        prefix='fcp-phone-demo';bucket='fcp-phone-demo-private'
    else:
        require_target('/run/phase2-target.json')
    if sys.argv[1:]==['--volume']:
        path=Path('/data')
        if not list(path.iterdir()):
            os.chown(path,10001,10001);os.chmod(path,0o700)
        elif path.stat().st_uid!=10001:
            raise RuntimeError('Refusing to alter nonempty unowned volume')
        return {'volume':'fresh approved SILO volume initialized or preserved','existing_contents_removed':False}
    if not phone and sys.argv[1:]!=['--bucket']:raise ValueError('Choose guarded volume or bucket setup')
    from minio import Minio,MinioAdmin
    from minio.credentials import StaticProvider
    from minio.error import S3Error
    import urllib3
    def secret(name):return (Path('/run/secrets')/name).read_text().strip()
    pool=urllib3.PoolManager(timeout=urllib3.Timeout(connect=3,read=10),retries=False)
    root=Minio('silo:9000',access_key=secret('minio_root_user'),secret_key=secret('minio_root_password'),
        secure=False,region='us-east-1',http_client=pool)
    if not root.bucket_exists(bucket):root.make_bucket(bucket)
    if root.get_bucket_versioning(bucket).status is not None:raise RuntimeError('Normal local storage requires disabled versioning')
    try:root.get_bucket_policy(bucket)
    except S3Error as error:
        if error.code!='NoSuchBucketPolicy':raise
    else:raise RuntimeError('Refusing unexpected bucket policy')
    policy={'Version':'2012-10-17','Statement':[
        {'Effect':'Allow','Action':['s3:GetBucketLocation'],'Resource':['arn:aws:s3:::'+bucket]},
        {'Effect':'Allow','Action':['s3:ListBucket','s3:ListBucketVersions'],
            'Resource':['arn:aws:s3:::'+bucket],'Condition':{'StringLike':{'s3:prefix':[prefix+'/',prefix+'/*']}}},
        {'Effect':'Allow','Action':['s3:GetObject','s3:PutObject','s3:DeleteObject','s3:GetObjectVersion','s3:DeleteObjectVersion',
            's3:AbortMultipartUpload','s3:ListMultipartUploadParts'],'Resource':['arn:aws:s3:::'+bucket+'/'+prefix+'/*']}]}
    admin=MinioAdmin(endpoint='silo:9000',credentials=StaticProvider(secret('minio_root_user'),secret('minio_root_password')),
        secure=False,http_client=pool)
    admin.user_add(secret('minio_app_access'),secret('minio_app_secret'))
    policy_name='hamghadam-phone-demo-private' if phone else 'hamghadam-phase2-private'
    admin.policy_add(policy_name,policy=policy)
    admin.policy_set(policy_name,user=secret('minio_app_access'))
    return {'private_bucket':True,'runtime_identity':f'only {prefix} namespace; no bucket administration','versioning':'disabled'}


if __name__=='__main__':
    try:print(json.dumps(main()))
    except Exception as error:
        # Admin responses can contain credential-bearing request details. Keep
        # only the machine-readable provider code for routine diagnosis.
        provider_code=None
        try:
            provider_code=json.loads(getattr(error,'_body','{}')).get('Code')
        except (ValueError,TypeError):pass
        print(json.dumps({'setup':'failed','error_type':type(error).__name__,
            'provider_code':provider_code if isinstance(provider_code,str) and provider_code.isalnum() else None}))
        raise SystemExit(1)

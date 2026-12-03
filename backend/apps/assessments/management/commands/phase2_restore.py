"""One-shot NEW-target restore control; never a web/Administrator endpoint."""
import base64
from datetime import datetime,timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import sys

from django.conf import settings
from django.core.management.base import BaseCommand,CommandError
from django.db import connection
from minio import MinioAdmin
from minio.credentials import StaticProvider
from minio.error import MinioAdminException,S3Error

from apps.assessments.backups import BackupUnavailable,canonical_json
from apps.assessments.backup_capture import database_fingerprint
from apps.assessments.models import Attachment
from apps.assessments.object_store import configured_object_store,configured_maintenance_store
from apps.assessments.restore_replay import require_restore_target,apply_current_privacy
from apps.assessments.restore_readiness import READINESS_PURPOSE,private_restore_ready
from apps.assessments.privacy_manifests import verify_current_manifest
from apps.assessments.files import purge_attachment
from apps.finance.models import MockTransaction,ProviderEvent


def private_new_file(path,data):
    with path.open('xb') as stream:
        path.chmod(0o600);stream.write(data);stream.flush();os.fsync(stream.fileno())


def provider_fingerprint():
    return hashlib.sha256(canonical_json({'mock':list(MockTransaction.objects.order_by('pk').values()),
        'events':list(ProviderEvent.objects.order_by('pk').values())})).hexdigest()


def provision_storage(target):
    store=configured_maintenance_store();client=store.client
    if client.bucket_exists(target):raise BackupUnavailable() # Never overwrite/adopt an existing bucket.
    access=Path(os.environ['FCP_STORAGE_ACCESS_KEY_FILE']).read_text(encoding='ascii').strip()
    secret=Path(os.environ['FCP_STORAGE_SECRET_KEY_FILE']).read_text(encoding='ascii').strip()
    root_access=Path(os.environ['FCP_STORAGE_MAINTENANCE_ACCESS_KEY_FILE']).read_text(encoding='ascii').strip()
    root_secret=Path(os.environ['FCP_STORAGE_MAINTENANCE_SECRET_KEY_FILE']).read_text(encoding='ascii').strip()
    admin=MinioAdmin(endpoint=os.environ['FCP_STORAGE_ENDPOINT'],credentials=StaticProvider(root_access,root_secret),
        secure=False,http_client=client._http)
    try:admin.user_info(access)
    except MinioAdminException as error:
        if json.loads(error._body).get('Code')!='XMinioAdminNoSuchUser':raise BackupUnavailable() from None
    else:raise BackupUnavailable()
    client.make_bucket(target)
    if client.get_bucket_versioning(target).status is not None:raise BackupUnavailable()
    try:client.get_bucket_policy(target)
    except S3Error as error:
        if error.code!='NoSuchBucketPolicy':raise BackupUnavailable() from None
    else:raise BackupUnavailable()
    prefix='fcp-p2-test/'
    policy={'Version':'2012-10-17','Statement':[
        {'Effect':'Allow','Action':['s3:GetBucketLocation'],'Resource':['arn:aws:s3:::'+target]},
        {'Effect':'Allow','Action':['s3:ListBucket','s3:ListBucketVersions'],'Resource':['arn:aws:s3:::'+target],
            'Condition':{'StringLike':{'s3:prefix':[prefix,prefix+'*']}}},
        {'Effect':'Allow','Action':['s3:GetObject','s3:PutObject','s3:DeleteObject','s3:GetObjectVersion','s3:DeleteObjectVersion',
            's3:AbortMultipartUpload','s3:ListMultipartUploadParts'],'Resource':['arn:aws:s3:::'+target+'/'+prefix+'*']}]}
    admin.user_add(access,secret);admin.policy_add(target,policy=policy);admin.policy_set(target,user=access)
    return {'new_private_bucket':True,'dedicated_scoped_identity':True,'original_bucket_modified':False}


class Command(BaseCommand):
    help='Internal controlled synthetic restore. Use host operator, never against the source database.'

    def add_arguments(self,parser):
        parser.add_argument('--mode',required=True,choices=['provision-storage','load-objects','status','replay','finalize'])

    def handle(self,*args,**options):
        try:
            target=require_restore_target();root=Path('/restore');mode=options['mode']
            marker=json.loads((root/'target.json').read_bytes())
            if (marker['purpose'],marker['target_id'],marker['database'],marker['checkpoint_id'],marker['checkpoint_digest'])!=(
                    'phase2-new-synthetic-restore',target,connection.settings_dict['NAME'],os.environ['FCP_RESTORE_CHECKPOINT_ID'],os.environ['FCP_RESTORE_CHECKPOINT_DIGEST']):
                raise BackupUnavailable()
            with connection.cursor() as cursor:
                cursor.execute("SELECT shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()")
                if cursor.fetchone()[0]!='fcp-phase2-restore-v1:'+target+':'+marker['checkpoint_digest']:raise BackupUnavailable()
            if mode=='provision-storage':result=provision_storage(target)
            elif mode=='status':result={'target':target,'ready':private_restore_ready(),'database_fingerprint':database_fingerprint()}
            elif mode=='load-objects':
                incoming=json.loads(sys.stdin.buffer.read());store=configured_object_store()
                if (set(incoming)!={'objects','metadata'} or incoming['metadata']['checkpoint_id']!=marker['checkpoint_id'] or
                        incoming['metadata']['checkpoint_digest']!=marker['checkpoint_digest']):raise BackupUnavailable()
                expected={row['key']:row for row in incoming['metadata']['objects']}
                if set(incoming['objects'])!=set(expected):raise BackupUnavailable()
                for key,encoded in incoming['objects'].items():
                    body=base64.b64decode(encoded,validate=True)
                    if hashlib.sha256(body).hexdigest()!=expected[key]['sha256'] or len(body)!=expected[key]['size']:raise BackupUnavailable()
                    existing=store.get(key)
                    if existing is not None and existing!=body:raise BackupUnavailable()
                    if existing is None:store.put(key,body)
                    if store.get(key)!=body:raise BackupUnavailable()
                result={'objects_verified':len(expected)}
            else:
                if (root/'readiness.json').exists():raise BackupUnavailable() # Never replay over an already serving clone.
                incoming=json.loads(sys.stdin.buffer.read())
                if set(incoming)!={'manifest','current_state'}:raise BackupUnavailable()
                if mode=='replay':
                    before=provider_fingerprint()
                    result=apply_current_privacy(incoming['manifest'],current_state=incoming['current_state'])
                    if provider_fingerprint()!=before:raise BackupUnavailable()
                    verified=0;pending=0;store=configured_object_store()
                    for file_id in result.pop('purge_files'):
                        file=Attachment.objects.get(pk=file_id)
                        if file.state=='DELETED':complete=store.remove_all_versions(file.object_key)
                        else:complete=purge_attachment(file_id)
                        if complete:verified+=1
                        else:pending+=1
                    result.update({'target':target,'checkpoint_id':marker['checkpoint_id'],'checkpoint_digest':marker['checkpoint_digest'],
                        'physical_files_verified':verified,'physical_files_pending':pending,'provider_state_unchanged':True,
                        'database_fingerprint':database_fingerprint()})
                    # This finite replay receipt is NOT private readiness.
                    receipt=root/'replay-result.json'
                    if receipt.exists():receipt.unlink() # Owned new-target retry receipt only.
                    private_new_file(receipt,canonical_json(result))
                else:
                    claims=verify_current_manifest(incoming['manifest'],source_environment='fcp-p2-test',target_environment=target,
                        checkpoint_id=marker['checkpoint_id'],checkpoint_digest=marker['checkpoint_digest'],current_state=incoming['current_state'])
                    receipt=json.loads((root/'replay-result.json').read_bytes())
                    if receipt['privacy_revision']!=claims['privacy_revision'] or receipt['database_fingerprint']!=database_fingerprint():raise BackupUnavailable()
                    claims={'version':1,'target_environment':target,'data_environment':'fcp-p2-test','database':marker['database'],
                        'checkpoint_id':marker['checkpoint_id'],'checkpoint_digest':marker['checkpoint_digest'],'privacy_revision':claims['privacy_revision'],
                        'applied_at':datetime.now(timezone.utc).isoformat(),'private_access_ready':True}
                    proof={'claims':claims,'hmac_sha256':hmac.new(settings.SECRET_KEY.encode(),READINESS_PURPOSE+canonical_json(claims),hashlib.sha256).hexdigest()}
                    private_new_file(root/'readiness.json',canonical_json(proof))
                    if not private_restore_ready():raise BackupUnavailable()
                    result={'target':target,'ready':True,'privacy_revision':claims['privacy_revision'],'checkpoint_id':marker['checkpoint_id']}
            self.stdout.write(json.dumps(result,sort_keys=True))
        except Exception as error:
            # Provider/admin responses, payloads, keys and SQL parameter values
            # are never printed. Any failure leaves the target unready unless
            # an already completed, authenticated proof existed beforehand.
            raise CommandError('RESTORE_UNAVAILABLE ('+type(error).__name__+'): private readiness is not newly established') from None

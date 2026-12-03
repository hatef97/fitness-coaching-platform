"""Local synthetic checkpoint operator. Never print captured dumps or object bodies.

Use the locked backend Python environment. Age-out deliberately needs no Docker.
This version supports the existing exact isolated Phase2 profile only.
"""
import argparse
import base64
from contextlib import contextmanager
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from apps.assessments.backups import BackupUnavailable,CheckpointCipher
from apps.assessments.backup_files import BackupDirectory,exclusive_file_lock
from apps.assessments.encryption import load_local_keys,ContentEncryptionError
from apps.assessments.privacy_manifests import manifest_key,verify_current_manifest


def run(command,*,environment=None):
    # stdout may be an entire private DB dump. Keep both pipes in memory and
    # never put provider/command output in an exception or public evidence.
    result=subprocess.run(command,cwd=ROOT,env=environment,capture_output=True,timeout=180)
    if result.returncode:raise BackupUnavailable()
    return result.stdout


class LocalCheckpointOperator:
    def __init__(self,state):
        self.state=Path(state).resolve()
        marker=self.state/'target.json'
        if marker.is_symlink() or not marker.is_file():raise BackupUnavailable()
        expected={'purpose':'phase2-isolated-synthetic-test','profile':'phase2-test','project':'fcp-p2-test',
            'database':'fcp_phase2_test','bucket':'fcp-phase2-private'}
        if json.loads(marker.read_text(encoding='utf-8'))!=expected:raise BackupUnavailable()
        for name in ('DATABASE_HOST','DATABASE_PORT','DATABASE_NAME','DATABASE_USER','DATABASE_PASSWORD','DATABASE_PASSWORD_FILE','DATABASE_URL'):
            if os.environ.get(name):raise BackupUnavailable()
        self.environment='fcp-p2-test'
        self.compose=['docker','compose','--env-file',str(self.state/'compose.env')]
        for filename in ('compose.phase2-test.yaml','compose.phase2-storage.yaml','compose.phase2-browser.yaml',
                'compose.phase2-maintenance.yaml','compose.phase2-backup.yaml'):
            self.compose+=['-f',str(ROOT/'infra'/filename)]
        self.compose+=['--profile','maintenance']
        self.process_environment={**os.environ,'FCP_STATE_DIR':self.state.as_posix()}

    def observation(self,mode,**values):
        args=['python','manage.py','phase2_checkpoint_observation','--environment',self.environment,'--mode',mode]
        for key,value in values.items():args+=['--'+key.replace('_','-'),value]
        return json.loads(run(self.compose+['run','--rm','--no-deps','storage_maintenance',*args],environment=self.process_environment))

    @contextmanager
    def quiescent(self):
        # Source/profile lock, independent of destination directory. Hold it
        # before any Docker observation until every restoration attempt ends.
        with exclusive_file_lock(self.state/'.checkpoint-maintenance-lock'):
            run(self.compose+['config','--quiet'],environment=self.process_environment)
            ids=run(['docker','ps','-q','--filter','label=com.docker.compose.project=fcp-p2-test']).decode().split()
            targets=[]
            for container_id in ids:
                record=json.loads(run(['docker','inspect',container_id]))[0]
                service=record['Config']['Labels'].get('com.docker.compose.service','')
                image=record['Config']['Image']
                if 'backend' not in image:continue
                if service not in ('backend_browser','phase2_worker') or record['Config']['Labels'].get('com.docker.compose.oneoff','').lower()=='true':
                    raise BackupUnavailable()
                targets.append(container_id)
            self.restoration_status={}
            try:
                # Record all originally running targets before the first stop:
                # a CLI timeout may still have stopped its target successfully.
                for container_id in targets:run(['docker','stop','--time','15',container_id])
                # Observation additionally refuses other source DB sessions.
                yield
            finally:
                for container_id in targets:
                    try:
                        state=json.loads(run(['docker','inspect',container_id]))[0]['State']
                        if not state['Running']:run(['docker','start',container_id])
                        until=time.monotonic()+30
                        while True:
                            state=json.loads(run(['docker','inspect',container_id]))[0]['State']
                            if state['Running'] and state.get('Health',{}).get('Status','healthy')=='healthy':break
                            if time.monotonic()>=until:raise BackupUnavailable()
                            time.sleep(.5)
                        self.restoration_status[container_id]='HEALTHY_OR_RUNNING'
                    except (BackupUnavailable,OSError,subprocess.SubprocessError,ValueError,KeyError,TypeError):
                        self.restoration_status[container_id]='RESTORATION_UNVERIFIED'
                if any(value=='RESTORATION_UNVERIFIED' for value in self.restoration_status.values()):raise BackupUnavailable()

    def dump(self):
        name='fcp-p2-test-postgres_test-1'
        record=json.loads(run(['docker','inspect',name]))[0]
        labels=record['Config']['Labels']
        if labels.get('com.docker.compose.project')!='fcp-p2-test' or labels.get('com.docker.compose.service')!='postgres_test':raise BackupUnavailable()
        # Secret remains a mounted file/local process variable. No password in
        # argv, Docker Config.Env, host shell interpolation or evidence.
        script='IFS= read -r PGPASSWORD < /run/secrets/migration_password; export PGPASSWORD; exec pg_dump --host=127.0.0.1 --username=fcp_migrator --dbname=fcp_phase2_test --format=custom --no-owner'
        data=run(['docker','exec',name,'sh','-c',script])
        if not data.startswith(b'PGDMP'):raise BackupUnavailable()
        return data

    def create(self,store,target):
        with self.quiescent():
            before=self.observation('capture')
            dump=self.dump()
            after=self.observation('capture')
            if any(before[key]!=after[key] for key in ('database_fingerprint','object_fingerprint','privacy_revision')):raise BackupUnavailable()
            checkpoint_id=str(uuid4())
            created=datetime.fromisoformat(before['state']['captured_at'])
            deletions=[{**row,'effective_deletion_at':datetime.fromisoformat(row['effective_deletion_at'])} for row in before['deletions']]
            objects={key:base64.b64decode(value,validate=True) for key,value in before['objects'].items()}
            archive=store.cipher.seal(checkpoint_id=checkpoint_id,environment=self.environment,created_at=created,
                db_dump=dump,objects=objects,deletions=deletions)
            metadata=store.cipher.inspect(archive,environment=self.environment)
            manifest=self.observation('manifest',checkpoint_id=checkpoint_id,checkpoint_digest=metadata['checkpoint_digest'],target_environment=target)
            witness=self.observation('witness')
            claims=verify_current_manifest(manifest,source_environment=self.environment,target_environment=target,
                checkpoint_id=checkpoint_id,checkpoint_digest=metadata['checkpoint_digest'],current_state=witness)
            if claims['privacy_revision']!=before['privacy_revision']:raise BackupUnavailable()
            path=store.publish(archive)
            # Manifest is a separate current-state export, never packed as a
            # supposedly timeless proof inside the historical checkpoint.
            manifest_path=store.path/f'privacy-{checkpoint_id}.json'
            store._write_new(manifest_path,json.dumps(manifest,sort_keys=True,separators=(',',':')).encode('ascii'))
            return {'checkpoint_id':checkpoint_id,'checkpoint_digest':metadata['checkpoint_digest'],
                'archive_sha256':hashlib.sha256(archive).hexdigest(),'created_at':metadata['created_at'],
                'expires_at':metadata['expires_at'],'objects':len(objects),'matched_application_and_all_mock':True,
                'archive':str(path),'privacy_manifest':str(manifest_path),'source_unchanged':True}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['initialize','backup','age-out'])
    parser.add_argument('--state',required=True,type=Path)
    parser.add_argument('--directory',required=True,type=Path)
    parser.add_argument('--target-environment',default='fcp-p2-restore')
    parser.add_argument('--expiry-lookahead-seconds',type=int,choices=range(0,121),default=0)
    options=parser.parse_args()
    try:
        state=options.state.resolve()
        # Originals only; this operation never generates/replaces any key.
        for name,filename in (('FCP_ASSESSMENT_KEY_FILE','assessment_key'),('FCP_BACKUP_KEY_FILE','backup_key'),
                ('FCP_PRIVACY_MANIFEST_KEY_FILE','privacy_journal_key')):
            os.environ[name]=str(state/'secrets'/filename)
        if options.operation=='age-out':
            text=(state/'secrets/backup_key').read_text(encoding='ascii').strip()
            key=base64.b64decode(text+'='*(-len(text)%4),altchars=b'-_',validate=True)
            if len(key)!=32:raise BackupUnavailable()
        else:
            _,key=load_local_keys();manifest_key()
        operator=LocalCheckpointOperator(state)
        store=BackupDirectory(options.directory,key=key,environment=operator.environment)
        if options.operation=='initialize':store.initialize();result={'initialized':True}
        elif options.operation=='age-out':result=store.age_out(early_seconds=options.expiry_lookahead_seconds)
        else:
            store.age_out()
            result=operator.create(store,options.target_environment)
        print(json.dumps(result,sort_keys=True))
        return 0
    except (BackupUnavailable,ContentEncryptionError,OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        print('BACKUP_UNAVAILABLE: no successful checkpoint/cleanup is claimed; source data and original keys are preserved.',file=sys.stderr)
        if 'operator' in locals() and getattr(operator,'restoration_status',None):
            print(json.dumps({'maintenance_restoration':operator.restoration_status},sort_keys=True),file=sys.stderr)
        return 1


if __name__=='__main__':raise SystemExit(main())

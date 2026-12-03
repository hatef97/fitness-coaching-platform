"""Restore one approved matched synthetic checkpoint into a NEW named target.

The original database, storage bucket, keys and volumes are never overwritten.
No existing target is reused and no deletion/drop/--clean operation exists.
"""
import argparse
import base64
from datetime import datetime,timezone
import importlib.util
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
from uuid import UUID,uuid4

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from apps.assessments.backups import BackupUnavailable,canonical_json
from apps.assessments.backup_files import BackupDirectory,restrict_directory
from apps.assessments.encryption import load_local_keys,ContentEncryptionError
from apps.assessments.privacy_manifests import manifest_key,verify_current_manifest

# Reuse the delivered public operator seam, including source lock and safe
# service restoration. No second implementation of Docker maintenance rules.
_spec=importlib.util.spec_from_file_location('phase2_backup_operator',ROOT/'scripts/phase2-backups.py')
_backup=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_backup)


def new_file(path,data):
    with path.open('xb') as stream:
        path.chmod(0o600);stream.write(data);stream.flush();os.fsync(stream.fileno())


class NewRestoreTarget:
    def __init__(self,source,metadata):
        suffix=uuid4().hex;target='fcp-p2-restore-'+suffix
        root=ROOT/'.local'/('phase2-restore-'+suffix)
        if root.exists():raise BackupUnavailable()
        root.mkdir(mode=0o700);restrict_directory(root)
        (root/'secrets').mkdir(mode=0o700)
        self.root=root;self.source=source
        self.marker={'purpose':'phase2-new-synthetic-restore','target_id':target,'database':'fcp_p2_restore_'+suffix,
            'source_environment':'fcp-p2-test','source_state':str(source.state),'checkpoint_id':metadata['checkpoint_id'],
            'checkpoint_digest':metadata['checkpoint_digest'],'created_at':datetime.now(timezone.utc).isoformat()}
        new_file(root/'target.json',canonical_json(self.marker))
        for name,size in [('jwt_key',64),('limiter_pepper',64),('storage_access',10),('storage_secret',20)]:
            new_file(root/'secrets'/name,(secrets.token_hex(size)+'\n').encode('ascii'))
        self.environment={**source.process_environment,'FCP_RESTORE_STATE_DIR':root.as_posix(),
            'FCP_RESTORE_TARGET_ID':target,'FCP_RESTORE_DATABASE':self.marker['database'],
            'FCP_RESTORE_CHECKPOINT_ID':metadata['checkpoint_id'],'FCP_RESTORE_CHECKPOINT_DIGEST':metadata['checkpoint_digest']}
        # Additional file precedes the profile option; every existing source
        # service is merely defined, not started/recreated by these run calls.
        self.compose=source.compose[:-2]+['-f',str(ROOT/'infra/compose.phase2-restore.yaml'),'--profile','restore-operator']

    def command(self,mode,payload=None):
        self.stage=mode
        args=self.compose+['run','--rm','--no-deps','-T','restore_operator','python','manage.py','phase2_restore','--mode',mode]
        result=subprocess.run(args,cwd=ROOT,env=self.environment,input=canonical_json(payload) if payload is not None else None,
            capture_output=True,timeout=180)
        if result.returncode:raise BackupUnavailable()
        return json.loads(result.stdout)

    def probe(self,*,before=False,fixture=None):
        self.stage='api-probe-before' if before else 'api-probe-after'
        args=self.compose+['--profile','restore-probe','run','--rm','--no-deps','-T']
        if fixture is not None:args+=['-v',Path(fixture).resolve().as_posix()+':/fixture:ro']
        args+=['restore_probe','python','/probe/verify-phase2-restore.py']
        if before:args+=['--before']
        result=subprocess.run(args,cwd=ROOT,env=self.environment,capture_output=True,timeout=180)
        if result.returncode:raise BackupUnavailable()
        return json.loads(result.stdout)

    def create_database(self):
        self.stage='create-new-database'
        database=self.marker['database']
        if database!='fcp_p2_restore_'+self.marker['target_id'].removeprefix('fcp-p2-restore-'):raise BackupUnavailable()
        comment='fcp-phase2-restore-v1:'+self.marker['target_id']+':'+self.marker['checkpoint_digest']
        sql=f'CREATE DATABASE "{database}" OWNER fcp_migrator;'
        self._postgres(sql)
        self._postgres(f'COMMENT ON DATABASE "{database}" IS \'{comment}\';')

    def _postgres(self,sql):
        script='IFS= read -r PGPASSWORD < /run/secrets/postgres_password; export PGPASSWORD; exec psql --host=127.0.0.1 --username=fcp_phase2_bootstrap --dbname=postgres --no-psqlrc -v ON_ERROR_STOP=1 -c "$1"'
        _backup.run(['docker','exec','fcp-p2-test-postgres_test-1','sh','-c',script,'restore-create',sql])

    def restore_database(self,dump):
        self.stage='restore-matched-database'
        script='IFS= read -r PGPASSWORD < /run/secrets/migration_password; export PGPASSWORD; exec pg_restore --host=127.0.0.1 --username=fcp_migrator --dbname="$1" --no-owner --exit-on-error'
        args=['docker','exec','-i','fcp-p2-test-postgres_test-1','sh','-c',script,'restore-new',self.marker['database']]
        result=subprocess.run(args,input=dump,capture_output=True,timeout=180)
        if result.returncode:raise BackupUnavailable()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,required=True)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--checkpoint-id',required=True)
    parser.add_argument('--verification-fixture',type=Path)
    options=parser.parse_args();target=None
    try:
        if str(UUID(options.checkpoint_id))!=options.checkpoint_id:raise BackupUnavailable()
        source=_backup.LocalCheckpointOperator(options.state)
        for variable,filename in [('FCP_ASSESSMENT_KEY_FILE','assessment_key'),('FCP_BACKUP_KEY_FILE','backup_key'),
                ('FCP_PRIVACY_MANIFEST_KEY_FILE','privacy_journal_key')]:os.environ[variable]=str(source.state/'secrets'/filename)
        _,key=load_local_keys();manifest_key()
        store=BackupDirectory(options.directory,key=key,environment=source.environment)
        package=store.open_checkpoint(options.checkpoint_id);metadata=package['metadata']
        with source.quiescent():
            target=NewRestoreTarget(source,metadata)
            target.create_database()
            storage=target.command('provision-storage')
            target.restore_database(package['db_dump'])
            objects=target.command('load-objects',{'metadata':metadata,'objects':{name:base64.b64encode(body).decode('ascii') for name,body in package['objects'].items()}})
            before=target.command('status')
            if before['ready']:raise BackupUnavailable()
            blocked=target.probe(before=True)
            args={'checkpoint_id':metadata['checkpoint_id'],'checkpoint_digest':metadata['checkpoint_digest'],
                'target_environment':target.marker['target_id']}
            document=source.observation('manifest',**args);witness=source.observation('witness')
            verify_current_manifest(document,source_environment=source.environment,current_state=witness,**args)
            replay=target.command('replay',{'manifest':document,'current_state':witness})
            latest=source.observation('witness')
            verify_current_manifest(document,source_environment=source.environment,current_state=latest,**args)
            # Deadline may have passed while database/object IO was underway.
            store.open_checkpoint(options.checkpoint_id)
            ready=target.command('finalize',{'manifest':document,'current_state':latest})
            verification=target.probe(fixture=options.verification_fixture)
            result={'target':target.marker['target_id'],'database':target.marker['database'],'state_directory':str(target.root),
                'checkpoint_id':metadata['checkpoint_id'],'checkpoint_digest':metadata['checkpoint_digest'],'storage':storage,
                'objects':objects,'replay':replay,'readiness':ready,'api_blocked_before':blocked,'verification':verification,'original_source_preserved':True,
                'post_checkpoint_synthetic_activity_discarded':True,'production_disaster_recovery':False}
            new_file(target.root/'completion.json',canonical_json(result))
        print(json.dumps(result,sort_keys=True));return 0
    except (BackupUnavailable,ContentEncryptionError,OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        result={'restore':'FAILED','private_readiness_not_established':True,'original_source_overwritten':False}
        if target is not None:
            result['new_target_for_diagnosis']=str(target.root);result['stage']=getattr(target,'stage','initialization')
            proof=target.root/'readiness.json'
            try:
                result['readiness_proof_was_created']=proof.exists()
                # Only this invocation's NEW target. Never remove an original
                # source marker or reuse/modify an existing target environment.
                proof.unlink(missing_ok=True)
                result['private_readiness_not_established']=not proof.exists()
            except OSError:result['private_readiness_not_established']='UNVERIFIED'
        if 'source' in locals() and getattr(source,'restoration_status',None):result['source_restoration']=source.restoration_status
        print(json.dumps(result),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())

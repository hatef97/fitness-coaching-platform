"""Host-only operational seam, including Windows ACLs and Docker-free expiry."""
import base64
from datetime import datetime,timedelta,timezone
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import importlib.util
from uuid import uuid4
import pytest

ROOT=Path(__file__).resolve().parents[2]
pytestmark=pytest.mark.skipif(not (ROOT/'scripts/phase2-backups.py').is_file(),reason='Host operator checkout required')


def test_host_expiry_removes_actual_archive_with_unavailable_docker_and_only_backup_key(tmp_path):
    from apps.assessments.backups import CheckpointCipher
    state=tmp_path/'state';state.mkdir();keys=state/'secrets';keys.mkdir()
    marker={'purpose':'phase2-isolated-synthetic-test','profile':'phase2-test','project':'fcp-p2-test',
        'database':'fcp_phase2_test','bucket':'fcp-phase2-private'}
    (state/'target.json').write_text(json.dumps(marker),encoding='utf-8')
    values={name:secrets.token_bytes(32) for name in ('assessment_key','backup_key','privacy_journal_key')}
    for name,value in values.items():(keys/name).write_text(base64.urlsafe_b64encode(value).decode().rstrip('='),encoding='ascii')
    root=tmp_path/'managed'
    args=[sys.executable,str(ROOT/'scripts/phase2-backups.py')]
    common=['--state',str(state),'--directory',str(root)]
    environment={**os.environ,'DOCKER_HOST':'npipe:////./pipe/fcp-intentionally-unavailable'}
    for name in tuple(environment):
        if name.startswith('DATABASE_'):environment.pop(name)
    initialized=subprocess.run(args+['initialize',*common],env=environment,capture_output=True,text=True)
    assert initialized.returncode==0,initialized.stderr
    checkpoint_id=str(uuid4())
    archive=CheckpointCipher(values['backup_key']).seal(checkpoint_id=checkpoint_id,environment='fcp-p2-test',
        created_at=datetime.now(timezone.utc)-timedelta(days=7,seconds=10),db_dump=b'Synthetic offline expiry fixture',objects={},deletions=[])
    target=root/f'checkpoint-{checkpoint_id}.fcpbackup';target.write_bytes(archive)
    unrelated=root/'professor-report.html';unrelated.write_text('Synthetic unrelated academic report',encoding='utf-8')
    (keys/'assessment_key').unlink();(keys/'privacy_journal_key').unlink() # Disposable generated test keys only.
    expired=subprocess.run(args+['age-out',*common],env=environment,capture_output=True,text=True)
    assert expired.returncode==0,expired.stderr
    assert json.loads(expired.stdout)['removed_count']==1 and not target.exists() and unrelated.exists()


@pytest.mark.skipif(os.name!='nt',reason='Windows discretionary ACL seam')
def test_backup_maintenance_refuses_a_directory_whose_acl_has_become_public(tmp_path):
    from apps.assessments.backup_files import BackupDirectory
    from apps.assessments.backups import BackupUnavailable
    root=tmp_path/'managed';store=BackupDirectory(root,key=secrets.token_bytes(32),environment='fcp-p2-test');store.initialize()
    env={**os.environ,'FCP_SYNTHETIC_ACL_TARGET':str(root)}
    script="""$ErrorActionPreference='Stop'
$acl = Get-Acl -LiteralPath $env:FCP_SYNTHETIC_ACL_TARGET
$sid = [Security.Principal.SecurityIdentifier]::new('S-1-1-0')
$rule = [Security.AccessControl.FileSystemAccessRule]::new($sid,'Read','ContainerInherit,ObjectInherit','None','Allow')
$acl.AddAccessRule($rule)
[IO.Directory]::SetAccessControl($env:FCP_SYNTHETIC_ACL_TARGET,$acl)
"""
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',script],env=env,capture_output=True)
    assert result.returncode==0
    with pytest.raises(BackupUnavailable):store.age_out()


@pytest.fixture
def controlled_operator(tmp_path,monkeypatch):
    module_spec=importlib.util.spec_from_file_location('phase2_backup_operator',ROOT/'scripts/phase2-backups.py')
    module=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(module)
    state=tmp_path/'source';state.mkdir()
    (state/'target.json').write_text(json.dumps({'purpose':'phase2-isolated-synthetic-test','profile':'phase2-test',
        'project':'fcp-p2-test','database':'fcp_phase2_test','bucket':'fcp-phase2-private'}),encoding='utf-8')
    for name in tuple(os.environ):
        if name.startswith('DATABASE_'):monkeypatch.delenv(name)
    return module,module.LocalCheckpointOperator(state)


@pytest.mark.parametrize('failure',['ambiguous-stop','first-restart','first-restart-os-error'])
def test_operator_restores_all_original_services_after_ambiguous_or_partial_docker_failure(controlled_operator,monkeypatch,failure):
    module,operator=controlled_operator
    running={'backend-id':True,'worker-id':True};calls=[]
    def docker(command,**kwargs):
        calls.append(command)
        if command[:2]==['docker','inspect']:
            identity=command[2];service='backend_browser' if identity=='backend-id' else 'phase2_worker'
            output=json.dumps([{'Config':{'Labels':{'com.docker.compose.service':service},'Image':'fcp-phase2-backend-test'},
                'State':{'Running':running[identity],'Health':{'Status':'healthy'}}}]).encode()
        elif command[:2]==['docker','ps']:output=b'backend-id\nworker-id\n'
        elif command[:2]==['docker','stop']:
            running[command[-1]]=False
            if failure=='ambiguous-stop':raise subprocess.TimeoutExpired(command,180)
            output=b''
        elif command[:2]==['docker','start']:
            if failure in ('first-restart','first-restart-os-error') and command[-1]=='backend-id':
                if failure=='first-restart-os-error':raise OSError('Synthetic process resource failure')
                return subprocess.CompletedProcess(command,1,b'',b'Synthetic Docker failure')
            running[command[-1]]=True;output=b''
        else:output=b''
        return subprocess.CompletedProcess(command,0,output,b'')
    monkeypatch.setattr(subprocess,'run',docker) # External Docker/OS boundary only.
    with pytest.raises((module.BackupUnavailable,subprocess.TimeoutExpired)):
        with operator.quiescent():pass
    assert running['worker-id'] is True
    if failure=='ambiguous-stop':assert running['backend-id'] is True
    else:assert ['docker','start','worker-id'] in calls


def test_only_one_operator_can_hold_source_maintenance_even_with_different_backup_directories(controlled_operator,monkeypatch):
    module,first=controlled_operator;second=module.LocalCheckpointOperator(first.state);calls=[]
    def docker(command,**kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(command,0,b'',b'')
    monkeypatch.setattr(subprocess,'run',docker) # No Docker daemon needed for this OS lock seam.
    with first.quiescent():
        previous=len(calls)
        with pytest.raises(module.BackupUnavailable):
            with second.quiescent():pytest.fail('Overlapping source maintenance was allowed')
        assert len(calls)==previous # Refuse before touching Docker/service state.

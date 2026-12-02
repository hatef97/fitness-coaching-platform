"""Host startup/preparation checks; Node tests do not run in backend-only image."""
import hashlib
import os
import secrets
from pathlib import Path
import subprocess
import sys

from cryptography.fernet import Fernet


def browser_environment(tmp_path):
    environment=os.environ.copy()
    for key in list(environment):
        if key.startswith(('DATABASE_','FCP_TEST_DATABASE_')):environment.pop(key)
    for variable in ['DATABASE_PASSWORD_FILE','DJANGO_SECRET_KEY_FILE','ADMIN_MFA_KEY_FILE']:
        path=tmp_path/variable
        path.write_bytes(Fernet.generate_key() if variable=='ADMIN_MFA_KEY_FILE' else secrets.token_bytes(64).hex().encode())
        environment[variable]=str(path)
    environment.update(FCP_ENVIRONMENT='test',FCP_PHASE2_PROFILE='phase2-test',FCP_DATA_ENVIRONMENT_ID='fcp-p2-test',
        DATABASE_HOST='postgres_test',DATABASE_NAME='fcp_phase2_test',DATABASE_USER='fcp_app',
        DJANGO_ALLOWED_HOSTS='localhost',DJANGO_CSRF_TRUSTED_ORIGINS='http://localhost:8089',
        FCP_TRUSTED_PROXY_IPS='172.29.196.2',FCP_PHONE_DEMO_ENABLED='0')
    return environment


def test_admin_browser_settings_enable_existing_admin_only_on_named_synthetic_target(tmp_path):
    backend=Path(__file__).resolve().parents[1]
    environment=browser_environment(tmp_path)
    code="import config.settings.phase2_browser as s; assert s.FCP_ADMIN_LOGIN_ENABLED is True; assert s.PHONE_DEMO.enabled is False"
    result=subprocess.run([sys.executable,'-c',code],cwd=backend,env=environment,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    environment['DATABASE_NAME']='fcp_development'
    denied=subprocess.run([sys.executable,'-c',code],cwd=backend,env=environment,capture_output=True,text=True)
    assert denied.returncode!=0 and 'ImproperlyConfigured' in denied.stderr


def test_browser_preparation_adds_separate_keys_and_never_replaces_existing_secrets(tmp_path):
    root=Path(__file__).resolve().parents[2]
    command=['node',str(root/'scripts/prepare-phase2-browser.mjs')]
    first=subprocess.run(command,cwd=tmp_path,capture_output=True)
    assert first.returncode==0,first.stderr.decode()
    directory=tmp_path/'.local/phase2-test/secrets'
    key=directory/'browser_admin_mfa_key'
    Fernet(key.read_bytes().strip())  # Real library compatibility, not a length-only claim.
    before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir()}
    repeated=subprocess.run(command,cwd=tmp_path,capture_output=True)
    assert repeated.returncode==0
    assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir()}
    contents_hidden=all(p.read_bytes().strip() not in first.stdout+repeated.stdout for p in directory.iterdir())
    assert contents_hidden
    key.write_bytes(b'controlled-invalid-synthetic-key')
    before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir()}
    denied=subprocess.run(command,cwd=tmp_path,capture_output=True)
    assert denied.returncode!=0
    assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir()}


def test_browser_preparation_refuses_missing_previously_initialized_keys(tmp_path):
    root=Path(__file__).resolve().parents[2]
    command=['node',str(root/'scripts/prepare-phase2-browser.mjs')]
    assert subprocess.run(command,cwd=tmp_path,capture_output=True).returncode==0
    directory=tmp_path/'.local/phase2-test/secrets'
    for name in ['browser_jwt_key','browser_limiter_pepper','browser_admin_mfa_key']:
        path=directory/name
        original=path.read_bytes()
        path.unlink()  # This new disposable test directory only.
        remaining={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir()}
        denied=subprocess.run(command,cwd=tmp_path,capture_output=True)
        assert denied.returncode!=0
        assert not path.exists()
        assert remaining=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir()}
        path.write_bytes(original)

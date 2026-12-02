"""Create new ignored synthetic credentials only; never prepare final storage."""
import base64
import json
import os
from pathlib import Path
import secrets


def main():
    root=Path(__file__).resolve().parents[4]
    assert (root/'AGENTS.md').is_file() and (root/'backend/uv.lock').is_file()
    local=root/'.local'
    if local.is_symlink():raise RuntimeError('Refusing linked private state')
    local.mkdir(exist_ok=True)
    project='fcp-silo-compat-'+secrets.token_hex(6)
    state=local/project;state.mkdir(mode=0o700);directory=state/'secrets';directory.mkdir(mode=0o700)
    for name in ['root_user','root_password','app_user','app_password','assessment_key','backup_key']:
        value=base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip('=') if name.endswith('_key') else secrets.token_hex(10 if name.endswith('_user') else 24)
        path=directory/name
        with path.open('x',encoding='ascii') as output:
            os.chmod(path,0o600);output.write(value)
    with (state/'target.json').open('x',encoding='utf-8') as output:
        json.dump({'purpose':'silo-ordinary-compatibility','project':project,'synthetic_only':True},output)
    with (state/'compose.env').open('x',encoding='utf-8') as output:
        output.write('COMPOSE_PROJECT_NAME='+project+'\nFCP_STATE_DIR="'+state.as_posix()+'"\nFCP_REPOSITORY_ROOT="'+root.as_posix()+'"\n')
    return {'project':project,'env_file':str(state/'compose.env'),'credentials':'New ignored files only; values not printed'}


if __name__=='__main__':print(json.dumps(main()))

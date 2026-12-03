"""Local restore readiness proof, separate from normal session/consent authority."""
from datetime import datetime
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
from uuid import UUID

from django.conf import settings

from .backups import canonical_json


READINESS_PURPOSE=b'hamghadam-local-restore-ready-v1\0'


def private_restore_ready():
    """Every new restored API request checks the operator-owned proof.

    The restore profile mounts its target state read-only in web. Manifest
    HMAC keys remain operator-only; the preserved Django secret authenticates
    this target-bound completion marker and durable command receipts. JWT keys
    are fresh, sessions are revoked and file epochs change independently.
    """
    target=os.environ.get('FCP_RESTORE_TARGET_ID')
    if not target:return not str(settings.DATABASES['default']['NAME']).startswith('fcp_p2_restore_')
    try:
        if not re.fullmatch(r'fcp-p2-restore-[a-f0-9]{32}',target):return False
        digest=os.environ['FCP_RESTORE_CHECKPOINT_DIGEST']
        if not re.fullmatch(r'[a-f0-9]{64}',digest):return False
        database=os.environ['FCP_RESTORE_DATABASE']
        if settings.DATABASES['default']['NAME']!=database:return False
        path=Path(os.environ['FCP_RESTORE_READINESS_FILE'])
        if path.is_symlink() or not path.is_file() or path.stat().st_size>8192:return False
        document=json.loads(path.read_bytes())
        if set(document)!={'claims','hmac_sha256'}:return False
        claims=document['claims']
        if set(claims)!={'version','target_environment','data_environment','database','checkpoint_id','checkpoint_digest',
                'privacy_revision','applied_at','private_access_ready'}:return False
        if type(claims['version']) is not int or claims['version']!=1 or claims['private_access_ready'] is not True:return False
        if (claims['target_environment'],claims['data_environment'],claims['database'],claims['checkpoint_digest'])!=(
                target,os.environ['FCP_DATA_ENVIRONMENT_ID'],database,digest):return False
        if (str(UUID(claims['checkpoint_id']))!=claims['checkpoint_id'] or claims['checkpoint_id']!=os.environ['FCP_RESTORE_CHECKPOINT_ID'] or
                not re.fullmatch(r'[a-f0-9]{64}',claims['privacy_revision'])):return False
        if datetime.fromisoformat(claims['applied_at']).utcoffset() is None:return False
        signature=hmac.new(settings.SECRET_KEY.encode(),READINESS_PURPOSE+canonical_json(claims),hashlib.sha256).hexdigest()
        return isinstance(document['hmac_sha256'],str) and hmac.compare_digest(signature,document['hmac_sha256'])
    except (OSError,ValueError,KeyError,TypeError,AttributeError):return False

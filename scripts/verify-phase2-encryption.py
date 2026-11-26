"""Mounted-key and transient JSONB roundtrip on the marked synthetic target."""
import json
from pathlib import Path
import sys
from uuid import uuid4

import psycopg
from psycopg.types.json import Jsonb
from phase2_test_target import EXPECTED, require_target


def main():
    require_target('/run/phase2-target.json')
    sys.path.insert(0, '/app')
    from apps.assessments.encryption import configured_cipher, ContentContext
    key_paths = [Path('/run/secrets/assessment_key'), Path('/run/secrets/backup_key')]
    originals = [path.read_bytes() for path in key_paths]
    cipher = configured_cipher()
    context = ContentContext(uuid4(), uuid4(), 'INITIAL', 1)
    schema = {'type': 'object', 'properties': {'goal': {'type': 'string'}}, 'required': ['goal'], 'additionalProperties': False}
    envelope = cipher.encrypt_json({'goal': 'Non-identifying synthetic goal'}, schema=schema, context=context)
    password = Path('/run/secrets/database_password').read_text().strip()
    with psycopg.connect(host='postgres_test', dbname=EXPECTED['database'], user='fcp_app', password=password, connect_timeout=5) as database:
        actual = database.execute("SELECT current_database(),current_user,shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()").fetchone()
        if actual != (EXPECTED['database'], 'fcp_app', 'fcp-phase2-isolated-v1'):
            raise ValueError('Wrong encryption test target')
        database.execute('CREATE TEMP TABLE phase2_encryption_probe (body jsonb) ON COMMIT DROP')
        database.execute('INSERT INTO phase2_encryption_probe(body) VALUES (%s)', [Jsonb(envelope)])
        stored = database.execute('SELECT body FROM phase2_encryption_probe').fetchone()[0]
        assert 'Non-identifying' not in json.dumps(stored)
        assert cipher.decrypt_json(stored, schema=schema, context=context) == {'goal': 'Non-identifying synthetic goal'}
    assert originals == [path.read_bytes() for path in key_paths]
    return {'mounted_original_keys_preserved': True, 'runtime_role_jsonb_roundtrip': True,
        'temporary_table_only': True, 'storage_used': False, 'assessment_models_not_claimed': True}


if __name__ == '__main__':
    try:
        print(json.dumps(main(), sort_keys=True))
    except Exception as error:
        print(json.dumps({'error': type(error).__name__, 'verification': 'failed'}))
        sys.exit(1)

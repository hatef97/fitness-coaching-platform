from uuid import uuid4
from dataclasses import replace
import base64
import json
import secrets

import pytest


def test_validated_assessment_json_roundtrips_and_has_no_plaintext_envelope():
    import json
    from apps.assessments.encryption import AssessmentCipher, ContentContext
    schema = {'type': 'object', 'properties': {'goal': {'type': 'string'}},
        'required': ['goal'], 'additionalProperties': False}
    context = ContentContext(engagement_id=uuid4(), section_id=uuid4(), kind='INITIAL', revision=1)
    cipher = AssessmentCipher(key=b'k'*32, environment='synthetic-phase2-test')
    envelope = cipher.encrypt_json({'goal': 'Synthetic fitness goal'}, schema=schema, context=context)
    assert 'Synthetic fitness goal' not in json.dumps(envelope)
    assert envelope['alg'] == 'A256GCM' and envelope['schema_version'] == 1
    assert cipher.decrypt_json(envelope, schema=schema, context=context) == {'goal': 'Synthetic fitness goal'}


def encryption_fixture():
    from apps.assessments.encryption import AssessmentCipher, ContentContext
    context = ContentContext(engagement_id=uuid4(), section_id=uuid4(), kind='SENSITIVE', revision=1)
    cipher = AssessmentCipher(key=b'k'*32, environment='synthetic-phase2-test')
    schema = {'type': 'object', 'properties': {'limitation': {'type': 'string'}}, 'additionalProperties': False}
    payload = {'limitation': 'Synthetic non-identifying limitation'}
    return cipher, context, schema, payload


def test_nonce_is_fresh_and_authenticated_fields_detect_changed_content():
    from apps.assessments.encryption import ContentEncryptionError
    cipher, context, schema, payload = encryption_fixture()
    first = cipher.encrypt_json(payload, schema=schema, context=context)
    second = cipher.encrypt_json(payload, schema=schema, context=context)
    assert first['nonce'] != second['nonce'] and first['ciphertext'] != second['ciphertext']
    changed = base64.urlsafe_b64decode(first['ciphertext']+'='*(-len(first['ciphertext'])%4))
    corrupted = bytes([changed[0] ^ 1]) + changed[1:]
    with pytest.raises(ContentEncryptionError, match='^PRIVATE_CONTENT_UNAVAILABLE$'):
        cipher.decrypt_json({**first, 'ciphertext': base64.urlsafe_b64encode(corrupted).decode().rstrip('=')}, schema=schema, context=context)


@pytest.mark.parametrize('change', ['engagement_id', 'section_id', 'kind', 'revision', 'environment', 'key'])
def test_other_scope_environment_or_key_cannot_decrypt(change):
    from apps.assessments.encryption import AssessmentCipher, ContentEncryptionError
    cipher, context, schema, payload = encryption_fixture()
    envelope = cipher.encrypt_json(payload, schema=schema, context=context)
    if change in {'engagement_id', 'section_id'}:
        context = replace(context, **{change: uuid4()})
    elif change == 'kind': context = replace(context, kind='INITIAL')
    elif change == 'revision': context = replace(context, revision=2)
    elif change == 'environment': cipher = AssessmentCipher(key=b'k'*32, environment='another-test-environment')
    else: cipher = AssessmentCipher(key=b'x'*32, environment='synthetic-phase2-test')
    with pytest.raises(ContentEncryptionError):
        cipher.decrypt_json(envelope, schema=schema, context=context)


@pytest.mark.parametrize('change', [{'alg': 'none'}, {'kid': 'another-key'}, {'nonce': 'a'},
    {'schema_version': True}, {'ciphertext': 'invalid$'}, {'unexpected': 'value'}])
def test_malformed_envelopes_fail_closed(change):
    from apps.assessments.encryption import ContentEncryptionError
    cipher, context, schema, payload = encryption_fixture()
    envelope = cipher.encrypt_json(payload, schema=schema, context=context)
    with pytest.raises(ContentEncryptionError):
        cipher.decrypt_json({**envelope, **change}, schema=schema, context=context)


def test_schema_rejected_content_and_logs_do_not_disclose_values(caplog):
    from apps.assessments.encryption import ContentEncryptionError
    cipher, context, schema, payload = encryption_fixture()
    with pytest.raises(ContentEncryptionError) as result:
        cipher.encrypt_json({'unknown': payload['limitation']}, schema=schema, context=context)
    assert payload['limitation'] not in str(result.value) + caplog.text
    envelope = cipher.encrypt_json(payload, schema=schema, context=context)
    with pytest.raises(ContentEncryptionError):
        cipher.decrypt_json(envelope, schema={'type': 'array'}, context=context)


def test_file_content_is_bound_to_current_attachment_and_cannot_be_read_as_assessment_json():
    from apps.assessments.encryption import ContentEncryptionError
    cipher, context, schema, payload = encryption_fixture()
    context = replace(context, attachment_id=uuid4())
    content = b'Non-identifying synthetic processed file bytes'
    envelope = cipher.encrypt_file(content, context=context)
    assert cipher.decrypt_file(envelope, context=context) == content
    with pytest.raises(ContentEncryptionError):
        cipher.decrypt_file(envelope, context=replace(context, attachment_id=uuid4()))
    with pytest.raises(ContentEncryptionError):
        cipher.decrypt_json(envelope, schema=schema, context=context)


def test_oversized_payloads_and_files_are_rejected_before_encryption():
    from apps.assessments.encryption import ContentEncryptionError, MAX_FILE_BYTES
    cipher, context, schema, _ = encryption_fixture()
    with pytest.raises(ContentEncryptionError):
        cipher.encrypt_json({'limitation': 'x'*16384}, schema=schema, context=context)
    with pytest.raises(ContentEncryptionError):
        cipher.encrypt_file(b'x'*(MAX_FILE_BYTES+1), context=replace(context, attachment_id=uuid4()))


def test_local_original_data_and_backup_keys_are_separate_and_never_regenerated(tmp_path):
    from apps.assessments.encryption import configured_cipher, ContentEncryptionError
    data, backup, admin = [tmp_path/name for name in ['assessment_key', 'backup_key', 'admin_key']]
    for path in (data, backup, admin):path.write_text(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip('='))
    before = {p: p.read_bytes() for p in (data, backup, admin)}
    environment = {'FCP_ASSESSMENT_KEY_FILE': str(data), 'FCP_BACKUP_KEY_FILE': str(backup), 'FCP_DATA_ENVIRONMENT_ID': 'synthetic-test'}
    configured_cipher(environment)
    assert before == {p: p.read_bytes() for p in before}
    backup.unlink()
    with pytest.raises(ContentEncryptionError):configured_cipher(environment)
    assert not backup.exists() and data.read_bytes() == before[data] and admin.read_bytes() == before[admin]
    backup.write_bytes(data.read_bytes())
    with pytest.raises(ContentEncryptionError):configured_cipher(environment)

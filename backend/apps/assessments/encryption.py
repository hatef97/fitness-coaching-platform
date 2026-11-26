"""Small authenticated envelope for application-controlled assessment content.

Callers own authorization, schema selection and validated-file processing. This
module never logs payloads, generates persistent keys, or performs storage IO.
"""
import base64
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
from uuid import UUID

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from django.views.decorators.debug import sensitive_variables
from jsonschema import Draft202012Validator, SchemaError, ValidationError


MAX_JSON_BYTES = 16384
MAX_FILE_BYTES = 10 * 1024 * 1024


class ContentEncryptionError(Exception):
    """Safe public failure code; never include ciphertext, key or medical value."""

    def __init__(self):
        super().__init__('PRIVATE_CONTENT_UNAVAILABLE')


@dataclass(frozen=True)
class ContentContext:
    engagement_id: UUID
    section_id: UUID
    kind: str
    revision: int
    attachment_id: UUID | None = None


def _encode(value):
    return base64.urlsafe_b64encode(value).decode('ascii').rstrip('=')


def _decode(value, maximum):
    if not isinstance(value, str) or len(value) > maximum or not re.fullmatch(r'[A-Za-z0-9_-]+', value):
        raise ContentEncryptionError()
    try:
        return base64.b64decode(value + '=' * (-len(value) % 4), altchars=b'-_', validate=True)
    except ValueError:
        raise ContentEncryptionError() from None


class AssessmentCipher:
    @sensitive_variables()
    def __init__(self, *, key, environment):
        if not isinstance(key, bytes) or len(key) != 32 or not isinstance(environment, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}', environment):
            raise ContentEncryptionError()
        self._cipher = AESGCM(key)
        self.environment = environment

    def _aad(self, context, purpose):
        try:
            if (context.kind not in {'INITIAL', 'SENSITIVE', 'PRIVATE_REASON'} or
                    type(context.revision) is not int or context.revision < 0 or
                    (purpose == 'file' and (context.kind != 'SENSITIVE' or context.attachment_id is None))):
                raise ValueError
            values = {'environment': self.environment, 'engagement': str(UUID(str(context.engagement_id))),
                'section': str(UUID(str(context.section_id))), 'kind': context.kind, 'revision': context.revision,
                'purpose': purpose, 'attachment': str(UUID(str(context.attachment_id))) if context.attachment_id else None}
            return json.dumps(values, sort_keys=True, separators=(',', ':')).encode('ascii')
        except (ValueError, TypeError, AttributeError):
            raise ContentEncryptionError() from None

    @sensitive_variables()
    def _encrypt(self, content, *, context, purpose, maximum):
        if not isinstance(content, bytes) or len(content) > maximum:
            raise ContentEncryptionError()
        nonce = os.urandom(12)
        encrypted = self._cipher.encrypt(nonce, content, self._aad(context, purpose))
        return {'alg': 'A256GCM', 'kid': 'data-v1', 'nonce': _encode(nonce),
            'ciphertext': _encode(encrypted), 'schema_version': 1}

    @sensitive_variables()
    def _decrypt(self, envelope, *, context, purpose, maximum):
        if (not isinstance(envelope, dict) or set(envelope) != {'alg', 'kid', 'nonce', 'ciphertext', 'schema_version'} or
                envelope['alg'] != 'A256GCM' or envelope['kid'] != 'data-v1' or type(envelope['schema_version']) is not int or envelope['schema_version'] != 1):
            raise ContentEncryptionError()
        nonce = _decode(envelope['nonce'], 16)
        ciphertext = _decode(envelope['ciphertext'], ((maximum + 16 + 2) // 3) * 4)
        if len(nonce) != 12 or not 16 <= len(ciphertext) <= maximum + 16:
            raise ContentEncryptionError()
        try:
            return self._cipher.decrypt(nonce, ciphertext, self._aad(context, purpose))
        except (InvalidTag, ValueError):
            raise ContentEncryptionError() from None

    @sensitive_variables()
    def encrypt_json(self, payload, *, schema, context):
        try:
            Draft202012Validator.check_schema(schema)
            Draft202012Validator(schema).validate(payload)
            content = json.dumps(payload, allow_nan=False, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
        except (SchemaError, ValidationError, ValueError, TypeError, UnicodeError):
            raise ContentEncryptionError() from None
        return self._encrypt(content, context=context, purpose='json', maximum=MAX_JSON_BYTES)

    @sensitive_variables()
    def decrypt_json(self, envelope, *, schema, context):
        content = self._decrypt(envelope, context=context, purpose='json', maximum=MAX_JSON_BYTES)
        try:
            payload = json.loads(content)
            Draft202012Validator.check_schema(schema)
            Draft202012Validator(schema).validate(payload)
            return payload
        except (SchemaError, ValidationError, ValueError, TypeError, UnicodeError):
            raise ContentEncryptionError() from None

    @sensitive_variables()
    def encrypt_file(self, validated_bytes, *, context):
        return self._encrypt(validated_bytes, context=context, purpose='file', maximum=MAX_FILE_BYTES)

    @sensitive_variables()
    def decrypt_file(self, envelope, *, context):
        return self._decrypt(envelope, context=context, purpose='file', maximum=MAX_FILE_BYTES)


@sensitive_variables()
def load_local_keys(environment=None):
    """Read originals only; missing keys require recovery, never regeneration."""
    environment = os.environ if environment is None else environment
    try:
        paths = [Path(environment[name]).resolve() for name in ('FCP_ASSESSMENT_KEY_FILE', 'FCP_BACKUP_KEY_FILE')]
        admin_path = environment.get('ADMIN_MFA_KEY_FILE')
        if paths[0] == paths[1] or (admin_path and Path(admin_path).resolve() in paths):
            raise ContentEncryptionError()
        data = Path(environment['FCP_ASSESSMENT_KEY_FILE']).read_text(encoding='ascii').strip()
        backup = Path(environment['FCP_BACKUP_KEY_FILE']).read_text(encoding='ascii').strip()
        data_key, backup_key = _decode(data.rstrip('='), 43), _decode(backup.rstrip('='), 43)
        if len(data_key) != 32 or len(backup_key) != 32 or data_key == backup_key:
            raise ContentEncryptionError()
        return data_key, backup_key
    except (KeyError, OSError, UnicodeError, TypeError, ValueError):
        raise ContentEncryptionError() from None


@sensitive_variables()
def configured_cipher(environment=None):
    environment = os.environ if environment is None else environment
    data_key, _ = load_local_keys(environment)
    return AssessmentCipher(key=data_key, environment=environment.get('FCP_DATA_ENVIRONMENT_ID', ''))

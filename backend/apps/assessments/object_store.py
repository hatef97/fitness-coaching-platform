"""Private encrypted-object IO. Domain services own current authorization.

No public URLs, bucket administration, credentials in errors or database work.
Deletion returns observed absence, never a promise about an unfinished writer.
"""
from io import BytesIO
import os
from pathlib import Path
import re
from uuid import UUID

from django.views.decorators.debug import sensitive_variables
from minio import Minio
from minio.error import S3Error
import urllib3

MAX_STORED_BYTES = 16 * 1024 * 1024  # Includes the 10MiB file's AEAD/JSON envelope.


class PrivateStorageUnavailable(Exception):
    def __init__(self):
        super().__init__('PRIVATE_STORAGE_UNAVAILABLE')


class PrivateObjectStore:
    def __init__(self, client, *, bucket, environment):
        if not re.fullmatch(r'[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]', bucket):
            raise PrivateStorageUnavailable()
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', environment):
            raise PrivateStorageUnavailable()
        self.client, self.bucket, self.environment = client, bucket, environment

    def object_key(self, engagement_id, attachment_id):
        return f'{self.environment}/{UUID(str(engagement_id))}/{UUID(str(attachment_id))}'

    def _checked_key(self, key):
        try:
            environment, engagement, attachment = key.split('/')
            if environment != self.environment or self.object_key(engagement, attachment) != key:
                raise ValueError()
            return key
        except (ValueError, TypeError, AttributeError):
            raise PrivateStorageUnavailable() from None

    @sensitive_variables()
    def put(self, key, ciphertext):
        key = self._checked_key(key)
        if not isinstance(ciphertext, bytes) or not 0 < len(ciphertext) <= MAX_STORED_BYTES:
            raise PrivateStorageUnavailable()
        try:
            self.client.put_object(self.bucket, key, BytesIO(ciphertext), len(ciphertext),
                content_type='application/octet-stream', num_parallel_uploads=1)
        except Exception:
            # A timeout is uncertain: callers must retain cleanup responsibility.
            raise PrivateStorageUnavailable() from None

    @sensitive_variables()
    def get(self, key):
        key = self._checked_key(key)
        response = None
        try:
            response = self.client.get_object(self.bucket, key)
            content = response.read(MAX_STORED_BYTES + 1)
            if len(content) > MAX_STORED_BYTES:
                raise PrivateStorageUnavailable()
            return content
        except S3Error as error:
            if error.code == 'NoSuchKey':
                return None
            raise PrivateStorageUnavailable() from None
        except Exception:
            raise PrivateStorageUnavailable() from None
        finally:
            if response is not None:
                response.close()
                response.release_conn()

    def list_keys(self, engagement_id, *, after_key=None, include_versions=False):
        prefix = f'{self.environment}/{UUID(str(engagement_id))}/'
        if after_key is not None and not self._checked_key(after_key).startswith(prefix):
            raise PrivateStorageUnavailable()
        try:
            for item in self.client.list_objects(self.bucket, prefix=prefix, recursive=True,start_after=after_key,include_version=include_versions):
                yield self._checked_key(item.object_name)
        except Exception:
            raise PrivateStorageUnavailable() from None

    def remove_all_versions(self, key):
        key = self._checked_key(key)
        try:
            versions = list(self.client.list_objects(self.bucket, prefix=key, recursive=True, include_version=True))
            for item in versions:
                if item.object_name == key:
                    self.client.remove_object(self.bucket, key, version_id=item.version_id)
            # Deleting an absent non-versioned key is harmless and repeatable.
            if not versions:
                self.client.remove_object(self.bucket, key)
            remaining = self.client.list_objects(self.bucket, prefix=key, recursive=True, include_version=True)
            return not any(item.object_name == key for item in remaining) and self.get(key) is None
        except Exception:
            raise PrivateStorageUnavailable() from None


class MaintenanceObjectStore(PrivateObjectStore):
    """Operator only: pinned minio7.2.20 low-level S3 multipart methods.

    The SDK exposes no public incomplete-upload listing. Keep this small pinned
    compatibility seam separate from the unprivileged application adapter.
    """
    def incomplete_keys(self,engagement_id,*,limit=100):
        prefix=f'{self.environment}/{UUID(str(engagement_id))}/'
        if type(limit) is not int or not 1<=limit<=500:raise PrivateStorageUnavailable()
        try:
            # This pinned SILO returns uploads for an exact object prefix, but
            # not a directory prefix. A bounded operator-only bucket listing is
            # filtered before returning identifiers or attempting any deletion.
            result=self.client._list_multipart_uploads(self.bucket,max_uploads=limit)
            return [self._checked_key(upload.object_name) for upload in result.uploads
                if upload.object_name.startswith(prefix)],result.is_truncated
        except Exception:raise PrivateStorageUnavailable() from None

    def abort_incomplete(self,key):
        key=self._checked_key(key)
        try:
            # Bounded one page. More uploads remain pending, never inferred gone.
            result=self.client._list_multipart_uploads(self.bucket,prefix=key,max_uploads=100)
            for upload in result.uploads:
                if upload.object_name==key:
                    self.client._abort_multipart_upload(self.bucket,key,upload.upload_id)
            result=self.client._list_multipart_uploads(self.bucket,prefix=key,max_uploads=1)
            return not result.is_truncated and not any(upload.object_name==key for upload in result.uploads)
        except Exception:raise PrivateStorageUnavailable() from None


def configured_maintenance_store(environment=None):
    environment=dict(os.environ if environment is None else environment)
    try:
        environment['FCP_STORAGE_ACCESS_KEY_FILE']=environment['FCP_STORAGE_MAINTENANCE_ACCESS_KEY_FILE']
        environment['FCP_STORAGE_SECRET_KEY_FILE']=environment['FCP_STORAGE_MAINTENANCE_SECRET_KEY_FILE']
        base=configured_object_store(environment)
        return MaintenanceObjectStore(base.client,bucket=base.bucket,environment=base.environment)
    except Exception:raise PrivateStorageUnavailable() from None


@sensitive_variables()
def configured_object_store(environment=None):
    environment = os.environ if environment is None else environment
    try:
        endpoint = environment['FCP_STORAGE_ENDPOINT']
        if not re.fullmatch(r'[A-Za-z0-9.-]+:[0-9]{1,5}', endpoint):
            raise ValueError()
        tls = environment['FCP_STORAGE_TLS']
        if tls not in {'0', '1'}:
            raise ValueError()
        access = Path(environment['FCP_STORAGE_ACCESS_KEY_FILE']).read_text(encoding='ascii').strip()
        secret = Path(environment['FCP_STORAGE_SECRET_KEY_FILE']).read_text(encoding='ascii').strip()
        client = Minio(endpoint, access_key=access, secret_key=secret, secure=tls == '1', region='us-east-1',
            http_client=urllib3.PoolManager(timeout=urllib3.Timeout(connect=3, read=10), retries=False))
        return PrivateObjectStore(client, bucket=environment['FCP_STORAGE_BUCKET'],
            environment=environment['FCP_DATA_ENVIRONMENT_ID'])
    except Exception:
        raise PrivateStorageUnavailable() from None

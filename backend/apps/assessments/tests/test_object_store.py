"""Required real private S3 integration; skips never establish acceptance."""
import os
from uuid import uuid4

import pytest

pytestmark=pytest.mark.skipif(os.environ.get('FCP_STORAGE_TEST')!='1',reason='Requires real isolated approved SILO')


def test_real_private_store_roundtrip_and_observed_all_version_absence():
    from apps.assessments.object_store import configured_object_store
    assert os.environ.get('FCP_DATA_ENVIRONMENT_ID')=='fcp-p2-test'
    store=configured_object_store();engagement_id=uuid4();file_id=uuid4()
    key=store.object_key(engagement_id,file_id)
    payload=b'controlled synthetic ciphertext-shaped bytes'
    store.put(key,payload)
    assert store.get(key)==payload
    assert key in list(store.list_keys(engagement_id))
    assert store.remove_all_versions(key) is True
    assert store.get(key) is None
    assert key not in list(store.list_keys(engagement_id))
    assert store.remove_all_versions(key) is True


def test_runtime_identity_cannot_administer_buckets_or_write_outside_its_namespace():
    from io import BytesIO
    from minio.error import S3Error
    from apps.assessments.object_store import configured_object_store
    store=configured_object_store()
    for action in [lambda:store.client.make_bucket('unauthorized-synthetic-'+uuid4().hex),
            lambda:store.client.put_object(store.bucket,'another-environment/synthetic',BytesIO(b'synthetic'),9)]:
        with pytest.raises(S3Error) as denied:action()
        assert denied.value.code=='AccessDenied'


def test_store_rejects_noncanonical_keys_cross_environment_and_oversize_payloads():
    from apps.assessments.object_store import configured_object_store,PrivateStorageUnavailable,MAX_STORED_BYTES
    store=configured_object_store();engagement=uuid4();attachment=uuid4()
    for key in ['another-environment/'+str(engagement)+'/'+str(attachment),'fcp-p2-test/../secret',
            'fcp-p2-test/'+str(engagement)+'/'+str(attachment)+'/extra']:
        with pytest.raises(PrivateStorageUnavailable):store.get(key)
    with pytest.raises(PrivateStorageUnavailable):store.put(store.object_key(engagement,attachment),b'x'*(MAX_STORED_BYTES+1))

"""Ordinary authenticated size/persistence check; not file-validation acceptance."""
import json
import os
from io import BytesIO
from pathlib import Path
import re
from uuid import uuid4

from apps.assessments.encryption import AssessmentCipher,ContentContext
from check import sdk,secret,BUCKET,download,missing
import base64


def main():
    project=os.environ.get('FCP_COMPAT_PROJECT','')
    assert re.fullmatch(r'fcp-silo-compat-[a-f0-9]{12}',project)
    assert json.loads(Path('/proof/target.json').read_text())=={'purpose':'silo-ordinary-compatibility','project':project,'synthetic_only':True}
    assert not any(os.environ.get(k) for k in ['DATABASE_URL','DATABASE_HOST','DATABASE_NAME','MINIO_ENDPOINT'])
    # No bootstrap here: the original bucket and scoped identity must survive.
    store=sdk('storage');assert store.bucket_exists(BUCKET)
    assert sdk('recovery').bucket_exists(BUCKET)
    plaintext=b'x'*(10*1024*1024)
    cipher=AssessmentCipher(key=base64.urlsafe_b64decode(secret('assessment_key')+'='),environment=project)
    context=ContentContext(uuid4(),uuid4(),'SENSITIVE',1,uuid4())
    body=json.dumps(cipher.encrypt_file(plaintext,context=context)).encode('ascii')
    key='synthetic-size/'+uuid4().hex
    store.put_object(BUCKET,key,BytesIO(body),len(body),part_size=5*1024*1024,num_parallel_uploads=1)
    retrieved=download(store,BUCKET,key)
    assert retrieved==body and cipher.decrypt_file(json.loads(retrieved),context=context)==plaintext
    store.remove_object(BUCKET,key);assert missing(store,BUCKET,key)
    assert list(store.list_objects(BUCKET,prefix=key,include_version=True))==[]
    return {'bucket_and_scoped_identity_survive_restart':True,'plaintext_bytes':len(plaintext),
        'stored_envelope_bytes':len(body),'normal_sdk_multipart_roundtrip':True,'deleted_object_absent':True,
        'limitation':'Synthetic opaque size proof; not validation of a 10MiB JPEG/PNG/PDF or Django upload quota acceptance'}


if __name__=='__main__':
    try:print(json.dumps(main(),sort_keys=True))
    except Exception as error:
        print(json.dumps({'verification':'failed','error_type':type(error).__name__}))
        raise SystemExit(1)

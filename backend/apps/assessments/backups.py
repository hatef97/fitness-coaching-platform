"""Local matched-checkpoint backup contract; no production recovery promise."""
from datetime import datetime,timedelta
from io import BytesIO
import hashlib
import json
import os
import re
from uuid import UUID
from zipfile import ZipFile,ZIP_STORED,BadZipFile

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from django.views.decorators.debug import sensitive_variables

from apps.engagements.policy import BACKUP_MAX_AGE_AFTER_DELETION_DAYS


class BackupUnavailable(Exception):
    def __init__(self):super().__init__('BACKUP_UNAVAILABLE')


def canonical_json(value):
    def encoded(item):
        if isinstance(item,datetime) and item.utcoffset() is not None:return item.isoformat(timespec='microseconds')
        if isinstance(item,UUID):return str(item)
        raise ValueError('Unsupported checkpoint metadata')
    return json.dumps(value,ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(',',':'),default=encoded).encode('ascii')


def checkpoint_expiry(*,created_at,deletions):
    """Builder supplies verified coverage, not an operator exclusion checkbox."""
    try:
        if not isinstance(created_at,datetime) or created_at.utcoffset() is None:raise ValueError()
        duration=timedelta(days=BACKUP_MAX_AGE_AFTER_DELETION_DAYS)
        expiry=created_at+duration
        for item in deletions:
            if type(item['db_excluded']) is not bool or type(item['objects_excluded']) is not bool:raise ValueError()
            effective=item['effective_deletion_at']
            if not isinstance(effective,datetime) or effective.utcoffset() is None or effective>created_at:raise ValueError()
            if item['db_excluded'] and item['objects_excluded']:continue
            expiry=min(expiry,effective+duration)
        if expiry<=created_at:raise ValueError()
        return expiry
    except (KeyError,TypeError,AttributeError,ValueError,OverflowError):raise BackupUnavailable() from None


MAGIC=b'HAMGHADAM-BACKUP-1\0'


def checked_object_key(key,environment):
    parts=key.split('/')
    if len(parts)!=3 or parts[0]!=environment or str(UUID(parts[1]))!=parts[1] or str(UUID(parts[2]))!=parts[2]:raise ValueError()


class CheckpointCipher:
    """Authenticated in-memory codec for controlled local demonstration data.

    Acquisition, current-source proof, restricted file IO and physical age-out
    belong to the operator workflow; the codec never claims those occurred.
    """
    @sensitive_variables()
    def __init__(self,key):
        if not isinstance(key,bytes) or len(key)!=32:raise BackupUnavailable()
        self._cipher=AESGCM(key)

    @sensitive_variables()
    def seal(self,*,checkpoint_id,environment,created_at,db_dump,objects,deletions):
        try:
            if str(UUID(checkpoint_id))!=checkpoint_id or not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',environment):raise ValueError()
            if not isinstance(db_dump,bytes) or not db_dump:raise ValueError()
            expiry=checkpoint_expiry(created_at=created_at,deletions=deletions)
            meta={'checkpoint_id':checkpoint_id,'environment':environment,'created_at':created_at.isoformat(timespec='microseconds'),
                'expires_at':expiry.isoformat(timespec='microseconds'),'deletions':deletions,'objects':[],
                'db_sha256':hashlib.sha256(db_dump).hexdigest()}
            stream=BytesIO()
            with ZipFile(stream,'w',compression=ZIP_STORED) as archive:
                archive.writestr('db.dump',db_dump)
                for index,(key,body) in enumerate(sorted(objects.items())):
                    checked_object_key(key,environment)
                    if not isinstance(body,bytes) or not body:raise ValueError()
                    path=f'objects/{index}.bin';archive.writestr(path,body)
                    meta['objects'].append({'key':key,'path':path,'size':len(body),'sha256':hashlib.sha256(body).hexdigest()})
                archive.writestr('checkpoint.json',canonical_json(meta))
            payload=stream.getvalue()
            header=canonical_json({'format':1,'checkpoint_id':checkpoint_id,'environment':environment,
                'created_at':meta['created_at'],'expires_at':meta['expires_at'],'checkpoint_digest':hashlib.sha256(payload).hexdigest()})
            prefix=MAGIC+len(header).to_bytes(4,'big')+header;nonce=os.urandom(12)
            return prefix+nonce+self._cipher.encrypt(nonce,payload,prefix)
        except (KeyError,TypeError,AttributeError,ValueError,OverflowError):raise BackupUnavailable() from None

    @sensitive_variables()
    def _verified(self,data,environment):
        try:
            if not isinstance(data,bytes) or not data.startswith(MAGIC):raise ValueError()
            offset=len(MAGIC);size=int.from_bytes(data[offset:offset+4],'big');offset+=4
            if not 1<=size<=16384 or len(data)<offset+size+28:raise ValueError()
            header=json.loads(data[offset:offset+size]);offset+=size;prefix=data[:offset]
            payload=self._cipher.decrypt(data[offset:offset+12],data[offset+12:],prefix)
            if set(header)!={'format','checkpoint_id','environment','created_at','expires_at','checkpoint_digest'} or type(header['format']) is not int or header['format']!=1:raise ValueError()
            if header['environment']!=environment or hashlib.sha256(payload).hexdigest()!=header['checkpoint_digest']:raise ValueError()
            if str(UUID(header['checkpoint_id']))!=header['checkpoint_id'] or not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',environment):raise ValueError()
            with ZipFile(BytesIO(payload),'r') as archive:
                if any(row.compress_type!=ZIP_STORED for row in archive.infolist()):raise ValueError()
                meta=json.loads(archive.read('checkpoint.json'))
                if set(meta)!={'checkpoint_id','environment','created_at','expires_at','deletions','objects','db_sha256'}:raise ValueError()
                if any(meta[key]!=header[key] for key in ('checkpoint_id','environment','created_at','expires_at')):raise ValueError()
                coverage=[{**row,'effective_deletion_at':datetime.fromisoformat(row['effective_deletion_at']) if row['effective_deletion_at'] else None} for row in meta['deletions']]
                if checkpoint_expiry(created_at=datetime.fromisoformat(meta['created_at']),deletions=coverage)!=datetime.fromisoformat(meta['expires_at']):raise ValueError()
                names={'db.dump','checkpoint.json'};objects={}
                for index,row in enumerate(meta['objects']):
                    if set(row)!={'key','path','size','sha256'} or row['path']!=f'objects/{index}.bin':raise ValueError()
                    checked_object_key(row['key'],environment)
                    if row['key'] in objects:raise ValueError()
                    body=archive.read(row['path']);names.add(row['path'])
                    if len(body)!=row['size'] or hashlib.sha256(body).hexdigest()!=row['sha256']:raise ValueError()
                    objects[row['key']]=body
                if len(archive.infolist())!=len(names) or set(archive.namelist())!=names or any(row.compress_type!=ZIP_STORED for row in archive.infolist()):raise ValueError()
                db_dump=archive.read('db.dump')
                if hashlib.sha256(db_dump).hexdigest()!=meta['db_sha256']:raise ValueError()
            meta['checkpoint_digest']=header['checkpoint_digest']
            return {'metadata':meta,'db_dump':db_dump,'objects':objects}
        except (KeyError,TypeError,AttributeError,ValueError,OverflowError,InvalidTag,BadZipFile,RuntimeError):raise BackupUnavailable() from None

    @sensitive_variables()
    def open(self,data,*,environment,now):
        package=self._verified(data,environment)
        try:
            if (not isinstance(now,datetime) or now.utcoffset() is None or now<datetime.fromisoformat(package['metadata']['created_at']) or
                    now>=datetime.fromisoformat(package['metadata']['expires_at'])):raise ValueError()
            return package
        except (TypeError,ValueError):raise BackupUnavailable() from None

    @sensitive_variables()
    def inspect(self,data,*,environment):
        """Authenticated expiry metadata only; not a private-data restore API."""
        return self._verified(data,environment)['metadata']

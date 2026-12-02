"""Bound the body before Django spools it; protected processing stays in views.

At most two upload requests per ASGI process, each with a 10MiB file plus
64KiB multipart overhead. Django's body and parsed file copies use tmpfs.
"""
import asyncio
import json
import os
from pathlib import Path
import re

JSON_BODY_BYTES=16384
MAX_FILE_BYTES=10*1024*1024
UPLOAD_BODY_BYTES=MAX_FILE_BYTES+64*1024
UPLOAD_CONCURRENCY=2
BODY_TIMEOUT_SECONDS=30
UPLOAD_PATH=re.compile(r'^/api/v1/engagements/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/assessment-files/$')


def configured_uploads_enabled():
    if os.environ.get('FCP_PRIVATE_UPLOADS_ENABLED')!='1':return False
    # Opt-in only on the documented Linux-container tmpfs profile. Refuse an
    # ordinary disk-backed /tmp; never silently persist temporary medical files.
    mounts=Path('/proc/self/mountinfo').read_text(encoding='ascii').splitlines()
    if (os.environ.get('TMPDIR')!='/tmp' or
            not any(line.split()[4]=='/tmp' and ' - tmpfs ' in line for line in mounts)):
        raise RuntimeError('Private uploads require the bounded tmpfs profile.')
    stats=os.statvfs('/tmp')
    if not 0<stats.f_blocks*stats.f_frsize<=64*1024*1024:
        raise RuntimeError('Private upload tmpfs exceeds its approved bound.')
    return True


def assessment_upload(method,path,content_type):
    return method=='POST' and UPLOAD_PATH.fullmatch(path) is not None and content_type.split(';',1)[0].strip().lower()=='multipart/form-data'


class BoundedRequestBody:
    def __init__(self,application,*,upload_concurrency=UPLOAD_CONCURRENCY,body_timeout=BODY_TIMEOUT_SECONDS,uploads_enabled=True):
        self.application=application
        self.uploads=asyncio.BoundedSemaphore(upload_concurrency)
        self.body_timeout=body_timeout
        self.uploads_enabled=uploads_enabled

    async def __call__(self,scope,receive,send):
        if scope['type']!='http' or not scope.get('path','').startswith('/api/'):
            return await self.application(scope,receive,send)
        headers=scope.get('headers',[])
        content_type=next((v.decode('latin1') for k,v in headers if k.lower()==b'content-type'),'')
        upload=assessment_upload(scope.get('method'),scope['path'],content_type)
        if upload and not self.uploads_enabled:return await self.reject(send,503,'UPLOAD_UNAVAILABLE')
        limit=UPLOAD_BODY_BYTES if upload else JSON_BODY_BYTES
        lengths=[v for k,v in headers if k.lower()==b'content-length']
        if lengths and (len(lengths)!=1 or len(lengths[0])>20 or not lengths[0].isdigit()):
            return await self.reject(send,400,'INVALID_REQUEST_LENGTH')
        if lengths and int(lengths[0])>limit:return await self.reject(send,413,'REQUEST_TOO_LARGE')
        if upload and self.uploads.locked():return await self.reject(send,503,'UPLOAD_BUSY')
        if upload:await self.uploads.acquire()
        size=0;complete=False;started=False;rejection=None;cancelled=False
        deadline=asyncio.get_running_loop().time()+self.body_timeout

        async def bounded_receive():
            nonlocal size,complete,rejection,cancelled
            if rejection:return {'type':'http.disconnect'}
            if complete:return await receive()
            remaining=deadline-asyncio.get_running_loop().time()
            try:
                if remaining<=0:raise TimeoutError()
                message=await asyncio.wait_for(receive(),timeout=remaining)
            except TimeoutError:
                rejection=(408,'REQUEST_BODY_TIMEOUT')
                return {'type':'http.disconnect'}
            except asyncio.CancelledError:
                # Let Django close its in-progress body spool before preserving
                # cancellation for the caller. Never convert it into success.
                cancelled=True
                return {'type':'http.disconnect'}
            if message['type']=='http.request':
                size+=len(message.get('body',b''))
                if size>limit:
                    rejection=(413,'REQUEST_TOO_LARGE')
                    # Django closes its spool on disconnect. Raising an arbitrary
                    # exception from read_body could leave its local file open.
                    return {'type':'http.disconnect'}
                complete=not message.get('more_body',False)
            elif message['type']=='http.disconnect':complete=True
            return message

        async def tracked_send(message):
            nonlocal started
            if rejection:return
            if message['type']=='http.response.start':started=True
            await send(message)

        try:
            await self.application(scope,bounded_receive,tracked_send)
            if cancelled:raise asyncio.CancelledError()
            if rejection and not started:await self.reject(send,*rejection)
        finally:
            if upload:self.uploads.release()

    @staticmethod
    async def reject(send,status,code):
        body=json.dumps({'code':code,'message':'بدنهٔ درخواست در دسترس نیست یا از محدودیت مجاز عبور کرده است.'},ensure_ascii=False).encode()
        await send({'type':'http.response.start','status':status,'headers':[(b'content-type',b'application/json'),
            (b'cache-control',b'no-store, private'),(b'x-content-type-options',b'nosniff')]})
        await send({'type':'http.response.body','body':body})

"""ASGI request boundary; no media decoder or object-store substitution."""
import asyncio
from uuid import uuid4


def test_upload_body_can_exceed_json_limit_but_other_routes_cannot():
    from apps.assessments.upload_boundary import BoundedRequestBody
    async def exercise(path):
        sent=[]
        async def receive():return {'type':'http.request','body':b'x'*20000,'more_body':False}
        async def send(value):sent.append(value)
        async def app(scope,receive,send):
            await receive()
            await send({'type':'http.response.start','status':401,'headers':[]})
            await send({'type':'http.response.body','body':b''})
        scope={'type':'http','method':'POST','path':path,'headers':[(b'content-type',b'multipart/form-data; boundary=synthetic')]}
        await BoundedRequestBody(app)(scope,receive,send)
        return sent[0]['status']
    assert asyncio.run(exercise(f'/api/v1/engagements/{uuid4()}/assessment-files/'))==401
    assert asyncio.run(exercise('/api/v1/auth/session/login/verify/'))==413


def test_upload_length_timeout_and_aggregate_admission_release():
    from apps.assessments.upload_boundary import BoundedRequestBody,UPLOAD_BODY_BYTES
    async def exercise():
        entered=0;both=asyncio.Event();release=asyncio.Event()
        async def app(scope,receive,send):
            nonlocal entered
            message=await receive()
            if message['type']=='http.disconnect':return
            entered+=1
            if entered==2:both.set()
            if scope.get('hold'):await release.wait()
            await send({'type':'http.response.start','status':401,'headers':[]})
            await send({'type':'http.response.body','body':b''})
        wrapper=BoundedRequestBody(app,body_timeout=.02)
        scope={'type':'http','method':'POST','path':f'/api/v1/engagements/{uuid4()}/assessment-files/',
            'headers':[(b'content-type',b'multipart/form-data; boundary=synthetic')]}
        async def invoke(scope,receive=None):
            sent=[]
            async def ready():return {'type':'http.request','body':b'synthetic','more_body':False}
            async def send(value):sent.append(value)
            await wrapper(scope,receive or ready,send)
            return sent[0]['status']
        first=asyncio.create_task(invoke({**scope,'hold':True}));second=asyncio.create_task(invoke({**scope,'hold':True}))
        await both.wait()
        assert await invoke(scope)==503
        release.set();assert await first==401 and await second==401
        async def slow():await asyncio.Event().wait()
        assert await invoke(scope,slow)==408
        assert await invoke(scope)==401
        assert await invoke({**scope,'headers':scope['headers']+[(b'content-length',str(UPLOAD_BODY_BYTES+1).encode())]})==413
        assert await invoke({**scope,'headers':scope['headers']+[(b'content-length',b'-1')]})==400
        assert await invoke({**scope,'headers':scope['headers']+[(b'content-length',b'9'*5000)]})==400
    asyncio.run(exercise())


def test_real_django_body_spool_closes_on_oversize_timeout_disconnect_and_cancellation(monkeypatch):
    import tempfile
    from django.core.asgi import get_asgi_application
    from apps.assessments.upload_boundary import BoundedRequestBody,UPLOAD_BODY_BYTES
    original=tempfile.SpooledTemporaryFile;files=[]
    def tracked(*args,**kwargs):
        value=original(*args,**kwargs);files.append(value);return value
    monkeypatch.setattr(tempfile,'SpooledTemporaryFile',tracked)
    async def exercise(mode):
        initial=True;waiting=asyncio.Event();sent=[]
        async def receive():
            nonlocal initial
            if initial:
                initial=False
                return {'type':'http.request','body':b'x'*70000,'more_body':True}
            waiting.set()
            if mode=='oversize':return {'type':'http.request','body':b'x'*UPLOAD_BODY_BYTES,'more_body':False}
            if mode=='disconnect':return {'type':'http.disconnect'}
            await asyncio.Event().wait()
        async def send(value):sent.append(value)
        scope={'type':'http','method':'POST','path':f'/api/v1/engagements/{uuid4()}/assessment-files/',
            'headers':[(b'content-type',b'multipart/form-data; boundary=synthetic')]}
        task=asyncio.create_task(BoundedRequestBody(get_asgi_application(),body_timeout=.03)(scope,receive,send))
        if mode=='cancel':
            await waiting.wait();task.cancel()
            try:await task
            except asyncio.CancelledError:pass
        else:await task
        assert all(file.closed for file in files)
        if mode in ('oversize','timeout'):assert sent[0]['status']=={'oversize':413,'timeout':408}[mode]
    for mode in ('oversize','timeout','disconnect','cancel'):asyncio.run(exercise(mode))

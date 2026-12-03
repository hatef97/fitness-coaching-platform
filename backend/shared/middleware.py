import uuid

from django.conf import settings
from django.http import JsonResponse
from django.core.exceptions import RequestDataTooBig
from shared.api import error_body
from shared.network import canonical_ip
from apps.assessments.upload_boundary import assessment_upload


class ApiRequestMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = str(uuid.uuid4())
        if (request.path.startswith("/api/") and request.method not in {"GET", "HEAD", "OPTIONS"}
                and not assessment_upload(request.method,request.path,request.META.get('CONTENT_TYPE',''))):
            try:
                if len(request.body) > 16384:
                    raise RequestDataTooBig
            except RequestDataTooBig:
                return JsonResponse(error_body(request, "REQUEST_TOO_LARGE", "حجم درخواست بیش از حد مجاز است."), status=413)
        response = self.get_response(request)
        response["X-Request-ID"] = request.request_id
        return response


class RestoreReadinessMiddleware:
    def __init__(self,get_response):self.get_response=get_response

    def __call__(self,request):
        from apps.assessments.restore_readiness import private_restore_ready
        if request.path.startswith('/api/') and not private_restore_ready():
            return JsonResponse(error_body(request,'RESTORE_NOT_READY','بازیابی هنوز تأیید نشده است. لطفاً بعداً دوباره تلاش کنید.'),status=503)
        return self.get_response(request)


class TrustedGatewayMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            peer = canonical_ip(request.META.get("REMOTE_ADDR", ""))
            client = canonical_ip(request.META.get("HTTP_X_FCP_CLIENT_IP", ""))
        except ValueError:
            return JsonResponse({"code": "GATEWAY_REQUIRED", "message": "درخواست معتبر نیست."}, status=400)
        if peer not in settings.FCP_TRUSTED_PROXY_IPS:
            return JsonResponse({"code": "GATEWAY_REQUIRED", "message": "درخواست معتبر نیست."}, status=400)
        if request.META.get("HTTP_X_FORWARDED_PROTO") not in {"http", "https"}:
            return JsonResponse({"code": "GATEWAY_REQUIRED", "message": "درخواست معتبر نیست."}, status=400)
        request.client_ip = client
        # Validate Host before any view or security middleware uses it.
        request.get_host()
        if (settings.PHONE_DEMO.enabled and request.path.startswith("/api/")
                and not settings.PHONE_DEMO.accepts_client(client)):
            return JsonResponse({"code": "DEMO_LOCAL_ONLY",
                "message": "نمایش دانشگاهی فقط از همین دستگاه محلی در دسترس است."}, status=403)
        return self.get_response(request)


class PrivateResponseMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.path.startswith(("/api/", "/admin")):
            response["Cache-Control"] = "no-store, private"
        return response

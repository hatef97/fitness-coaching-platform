import uuid

from rest_framework.exceptions import ValidationError
from rest_framework.views import exception_handler


def error_body(request, code, message, field_errors=None):
    body = {"code": code, "message": message,
            "request_id": getattr(request, "request_id", str(uuid.uuid4()))}
    if field_errors is not None:
        body["field_errors"] = field_errors
    return body


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None
    status = response.status_code
    request = context["request"]
    if hasattr(exc, "machine_code"):
        response.data = error_body(request, exc.machine_code, str(exc.detail))
        if status == 401:
            response["WWW-Authenticate"] = "Bearer"
        return response
    messages = {400: ("VALIDATION_FAILED", "درخواست معتبر نیست."),
                403: ("FORBIDDEN", "اجازهٔ انجام این درخواست را ندارید."),
                405: ("METHOD_NOT_ALLOWED", "روش درخواست معتبر نیست."),
                415: ("UNSUPPORTED_MEDIA_TYPE", "درخواست را با قالب JSON ارسال کنید.")}
    code, message = messages.get(status, ("REQUEST_FAILED", "درخواست انجام نشد."))
    response.data = error_body(request, code, message, response.data if isinstance(exc, ValidationError) else None)
    return response

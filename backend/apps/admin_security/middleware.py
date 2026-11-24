import time

from django.conf import settings
from django.http import HttpResponse
from django.db import DatabaseError

from shared.secrets import SecretUnavailable
from .gate import partial_session_valid, verified_session_valid
from .views import administration_unavailable


class AdministratorGateMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith("/admin"):
            return self.get_response(request)
        if not settings.FCP_ADMIN_LOGIN_ENABLED:
            return administration_unavailable(request)
        if request.path in {"/admin/login/", "/admin/logout/"}:
            return self.get_response(request)
        try:
            verified = verified_session_valid(request)
            if not verified:
                if request.path in {"/admin/security/verify/", "/admin/security/enroll/"} and partial_session_valid(request):
                    return self.get_response(request)
                return administration_unavailable(request)
        except (SecretUnavailable, DatabaseError):
            return HttpResponse("سرویس امنیت در دسترس نیست.", status=503)
        state = request.session["admin_state"]
        state["last_activity"] = time.time()
        request.session["admin_state"] = state
        return self.get_response(request)

from django.http import HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.middleware.csrf import rotate_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe
from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.parsers import JSONParser
from rest_framework.response import Response

from shared.api import error_body
from shared.rate_limits import RateLimited
from shared.secrets import SecretUnavailable
from .otp import request_registration, request_login
from .serializers import RegistrationRequestSerializer, LoginRequestSerializer, RequestAcceptedSerializer, ErrorSerializer, CsrfBootstrapSerializer
from .serializers import RegistrationVerifySerializer, RegistrationVerifiedSerializer, OwnAccountSerializer
from .authentication import PublicJWTAuthentication, PublicAuthError
from .verification import verify_registration
from .sessions import set_refresh_cookie
from shared.rate_limits import enforce_limits
from apps.accounts.services import own_account


@method_decorator(csrf_protect, name="dispatch")
class CsrfBootstrapView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(responses={200: CsrfBootstrapSerializer},
                   description="Acquire masked Django CSRF proof in memory and a host-only HttpOnly CSRF cookie. No account data; permitted before profile completion.")
    def get(self, request):
        return Response({"csrfToken": get_token(request)})


csrf_bootstrap = never_cache(CsrfBootstrapView.as_view())


def csrf_failure(request, reason=""):
    if not request.path.startswith("/api/"):
        return HttpResponse(
            '<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8">'
            '<title>درخواست نامعتبر</title><main><h1>درخواست معتبر نیست</h1>'
            '<p>صفحه را تازه کنید و دوباره تلاش کنید.</p></main></html>', status=403,
        )
    return JsonResponse(
        error_body(request, "CSRF_FAILED", "درخواست معتبر نیست. دوباره تلاش کنید."), status=403
    )


@method_decorator(csrf_protect, name="dispatch")
@method_decorator(sensitive_post_parameters(), name="dispatch")
class OTPRequestView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    @sensitive_variables()
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            accepted = self.issue(**serializer.validated_data, client_ip=request.client_ip)
        except RateLimited:
            return Response(error_body(request, "RATE_LIMITED", "تعداد درخواست‌ها بیش از حد مجاز است. کمی بعد دوباره تلاش کنید."), status=429)
        except (SecretUnavailable, DatabaseError):
            return Response(error_body(request, "SERVICE_UNAVAILABLE", "سرویس موقتاً در دسترس نیست. دوباره تلاش کنید."), status=503)
        return Response(RequestAcceptedSerializer(accepted).data, status=202)


_REQUEST_RESPONSES = {202: RequestAcceptedSerializer, 400: ErrorSerializer,
                      403: ErrorSerializer, 413: ErrorSerializer, 415: ErrorSerializer,
                      429: ErrorSerializer, 503: ErrorSerializer}
_CSRF_PARAMETER = OpenApiParameter("X-CSRFToken", str, OpenApiParameter.HEADER, required=True)
_REQUEST_POLICY = "Same generic acceptance for every valid account state; never creates a User. 60-second email/purpose cooldown; 5/15m and 20/day per email/purpose, 20/15m and 100/day per trusted client IP. Django CSRF cookie and masked header required."


@extend_schema_view(post=extend_schema(request=RegistrationRequestSerializer, responses=_REQUEST_RESPONSES,
                                      parameters=[_CSRF_PARAMETER], description="Request registration OTP. " + _REQUEST_POLICY))
class RegistrationRequestView(OTPRequestView):
    serializer_class = RegistrationRequestSerializer
    issue = staticmethod(request_registration)


@extend_schema_view(post=extend_schema(request=LoginRequestSerializer, responses=_REQUEST_RESPONSES,
                                      parameters=[_CSRF_PARAMETER], description="Request login OTP for an existing eligible public account. " + _REQUEST_POLICY))
class LoginRequestView(OTPRequestView):
    serializer_class = LoginRequestSerializer
    issue = staticmethod(request_login)


@method_decorator(csrf_protect, name="dispatch")
@method_decorator(sensitive_post_parameters(), name="dispatch")
class RegistrationVerifyView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    @extend_schema(request=RegistrationVerifySerializer,
                   responses={201: RegistrationVerifiedSerializer, 400: ErrorSerializer, 403: ErrorSerializer,
                              429: ErrorSerializer, 503: ErrorSerializer}, parameters=[_CSRF_PARAMETER],
                   description="Atomically consume registration OTP and create User, matching profile and 24h public session. Eight digits; five wrong attempts; 30 attempts/15m per trusted IP including malformed JSON. Access token memory only; refresh is HttpOnly cookie only. Rotates CSRF secret.")
    @sensitive_variables()
    def post(self, request):
        try:
            # Before parsing/validation so malformed attempts share the IP ceiling.
            enforce_limits([("otp-verify-ip", request.client_ip, 900, 30)])
            serializer = RegistrationVerifySerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            issued = verify_registration(**serializer.validated_data)
            if issued is None:
                return Response(error_body(request, "OTP_INVALID_OR_EXPIRED", "کد یا درخواست تأیید معتبر نیست."), status=400)
            result = {"access_token": issued.access_token, "token_type": "Bearer", "expires_in": 300,
                      "account": own_account(issued.session.user)}
        except RateLimited:
            return Response(error_body(request, "RATE_LIMITED", "تعداد تلاش‌ها بیش از حد مجاز است. کمی بعد دوباره تلاش کنید."), status=429)
        except (SecretUnavailable, DatabaseError):
            return Response(error_body(request, "SERVICE_UNAVAILABLE", "سرویس موقتاً در دسترس نیست. دوباره تلاش کنید."), status=503)
        rotate_token(request)
        response = Response(result, status=201)
        set_refresh_cookie(response, issued)
        return response


class OwnAccountView(APIView):
    authentication_classes = [PublicJWTAuthentication]

    @extend_schema(responses={200: OwnAccountSerializer, 401: ErrorSerializer, 503: ErrorSerializer})
    def get(self, request):
        try:
            return Response(own_account(request.user))
        except DatabaseError:
            raise PublicAuthError("SERVICE_UNAVAILABLE", 503) from None


class DashboardView(APIView):
    role = None
    authentication_classes = [PublicJWTAuthentication]

    @extend_schema(responses={403: ErrorSerializer}, description="Reserved dashboard boundary; incomplete accounts are denied. Dashboard content is delivered by P1-007.")
    def get(self, request):
        if not request.user.display_name:
            raise PublicAuthError("PROFILE_INCOMPLETE", 403)
        return Response(error_body(request, "NOT_AVAILABLE", "داشبورد هنوز آماده نیست."), status=403)

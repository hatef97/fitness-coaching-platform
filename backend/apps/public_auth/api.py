from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.middleware.csrf import get_token
from django.middleware.csrf import rotate_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe
from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, inline_serializer
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.authentication import get_authorization_header

from shared.api import error_body
from shared.rate_limits import RateLimited
from shared.secrets import SecretUnavailable
from .otp import request_registration, request_login, PhoneAuthenticationUnavailable
from .serializers import RegistrationRequestSerializer, LoginRequestSerializer, RequestAcceptedSerializer, ErrorSerializer, CsrfBootstrapSerializer
from .serializers import RegistrationVerifySerializer, RegistrationVerifiedSerializer, OwnAccountSerializer
from .authentication import PublicJWTAuthentication, PublicAuthError, validated_access_identity
from .verification import verify_registration, verify_login
from .sessions import set_refresh_cookie, clear_refresh_cookie, refresh_access, revoke_current_session, ConflictingSessionProofs
from .serializers import AccessSerializer, StrictSerializer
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


def rate_limit_response(request, limited):
    body = error_body(request, "RATE_LIMITED",
        "برای ارسال دوبارهٔ کد کمی صبر کنید." if limited.limit_reason == "RESEND_COOLDOWN"
        else "سهمیهٔ درخواست کد در این بازه تکمیل شده است. تا زمان اعلام‌شده صبر کنید.")
    body.update(retry_after_seconds=limited.retry_after_seconds, retry_at=limited.retry_at.isoformat(),
                server_time=limited.server_time.isoformat(), limit_reason=limited.limit_reason)
    return Response(body, status=429, headers={"Retry-After": str(limited.retry_after_seconds)})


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
        except RateLimited as limited:
            return rate_limit_response(request, limited)
        except (SecretUnavailable, DatabaseError, PhoneAuthenticationUnavailable):
            return Response(error_body(request, "SERVICE_UNAVAILABLE", "سرویس موقتاً در دسترس نیست. دوباره تلاش کنید."), status=503)
        return Response(RequestAcceptedSerializer(accepted).data, status=202)


_REQUEST_RESPONSES = {202: RequestAcceptedSerializer, 400: ErrorSerializer,
                      403: ErrorSerializer, 413: ErrorSerializer, 415: ErrorSerializer,
                      429: ErrorSerializer, 503: ErrorSerializer}
_CSRF_PARAMETER = OpenApiParameter("X-CSRFToken", str, OpenApiParameter.HEADER, required=True)
_RETRY_PARAMETER = OpenApiParameter("Retry-After", int, OpenApiParameter.HEADER, response=[429],
    description="Positive seconds until the Redis-authoritative retry boundary; not a reserved request slot.")
_OTP_PARAMETERS = [_CSRF_PARAMETER, _RETRY_PARAMETER]
_REQUEST_POLICY = "CP1-01 / demo-phone usability candidate: Iranian mobile input normalizes to E.164. Phone authentication is available only in the guarded loopback local demo; disabled/deployed mode503 pending real SMS. Every syntactically valid Iranian phone receives an actual transient demo_otp in the guarded local demo, independent of account state; no sample allowlist and no ownership proof. Explicit entered OTP verification is still required; issuance never authenticates. Bounded demo defaults:30s phone/purpose cooldown,10/15m+100/rolling24h per phone/purpose,120/15m+1000/rolling24h per trusted client IP. Non-demo defaults remain60/5/20/20/100. Accepted responses advertise resend_after. HTTP429 includes Retry-After, retry_after_seconds, retry_at, server_time and generic limit_reason, atomically calculated from Redis time across all blocking buckets. Django CSRF required."


@extend_schema_view(post=extend_schema(request=RegistrationRequestSerializer, responses=_REQUEST_RESPONSES,
                                      parameters=_OTP_PARAMETERS, description="Request registration OTP. " + _REQUEST_POLICY))
class RegistrationRequestView(OTPRequestView):
    serializer_class = RegistrationRequestSerializer
    issue = staticmethod(request_registration)


@extend_schema_view(post=extend_schema(request=LoginRequestSerializer, responses=_REQUEST_RESPONSES,
                                      parameters=_OTP_PARAMETERS, description="Request login OTP for an existing eligible public account. " + _REQUEST_POLICY))
class LoginRequestView(OTPRequestView):
    serializer_class = LoginRequestSerializer
    issue = staticmethod(request_login)


@method_decorator(csrf_protect, name="dispatch")
@method_decorator(sensitive_post_parameters(), name="dispatch")
class OTPVerifyView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]
    verify = None
    success_status = None

    @extend_schema(request=RegistrationVerifySerializer,
                   responses={201: RegistrationVerifiedSerializer, 400: ErrorSerializer, 403: ErrorSerializer,
                              429: ErrorSerializer, 503: ErrorSerializer}, parameters=_OTP_PARAMETERS,
                   description="CP1-01: consume a PHONE_DEMO challenge for any valid Iranian number only in the enabled isolated local demo after explicit OTP entry. Creates a phone account without a fabricated email; demo confirmation is not phone ownership. Disabled/deployed mode503. D18: verification is within the existing /api/v1/auth/session/ refresh-cookie scope. Atomically consume registration OTP, create User/matching profile/24h session and revoke only the previous live browser session identified by that cookie. A stale revoked cookie is denied without consumption or a replacement cookie. Failed OTP leaves existing sessions unchanged. Eight digits; five wrong attempts; 30 attempts/15m per trusted IP including malformed JSON. Access token memory only; refresh is HttpOnly/SameSite=Strict, non-rotating, cookie only. Rotates CSRF secret.")
    @sensitive_variables()
    def post(self, request):
        try:
            if not settings.PHONE_DEMO.enabled:
                raise PhoneAuthenticationUnavailable()
            # Before parsing/validation so malformed attempts share the IP ceiling.
            enforce_limits([("otp-verify-ip", request.client_ip, 900, 30)])
            serializer = RegistrationVerifySerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            issued = self.verify(**serializer.validated_data,
                previous_refresh=request.COOKIES.get(settings.PUBLIC_REFRESH_COOKIE_NAME))
            if issued is None:
                return Response(error_body(request, "OTP_INVALID_OR_EXPIRED", "کد یا درخواست تأیید معتبر نیست."), status=400)
            result = {"access_token": issued.access_token, "token_type": "Bearer", "expires_in": 300,
                      "account": own_account(issued.session.user)}
        except RateLimited as limited:
            return rate_limit_response(request, limited)
        except (SecretUnavailable, DatabaseError, PhoneAuthenticationUnavailable):
            return Response(error_body(request, "SERVICE_UNAVAILABLE", "سرویس موقتاً در دسترس نیست. دوباره تلاش کنید."), status=503)
        rotate_token(request)
        response = Response(result, status=self.success_status)
        set_refresh_cookie(response, issued)
        return response


class RegistrationVerifyView(OTPVerifyView):
    verify = staticmethod(verify_registration)
    success_status = 201


@extend_schema_view(post=extend_schema(request=RegistrationVerifySerializer,
    responses={200: RegistrationVerifiedSerializer, 400: ErrorSerializer, 403: ErrorSerializer,
               429: ErrorSerializer, 503: ErrorSerializer}, parameters=_OTP_PARAMETERS,
    description="CP1-01: verify the separate PHONE_DEMO LOGIN challenge for its existing bound eligible public account, only in the enabled isolated local demo after explicit OTP entry; not phone ownership. Disabled/deployed mode503. Preserves User, category, profile and completion state; never creates an account. D18: within the unchanged narrow refresh-cookie scope, atomically revoke only the previous live browser session and establish its replacement. Revoked stale cookie fails without OTP consumption. Five wrong attempts; shared 30 attempts/15m IP limit including malformed JSON; Django CSRF required and rotated on success. Access JWT is memory only; refresh cookie is HttpOnly/SameSite=Strict, Secure in deployed mode; Q27-A non-rotating 24h absolute sessions."))
class LoginVerifyView(OTPVerifyView):
    verify = staticmethod(verify_login)
    success_status = 200


@method_decorator(csrf_protect, name="dispatch")
@method_decorator(sensitive_post_parameters(), name="dispatch")
class RefreshView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    @extend_schema(request=StrictSerializer, responses={200: AccessSerializer, 400: ErrorSerializer,
        401: ErrorSerializer, 403: ErrorSerializer, 503: ErrorSerializer}, parameters=[_CSRF_PARAMETER],
        description="Restore access from the existing HttpOnly refresh cookie plus Django CSRF. Locked PostgreSQL session/current public account are authoritative. Non-rotating Q27-A: no Set-Cookie, row write or sliding extension. Access lifetime is at most300seconds and capped at the unchanged absolute session expiry. Never accepts a JSON token or Bearer as refresh proof; obtain current identity separately through /api/v1/me/. Invalid/expired/revoked/ineligible sessions fail401; unavailable storage/key fails503 without protected content.")
    @sensitive_variables()
    def post(self, request):
        serializer = StrictSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            issued = refresh_access(request.COOKIES.get(settings.PUBLIC_REFRESH_COOKIE_NAME))
        except (SecretUnavailable, DatabaseError):
            return Response(error_body(request, "SERVICE_UNAVAILABLE", "سرویس موقتاً در دسترس نیست. دوباره تلاش کنید."), status=503)
        if issued is None:
            return Response(error_body(request, "SESSION_INVALID", "نشست معتبر نیست. دوباره وارد شوید."), status=401)
        return Response({"access_token": issued.access_token, "token_type": "Bearer", "expires_in": issued.expires_in})


@method_decorator(csrf_protect, name="dispatch")
@method_decorator(sensitive_post_parameters(), name="dispatch")
class LogoutView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    @extend_schema(request=StrictSerializer, responses={204: None, 400: ErrorSerializer,
        401: ErrorSerializer, 403: ErrorSerializer, 503: ErrorSerializer}, parameters=[_CSRF_PARAMETER],
        description="End only the current proved public session using HttpOnly cookie or signed/validated Bearer plus Django CSRF. No client session UUID. Conflicting known cookie/Bearer proofs return403 SESSION_PROOF_CONFLICT without revoking either. PostgreSQL row locking commits revocation before204; all later access/refresh fail, independent sessions survive. Identified already-ended rows are idempotent; invalid/missing proof fails401. A Bearer must still pass signature/standard-claim/expiry checks; a known opaque ended cookie may clear that ended context. Cookie deletion retains the exact narrow Path, HttpOnly/Strict/host-only and deployed Secure attributes. Unverifiable storage/key fails503 with no successful logout claim. Already-authorized in-flight work is not retroactively cancelled.")
    @sensitive_variables()
    def post(self, request):
        serializer = StrictSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            header = get_authorization_header(request)
            identity = validated_access_identity(header) if header else None
            ended = revoke_current_session(request.COOKIES.get(settings.PUBLIC_REFRESH_COOKIE_NAME), identity)
        except ConflictingSessionProofs:
            return Response(error_body(request, "SESSION_PROOF_CONFLICT", "شناسه‌های نشست سازگار نیستند."), status=403)
        except (SecretUnavailable, DatabaseError):
            return Response(error_body(request, "SERVICE_UNAVAILABLE", "خروج از نشست در سرور تأیید نشد. دوباره تلاش کنید."), status=503)
        if not ended:
            return Response(error_body(request, "SESSION_INVALID", "نشست معتبر نیست. دوباره وارد شوید."), status=401)
        response = Response(status=204)
        clear_refresh_cookie(response)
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

    @extend_schema(responses={200: inline_serializer(name="Dashboard", fields={"account": OwnAccountSerializer()}),
                              401: ErrorSerializer, 403: ErrorSerializer, 503: ErrorSerializer},
                   description="Current complete public account, restricted to the matching dashboard role. No fictional coaching content.")
    def get(self, request):
        try:
            account = own_account(request.user)
        except DatabaseError:
            raise PublicAuthError("SERVICE_UNAVAILABLE", 503) from None
        if not account["profile_complete"]:
            raise PublicAuthError("PROFILE_INCOMPLETE", 403)
        if request.user.account_category != self.role:
            raise PublicAuthError("ROLE_FORBIDDEN", 403)
        return Response({"account": account})

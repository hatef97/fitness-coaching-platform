import uuid
from dataclasses import dataclass

import jwt
from django.db import DatabaseError
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import APIException

from apps.accounts.services import public_account_eligible
from shared.secrets import SecretUnavailable, mounted_secret
from .models import PublicSession


class PublicAuthError(APIException):
    def __init__(self, code="SESSION_INVALID", status=401):
        self.status_code = status
        self.machine_code = code
        messages = {"SESSION_INVALID": "نشست معتبر نیست. دوباره وارد شوید.",
                    "ACCESS_TOKEN_EXPIRED": "زمان دسترسی پایان یافته است.",
                    "SERVICE_UNAVAILABLE": "سرویس موقتاً در دسترس نیست. دوباره تلاش کنید.",
                    "PROFILE_INCOMPLETE": "ابتدا حساب خود را تکمیل کنید.",
                    "ROLE_FORBIDDEN": "این داشبورد برای نقش حساب شما مجاز نیست."}
        super().__init__(messages[code])


@dataclass(frozen=True)
class AccessIdentity:
    user_id: uuid.UUID
    session_id: uuid.UUID


@sensitive_variables()
def validated_access_identity(header):
    """Validate credential cryptography/claims; never grant resource access alone.

    Ordinary authentication must additionally validate live session/User state.
    Logout uses the same claims and locked state, allowing an identified ended
    row to be ended idempotently without permitting any account read or write.
    """
    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != b"bearer":
        raise PublicAuthError()
    try:
        claims = jwt.decode(parts[1], mounted_secret("PUBLIC_JWT_KEY_FILE"), algorithms=["HS256"],
                            issuer="fitness-platform", audience="fitness-public-api", leeway=30,
                            options={"require": ["iss", "aud", "sub", "sid", "iat", "exp", "jti", "type"],
                                     "strict_aud": True})
        if (claims["type"] != "access" or type(claims["iat"]) is not int or
                type(claims["exp"]) is not int or claims["exp"] <= claims["iat"] or
                claims["exp"] - claims["iat"] > 300):
            raise PublicAuthError()
        identity = AccessIdentity(uuid.UUID(claims["sub"]), uuid.UUID(claims["sid"]))
        uuid.UUID(claims["jti"])
        return identity
    except jwt.ExpiredSignatureError:
        raise PublicAuthError("ACCESS_TOKEN_EXPIRED") from None
    except (jwt.InvalidTokenError, ValueError, TypeError, AttributeError):
        raise PublicAuthError() from None
    except SecretUnavailable:
        raise PublicAuthError("SERVICE_UNAVAILABLE", 503) from None


class PublicJWTAuthentication(BaseAuthentication):
    def authenticate_header(self, request):
        return "Bearer"

    @sensitive_variables()
    def authenticate(self, request):
        identity = validated_access_identity(get_authorization_header(request))
        try:
            session = PublicSession.objects.select_related("user").filter(
                pk=identity.session_id, user_id=identity.user_id).first()
            if (session is None or session.revoked_at is not None or
                    session.expires_at <= timezone.now() or not public_account_eligible(session.user)):
                raise PublicAuthError()
            return session.user, session
        except DatabaseError:
            raise PublicAuthError("SERVICE_UNAVAILABLE", 503) from None

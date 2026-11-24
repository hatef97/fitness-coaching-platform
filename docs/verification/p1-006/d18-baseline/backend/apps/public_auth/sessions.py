"""Public credentials: fixed JWT policy and PostgreSQL-authoritative sessions."""
from dataclasses import dataclass, field
from datetime import timedelta
import hashlib
import secrets
import uuid

import jwt
from django.conf import settings
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from shared.secrets import mounted_secret
from .models import PublicSession


@dataclass(frozen=True, repr=False)
class IssuedSession:
    session: PublicSession
    access_token: str = field(repr=False)
    refresh: str = field(repr=False)


@sensitive_variables()
def issue_access(session):
    now = timezone.now()
    return jwt.encode({"iss": "fitness-platform", "aud": "fitness-public-api",
                       "sub": str(session.user_id), "sid": str(session.pk),
                       "iat": int(now.timestamp()),
                       "exp": int(min(now + timedelta(minutes=5), session.expires_at).timestamp()),
                       "jti": str(uuid.uuid4()), "type": "access"},
                      mounted_secret("PUBLIC_JWT_KEY_FILE"), algorithm="HS256")


@sensitive_variables()
def create_session(user):
    refresh = secrets.token_urlsafe(32)
    now = timezone.now()
    session = PublicSession.objects.create(user=user, created_at=now,
        expires_at=now + timedelta(hours=24), refresh_digest=hashlib.sha256(refresh.encode("ascii")).hexdigest())
    return IssuedSession(session, issue_access(session), refresh)


def set_refresh_cookie(response, issued):
    response.set_cookie(settings.PUBLIC_REFRESH_COOKIE_NAME, issued.refresh,
                        expires=issued.session.expires_at, httponly=True,
                        secure=settings.CSRF_COOKIE_SECURE, samesite="Strict",
                        path="/api/v1/auth/session/")

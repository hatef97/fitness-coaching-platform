"""Public credentials: fixed JWT policy and PostgreSQL-authoritative sessions."""
from dataclasses import dataclass, field
from datetime import timedelta
import hashlib
import secrets
import uuid
import re

import jwt
from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from shared.secrets import mounted_secret
from .models import PublicSession
from apps.accounts.services import public_account_eligible, update_public_display_name


@sensitive_variables()
def _refresh_digest(credential):
    if not isinstance(credential, str) or re.fullmatch(r"[A-Za-z0-9_-]{43}", credential) is None:
        return None
    return hashlib.sha256(credential.encode("ascii")).hexdigest()


@sensitive_variables()
def lock_refresh_session(credential):
    """Resolve only opaque cookie proof, under the caller's atomic transaction.

    Verification, refresh and logout take this lock before challenge/account
    locks. Retain terminal rows so concurrent requests can recheck revocation;
    no operation may clear revoked_at or extend the absolute expiry.
    """
    digest = _refresh_digest(credential)
    if digest is None:
        return None
    return PublicSession.objects.select_for_update().filter(refresh_digest=digest).first()


class ConflictingSessionProofs(Exception):
    pass


@sensitive_variables()
def revoke_current_session(credential, identity=None):
    """End only the proved session; never take a client-supplied session UUID.

    Two proof rows lock in UUID order, avoiding reversed-proof deadlocks. Other
    operations lock a single session before User. Retain terminal rows and their
    original expiry; repeat proof for an ended row has no further side effect.
    """
    from apps.accounts.models import User
    digest = _refresh_digest(credential)
    selector = Q(refresh_digest=digest) if digest else Q(pk__in=[])
    if identity is not None:
        selector |= Q(pk=identity.session_id, user_id=identity.user_id)
    with transaction.atomic():
        sessions = list(PublicSession.objects.select_for_update().filter(selector).order_by("id"))
        cookie_session = next((s for s in sessions if s.refresh_digest == digest), None)
        bearer_session = next((s for s in sessions if identity is not None and
            s.pk == identity.session_id and s.user_id == identity.user_id), None)
        if identity is not None and bearer_session is None:
            return False
        if cookie_session is not None and bearer_session is not None and cookie_session.pk != bearer_session.pk:
            raise ConflictingSessionProofs()
        target = bearer_session if bearer_session is not None else cookie_session
        if target is None:
            return False
        now = timezone.now()
        if bearer_session is not None and target.revoked_at is None and target.expires_at > now:
            user = User.objects.select_for_update().filter(pk=target.user_id).first()
            if user is None or not public_account_eligible(user):
                return False
        if target.revoked_at is None:
            target.revoked_at = now
            target.save(update_fields=["revoked_at"])
        return True


def refresh_session_active(session):
    return (session is not None and session.revoked_at is None and
            session.expires_at > timezone.now() and public_account_eligible(session.user))


@dataclass(frozen=True, repr=False)
class RefreshedAccess:
    access_token: str = field(repr=False)
    expires_in: int


@sensitive_variables()
def refresh_access(credential):
    """Validate cookie proof under the authoritative session/account locks."""
    from apps.accounts.models import User
    with transaction.atomic():
        session = lock_refresh_session(credential)
        if session is None or session.revoked_at is not None:
            return None
        user = User.objects.select_for_update().filter(pk=session.user_id).first()
        now = timezone.now()
        lifetime = min(300, int(session.expires_at.timestamp()) - int(now.timestamp()))
        if user is None or lifetime <= 0 or not public_account_eligible(user):
            return None
        # No row write, new cookie, credential rotation or absolute-expiry change.
        return RefreshedAccess(issue_access(session, at=now), lifetime)


def update_owned_profile(session_id, user_id, display_name):
    """Order a public profile mutation against replacement/refresh/logout."""
    with transaction.atomic():
        session = PublicSession.objects.select_for_update().filter(pk=session_id, user_id=user_id).first()
        if session is None or session.revoked_at is not None or session.expires_at <= timezone.now():
            return None
        return update_public_display_name(session.user_id, display_name)


@dataclass(frozen=True, repr=False)
class IssuedSession:
    session: PublicSession
    access_token: str = field(repr=False)
    refresh: str = field(repr=False)


@sensitive_variables()
def issue_access(session, *, at=None):
    now = at if at is not None else timezone.now()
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


def clear_refresh_cookie(response):
    response.set_cookie(settings.PUBLIC_REFRESH_COOKIE_NAME, "", max_age=0,
                        expires="Thu, 01 Jan 1970 00:00:00 GMT", httponly=True,
                        secure=settings.CSRF_COOKIE_SECURE, samesite="Strict",
                        path="/api/v1/auth/session/")

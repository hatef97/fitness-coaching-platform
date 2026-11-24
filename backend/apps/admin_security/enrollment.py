"""Password/grant-bound pending enrollment and atomic authenticator confirmation."""
import base64
from dataclasses import dataclass
import hashlib
import hmac
import re
import secrets
import uuid
from urllib.parse import quote, urlencode

from django.db import transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from apps.accounts.services import lock_administrator
from apps.security_audit.services import record_event
from shared.secrets import mounted_secret, decrypt_admin_secret
from .gate import partial_state_valid
from .models import AdminTOTPDevice, EnrollmentGrant, RecoveryCode
from .grants import enrollment_digest


@dataclass(frozen=True, repr=False)
class PendingPresentation:
    manual_secret: str
    qr_uri: str


@dataclass(frozen=True, repr=False)
class ConfirmedEnrollment:
    device: AdminTOTPDevice
    recovery_codes: tuple[str, ...]


@sensitive_variables()
def begin_enrollment(user_id, state, token):
    with transaction.atomic():
        user = lock_administrator(user_id)
        if user is None or not partial_state_valid(user, state):
            return None
        grant = None
        if isinstance(token, str) and re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
            grant = EnrollmentGrant.objects.select_for_update().filter(user=user, token_digest=enrollment_digest(token)).first()
        if (grant is None or grant.used_at is not None or grant.revoked_at is not None or
                grant.expires_at <= timezone.now() or grant.issued_mfa_version != user.mfa_version or
                AdminTOTPDevice.objects.filter(user=user).exists()):
            record_event("BEGIN_ENROLLMENT", "DENIED", target=user, reason="enrollment grant rejected")
            return None
        device = AdminTOTPDevice.generate(user)
        grant.used_at = timezone.now()
        grant.save(update_fields=["used_at"])
        record_event("BEGIN_ENROLLMENT", "SUCCESS", target=user, reason="controlled enrollment started")
        return {"grant_id": str(grant.pk), "device_id": str(device.pk)}


def _locked_pending(user_id, state, context):
    """Caller owns transaction. Order User -> Grant -> Device for every path."""
    user = lock_administrator(user_id)
    if user is None or not partial_state_valid(user, state) or not isinstance(context, dict):
        return None
    try:
        grant_id, device_id = uuid.UUID(context["grant_id"]), uuid.UUID(context["device_id"])
    except (KeyError, ValueError, TypeError, AttributeError):
        return None
    grant = EnrollmentGrant.objects.select_for_update().filter(pk=grant_id, user=user).first()
    if (grant is None or grant.used_at is None or grant.revoked_at is not None or
            grant.expires_at <= timezone.now() or grant.issued_mfa_version != user.mfa_version):
        return None
    device = AdminTOTPDevice.objects.select_for_update().filter(pk=device_id, user=user, confirmed=False,
        issued_mfa_version=user.mfa_version).first()
    return (user, device) if device is not None else None


@sensitive_variables()
def pending_presentation(user_id, state, context):
    with transaction.atomic():
        pending = _locked_pending(user_id, state, context)
        if pending is None:
            return None
        user, device = pending
        secret = base64.b32encode(decrypt_admin_secret(device.secret_ciphertext)).decode("ascii")
        issuer = "Fitness Coaching Platform"
        uri = "otpauth://totp/" + quote(issuer + ":" + user.email, safe="") + "?" + urlencode({
            "secret": secret, "issuer": issuer, "algorithm": "SHA1", "digits": 6, "period": 30})
        import segno
        return PendingPresentation(secret, segno.make_qr(uri).svg_data_uri(scale=4))


@sensitive_variables()
def recovery_digest(user, code):
    context = f"recovery:{user.pk}:{user.mfa_version}:{code}".encode("ascii")
    return hmac.new(mounted_secret("ADMIN_RECOVERY_PEPPER_FILE"), context, hashlib.sha256).hexdigest()


@sensitive_variables()
def confirm_enrollment(user_id, state, context, code):
    with transaction.atomic():
        pending = _locked_pending(user_id, state, context)
        if pending is None:
            return None
        user, device = pending
        if not device.confirm_enrollment_token(code):
            record_event("ENROLL_ADMIN", "DENIED", target=user, reason="authenticator confirmation rejected")
            return None  # Commit the device's failed-attempt throttle.
        codes = tuple(secrets.token_hex(16) for _ in range(10))
        RecoveryCode.objects.bulk_create([RecoveryCode(user=user, issued_mfa_version=user.mfa_version,
            code_digest=recovery_digest(user, code)) for code in codes])
        record_event("ENROLL_ADMIN", "SUCCESS", target=user, administrator=user,
                     reason="authenticator enrollment confirmed")
        return ConfirmedEnrollment(device, codes)

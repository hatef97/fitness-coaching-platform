"""Atomic second-factor acceptance and its secret-free security outcome."""
import re

from django.db import transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from apps.accounts.services import lock_administrator
from apps.security_audit.services import record_event
from .gate import partial_state_valid
from .models import AdminTOTPDevice, RecoveryCode
from .enrollment import recovery_digest
from shared.secrets import decrypt_admin_secret


@sensitive_variables()
def verify_authenticator(user_id, state, code):
    with transaction.atomic():
        user = lock_administrator(user_id)
        if user is None or not partial_state_valid(user, state):
            return None
        device = AdminTOTPDevice.objects.select_for_update().filter(user=user, confirmed=True).first()
        valid = device is not None and device.verify_token(code)
        record_event("ADMIN_TOTP_LOGIN", "SUCCESS" if valid else "DENIED", target=user,
            administrator=user if valid else None,
            reason="authenticator accepted" if valid else "authenticator rejected")
        return device if valid else None


@sensitive_variables()
def verify_recovery_code(user_id, state, code):
    """Serialize User -> Device -> Code; consumption and audit commit together."""
    with transaction.atomic():
        user = lock_administrator(user_id)
        if user is None or not partial_state_valid(user, state):
            return None
        device = AdminTOTPDevice.objects.select_for_update().filter(
            user=user, confirmed=True, issued_mfa_version=user.mfa_version).first()
        recovery = None
        if device is not None and device.verify_is_allowed()[0]:
            # A recovery factor uses the existing confirmed-device/session gate;
            # it never claims that a TOTP token was supplied or advances its step.
            decrypt_admin_secret(device.secret_ciphertext)
            if isinstance(code, str) and re.fullmatch(r"[a-f0-9]{32}", code):
                recovery = RecoveryCode.objects.select_for_update().filter(
                    user=user, issued_mfa_version=user.mfa_version,
                    code_digest=recovery_digest(user, code),
                    consumed_at__isnull=True, revoked_at__isnull=True).first()
            if recovery is not None:
                recovery.consumed_at = timezone.now()
                recovery.save(update_fields=["consumed_at"])
                device.throttle_reset(commit=False)
                device.last_used_at = timezone.now()
            else:
                device.throttle_increment(commit=False)
            device.save()
        valid = recovery is not None
        record_event("ADMIN_RECOVERY_LOGIN", "SUCCESS" if valid else "DENIED", target=user,
            administrator=user if valid else None,
            reason="emergency factor accepted" if valid else "emergency factor rejected")
        return device if valid else None

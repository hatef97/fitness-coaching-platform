"""Append bounded security outcomes, never credential or arbitrary debug bodies."""
import re
import unicodedata

from .models import Event


def operator_identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", value) is not None


def audit_reason(value):
    if (not isinstance(value, str) or not 2 <= len(value.strip()) <= 240 or
            any(unicodedata.category(c) in {"Cc", "Cs", "Zl", "Zp"} for c in value)):
        raise ValueError("A bounded non-secret reason without control characters is required.")
    return value.strip()


def record_event(action, outcome, *, reason, target=None, target_reference=None,
                 operator_id="", operator_claim="", administrator=None):
    if action not in {"PROVISION_ADMIN", "BEGIN_ENROLLMENT", "ENROLL_ADMIN", "ADMIN_TOTP_LOGIN", "ADMIN_RECOVERY_LOGIN", "RESET_ADMIN_PASSWORD", "RESET_ADMIN_MFA"} or outcome not in {"SUCCESS", "DENIED", "FAILED"}:
        raise ValueError("Unsupported security outcome.")
    if operator_id and not operator_identifier(operator_id):
        raise ValueError("Invalid verified operator identifier.")
    claim = operator_claim if operator_identifier(operator_claim) else ("invalid-claim" if operator_claim else "")
    return Event.objects.create(action=action, outcome=outcome, reason=audit_reason(reason),
        target=target, target_reference=target.pk if target is not None else target_reference,
        operator_id=operator_id, unverified_operator_claim=claim, administrator_actor=administrator)

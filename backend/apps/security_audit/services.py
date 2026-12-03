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


BUSINESS_ACTIONS = frozenset({
    "COACH_PROFILE_UPDATED", "COACH_PROVISIONED", "COACH_ELIGIBILITY_REVOKED",
    "PACKAGE_CREATED", "PACKAGE_UPDATED", "CAPACITY_CHANGED", "ENGAGEMENT_REQUESTED",
    "ENGAGEMENT_ACCEPTED", "ENGAGEMENT_REJECTED", "ENGAGEMENT_CLOSED", "ENGAGEMENT_ACTIVATED",
    "ASSESSMENT_SHARED", "ASSESSMENT_DRAFT_SAVED", "ASSESSMENT_ACCESS_AUTHORIZED", "CONSENT_WITHDRAWN", "ASSESSMENT_DELETED", "PAYMENT_OBSERVED", "RESTORE_PRIVACY_CLOSED",
    "REFUND_CONFIRMED", "FILE_UPLOADED", "FILE_ACCESSED", "FILE_DELETED", "ELIGIBILITY_CHANGED",
})
BUSINESS_RESOURCES = frozenset({"coach_offering", "service_package", "engagement",
    "assessment_section", "attachment", "invoice", "payment_attempt", "refund", "user"})
BUSINESS_STATES = frozenset({"REQUESTED", "ACCEPTED", "ACTIVE", "REJECTED", "RESPONSE_EXPIRED",
    "PAYMENT_EXPIRED", "CANCELLED", "UNFULFILLED"})
BUSINESS_REASONS = frozenset({"ATHLETE_WITHDRAWAL", "COACH_REJECTION", "PARTY_CANCELLATION",
    "ESSENTIAL_CONSENT_WITHDRAWN", "ATHLETE_INACTIVE", "COACH_INACTIVE", "COACH_ELIGIBILITY_REVOKED",
    "UNDERAGE_DISCOVERED", "RESPONSE_DEADLINE", "PAYMENT_DEADLINE", "TERM_UNFULFILLED", "USER_REASON"})


def record_business_event(action, *, actor=None, resource_kind, resource_id, metadata=None, operator_id=""):
    """Separate finite business interface: never accept text bodies or arbitrary metadata."""
    from uuid import UUID
    if action not in BUSINESS_ACTIONS or resource_kind not in BUSINESS_RESOURCES:
        raise ValueError("Unsupported business audit type")
    if operator_id and not operator_identifier(operator_id):
        raise ValueError("Invalid verified business operator identifier")
    metadata = {} if metadata is None else dict(metadata)
    if set(metadata) - {"revision", "state", "reason_code", "section_id", "file_id", "old_limit", "new_limit"}:
        raise ValueError("Unsupported business audit metadata")
    if "revision" in metadata and (type(metadata["revision"]) is not int or metadata["revision"] < 0):
        raise ValueError("Invalid audit revision")
    for key in ("old_limit", "new_limit"):
        if key in metadata and (action != "CAPACITY_CHANGED" or type(metadata[key]) is not int or not 0 <= metadata[key] <= 2147483647):
            raise ValueError("Invalid capacity audit metadata")
    if "state" in metadata and metadata["state"] not in BUSINESS_STATES:
        raise ValueError("Invalid audit state")
    if "reason_code" in metadata and metadata["reason_code"] not in BUSINESS_REASONS:
        raise ValueError("Invalid audit reason")
    for key in ("section_id", "file_id"):
        if key in metadata:
            metadata[key] = str(UUID(str(metadata[key])))
    return Event.objects.create(action="P2_" + action, outcome="SUCCESS", actor_user=actor,
        resource_kind=resource_kind, resource_reference=UUID(str(resource_id)),
        metadata=metadata, operator_id=operator_id, reason="Phase2 business outcome")

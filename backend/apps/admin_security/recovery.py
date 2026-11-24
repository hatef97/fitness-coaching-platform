"""Operator-authorized recovery serialized with every current second factor."""
from django.db import transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from apps.accounts.services import lock_administrator, replace_administrator_password, invalidate_administrator_mfa
from apps.security_audit.services import record_event
from .operators import VerifiedOperator, OperatorDenied
from .models import AdminTOTPDevice, RecoveryCode, EnrollmentGrant
from .grants import private_enrollment_grant


@sensitive_variables()
def reset_password(operator, user_id, password, reason):
    if not isinstance(operator, VerifiedOperator) or operator.action != "reset_admin_password":
        raise OperatorDenied()
    with transaction.atomic():
        user = lock_administrator(user_id)
        if user is None:
            raise ValueError("A dedicated Administrator is required.")
        replace_administrator_password(user, password)
        record_event("RESET_ADMIN_PASSWORD", "SUCCESS", target=user, operator_id=operator.id, reason=reason)


@sensitive_variables()
def reset_mfa(operator, user_id, reason, output_path):
    if not isinstance(operator, VerifiedOperator) or operator.action != "reset_admin_mfa":
        raise OperatorDenied()
    with private_enrollment_grant(output_path) as present:
        with transaction.atomic():
            user = lock_administrator(user_id)
            if user is None:
                raise ValueError("A dedicated Administrator is required.")
            invalidate_administrator_mfa(user)
            AdminTOTPDevice.objects.filter(user=user).delete()
            now = timezone.now()
            RecoveryCode.objects.filter(user=user, revoked_at__isnull=True).update(revoked_at=now)
            EnrollmentGrant.objects.filter(user=user, revoked_at__isnull=True).update(revoked_at=now)
            present(user, operator.id)
            record_event("RESET_ADMIN_MFA", "SUCCESS", target=user, operator_id=operator.id, reason=reason)

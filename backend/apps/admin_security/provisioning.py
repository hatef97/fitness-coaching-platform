"""Controlled transactional provisioning and private first-grant presentation."""
from django.db import transaction
from django.views.decorators.debug import sensitive_variables

from apps.accounts.services import provision_administrator
from apps.security_audit.services import record_event
from .operators import VerifiedOperator, OperatorDenied
from .grants import private_enrollment_grant


@sensitive_variables()
def provision_with_grant(operator, user_id, email, password, reason, output_path):
    if not isinstance(operator, VerifiedOperator) or operator.action != "provision_admin":
        raise OperatorDenied()
    with private_enrollment_grant(output_path) as present:
        with transaction.atomic():
            user = provision_administrator(user_id, email, password)
            present(user, operator.id)
            record_event("PROVISION_ADMIN", "SUCCESS", reason=reason, target=user, operator_id=operator.id)
        return user.pk

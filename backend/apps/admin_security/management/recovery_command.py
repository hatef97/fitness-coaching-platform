"""Shared authorization/confirmation/audit adapter for the two reset commands."""
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError
from django.views.decorators.debug import sensitive_variables

from apps.admin_security.operators import authorize_operator, OperatorDenied
from apps.security_audit.services import record_event, audit_reason
from shared.hidden_input import hidden_input
from shared.secrets import SecretUnavailable


class ControlledResetCommand(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument("--operator", required=True)
        parser.add_argument("--target", required=True, help="Existing dedicated Administrator UUID.")
        parser.add_argument("--reason", required=True)

    @sensitive_variables()
    def handle(self, *args, **options):
        operator = None
        try:
            target = uuid.UUID(options["target"])
        except (ValueError, TypeError, AttributeError):
            target = None
        try:
            if not settings.FCP_OPERATIONS_ENABLED:
                raise OperatorDenied()
            operator = authorize_operator(options["operator"], hidden_input("Operator authorization credential: "), self.action.lower())
            if target is None:
                raise ValueError("A target UUID is required.")
            reason = audit_reason(options["reason"])
            change = self.read_change(options)
            confirmation = f"{self.action} {target}"
            if input(f"Target {target}; action {self.action}; reason {reason}. Type {confirmation} to confirm: ") != confirmation:
                raise ValueError("Confirmation did not match.")
            self.reset(operator, target, reason=reason, **change)
        except OperatorDenied as error:
            try:
                record_event(self.action, "DENIED", reason="operator authorization denied",
                    target_reference=target, operator_id=error.verified_id,
                    operator_claim="" if error.verified_id else options["operator"])
            except DatabaseError:
                raise CommandError("Authorization denied; security audit storage unavailable.") from None
            raise CommandError("Operator authorization denied.") from None
        except (DatabaseError, SecretUnavailable, OSError, ValueError, ValidationError):
            try:
                record_event(self.action, "FAILED", reason="controlled recovery did not complete",
                    target_reference=target, operator_id=operator.id if operator is not None else "",
                    operator_claim="" if operator is not None else options["operator"])
            except DatabaseError:
                raise CommandError("Recovery failed; security audit storage unavailable.") from None
            raise CommandError("Recovery failed; check target, password policy, confirmation and private configuration.") from None
        self.stdout.write(f"Administrator {target} {self.success_note}")

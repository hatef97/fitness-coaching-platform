import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError
from django.views.decorators.debug import sensitive_variables

from apps.accounts.validation import canonical_email
from apps.admin_security.operators import authorize_operator, OperatorDenied
from apps.admin_security.provisioning import provision_with_grant
from apps.security_audit.services import record_event, audit_reason
from shared.secrets import SecretUnavailable
from shared.hidden_input import hidden_input


class Command(BaseCommand):
    help = "Provision a dedicated Administrator through the restricted operations profile. Secret inputs are hidden."

    def add_arguments(self, parser):
        parser.add_argument("--operator", required=True)
        parser.add_argument("--email", required=True)
        parser.add_argument("--reason", required=True)
        parser.add_argument("--grant-output", required=True, help="New private file, never overwritten; not a credential argument.")

    @sensitive_variables()
    def handle(self, *args, **options):
        target_id = uuid.uuid4()
        operator = None
        try:
            if not settings.FCP_OPERATIONS_ENABLED:
                raise OperatorDenied()
            operator = authorize_operator(options["operator"], hidden_input("Operator authorization credential: "), "provision_admin")
            email, reason = canonical_email(options["email"]), audit_reason(options["reason"])
            password = hidden_input("New Administrator password: ")
            if password != hidden_input("Repeat Administrator password: "):
                raise ValueError("Passwords do not match.")
            confirmation = f"PROVISION {target_id}"
            if input(f"Target {target_id}, {email}; action PROVISION_ADMIN; reason {reason}. Type {confirmation} to confirm: ") != confirmation:
                raise ValueError("Confirmation did not match.")
            provision_with_grant(operator, target_id, email, password, reason, options["grant_output"])
        except OperatorDenied as error:
            try:
                record_event("PROVISION_ADMIN", "DENIED", reason="operator authorization denied",
                    target_reference=target_id, operator_id=error.verified_id,
                    operator_claim="" if error.verified_id else options["operator"])
            except DatabaseError:
                raise CommandError("Authorization denied; security audit storage unavailable.") from None
            raise CommandError("Operator authorization denied.") from None
        except (DatabaseError, SecretUnavailable, OSError, ValueError, ValidationError):
            try:
                record_event("PROVISION_ADMIN", "FAILED", reason="provisioning did not complete",
                    target_reference=target_id, operator_id=operator.id if operator is not None else "",
                    operator_claim="" if operator is not None else options["operator"])
            except DatabaseError:
                raise CommandError("Provisioning failed; security audit storage unavailable.") from None
            raise CommandError("Provisioning failed; check target, password policy, confirmation and private output configuration.") from None
        self.stdout.write(f"Administrator {target_id} provisioned. Read the enrollment grant only from the new private output file.")

import os
from uuid import UUID, uuid4

from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError

from apps.admin_security.operators import authorize_operator, OperatorDenied
from apps.engagements.commands import CommandError as DomainError
from apps.coaching.services import provision_demo_coach
from shared.hidden_input import hidden_input


class Command(BaseCommand):
    help = "Controlled synthetic Coach eligibility only; no credential verification."

    def add_arguments(self, parser):
        parser.add_argument("--user-id", required=True)
        parser.add_argument("--operator-id", required=True)
        parser.add_argument("--confirm-synthetic", action="store_true")
        parser.add_argument("--revoke", action="store_true")
        parser.add_argument("--request-key", default=None)

    def handle(self, *args, **options):
        if (not options["confirm_synthetic"] or not settings.FCP_OPERATIONS_ENABLED or
                os.environ.get("FCP_ENVIRONMENT") not in {"test", "demo"} or not settings.PHONE_DEMO.enabled):
            raise CommandError("Controlled local synthetic operations context required")
        try:
            operator = authorize_operator(options["operator_id"], hidden_input("Operator authorization credential: "), "provision_demo_coach")
            result = provision_demo_coach(user_id=UUID(str(options["user_id"])), operator=operator,
                request_key=UUID(str(options["request_key"])) if options["request_key"] else uuid4(), revoke=options["revoke"])
        except (OperatorDenied, DomainError, DatabaseError, ObjectDoesNotExist, ValueError):
            raise CommandError("Coach eligibility operation denied or failed; no qualification claimed") from None
        self.stdout.write(f"Synthetic Coach offering {result.resource_id}; eligibility updated, credentials remain unverified.")

import time

from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, close_old_connections

from apps.public_auth.delivery import deliver_one


class Command(BaseCommand):
    help = "Deliver bounded encrypted authentication mail leases; never print codes or email bodies."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true", help="Process at most one due challenge.")

    def handle(self, *args, **options):
        while True:
            try:
                outcome = deliver_one()
            except DatabaseError:
                if options["once"]:
                    raise CommandError("Authentication mail storage is unavailable.") from None
                close_old_connections()
                time.sleep(1)
                continue
            if options["once"]:
                self.stdout.write(f"Mail worker outcome: {outcome}")
                return
            close_old_connections()
            if outcome == "idle":
                time.sleep(1)

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Generic superuser creation is disabled; use controlled operator provisioning."

    def handle(self, *args, **options):
        raise CommandError("Use provision_admin through the restricted operations profile.")

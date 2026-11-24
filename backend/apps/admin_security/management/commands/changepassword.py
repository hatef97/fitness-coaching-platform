from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Ordinary password changes are disabled; use controlled audited operator recovery."

    def add_arguments(self, parser):
        parser.add_argument("username", nargs="?")

    def handle(self, *args, **options):
        raise CommandError("Use controlled audited Administrator recovery; public accounts do not have passwords.")

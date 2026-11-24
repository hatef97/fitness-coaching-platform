from django.core.management.base import CommandError
from django.core.management.commands.makemigrations import Command as DjangoMakeMigrationsCommand
from django.conf import settings
from django.db import connection
from config.database_safety import verify_test_cluster


class Command(DjangoMakeMigrationsCommand):
    help = "Generate migrations only in the explicit isolated-test planning environment."

    def handle(self, *args, **options):
        if settings.SETTINGS_MODULE != "config.settings.test_database":
            raise CommandError("P1-002: makemigrations requires the isolated-test environment.")
        if connection.settings_dict["NAME"] == "fcp_test_control":
            verify_test_cluster()
        return super().handle(*args, **options)

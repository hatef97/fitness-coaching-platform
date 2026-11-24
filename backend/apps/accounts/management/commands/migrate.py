from django.core.management.base import CommandError
from django.core.management.commands.migrate import Command as DjangoMigrateCommand
from django.conf import settings
from django.db import connections


class Command(DjangoMigrateCommand):
    help = "Migrate only with explicit migration-owner or isolated-test authority."

    def handle(self, *args, **options):
        connection = connections[options["database"]]
        access = getattr(settings, "FCP_DATABASE_ACCESS", "runtime")
        isolated = (access == "isolated-test" and settings.SETTINGS_MODULE == "config.settings.test_database"
                    and connection.settings_dict["NAME"] == "test_fcp_identity")
        owner = (access == "migration" and settings.SETTINGS_MODULE == "config.settings.migration"
                 and connection.settings_dict["USER"] == "fcp_migrator")
        if not (isolated or owner):
            raise CommandError("P1-002: migrate requires an explicit migration-owner or isolated-test database; runtime authority is denied.")
        return super().handle(*args, **options)

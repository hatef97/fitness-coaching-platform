import pytest
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from config.database_safety import verify_test_cluster


@pytest.fixture(scope="session")
def django_db_modify_db_settings(request, django_db_blocker):
    # This supported pytest-django hook runs before destructive test DB setup.
    if request.config.getoption("nomigrations") or request.config.getoption("reuse_db"):
        raise ImproperlyConfigured("Use fresh migrated isolated databases; --no-migrations/--reuse-db are disabled.")
    with django_db_blocker.unblock():
        verify_test_cluster()


def pytest_configure(config):
    if settings.SETTINGS_MODULE not in {"config.settings.test", "config.settings.test_database"}:
        raise pytest.UsageError("Automated tests must not load runtime database settings.")

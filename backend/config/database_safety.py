"""Fail-closed authority for the dedicated, disposable PostgreSQL test cluster."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


TEST_CLUSTER_MARKER = "fcp-isolated-test-cluster-v1"


def isolated_test_database(environment):
    required = {
        "FCP_ENVIRONMENT": "test", "FCP_DATABASE_TEST_MODE": "isolated",
        "FCP_TEST_DATABASE_HOST": "postgres_test", "FCP_TEST_DATABASE_PORT": "5432",
        "FCP_TEST_DATABASE_USER": "fcp_test_runner", "FCP_TEST_DATABASE_NAME": "fcp_test_control",
        "FCP_TEST_DATABASE_TARGET": "test_fcp_identity",
    }
    if any(environment.get(key) != value for key, value in required.items()):
        raise ImproperlyConfigured("Database tests require the dedicated isolated PostgreSQL service and identity.")
    if any(environment.get(key) for key in ("DATABASE_HOST", "DATABASE_PORT", "DATABASE_NAME", "DATABASE_USER", "DATABASE_PASSWORD", "DATABASE_PASSWORD_FILE", "DATABASE_URL")):
        raise ImproperlyConfigured("Runtime database configuration is forbidden in the database-test runner.")
    location = environment.get("FCP_TEST_DATABASE_PASSWORD_FILE")
    if not location:
        raise ImproperlyConfigured("A separate test-only password file is required.")
    password = Path(location).read_text(encoding="utf-8").strip()
    if len(password) < 48:
        raise ImproperlyConfigured("The test-only password is unsafe.")
    return {
        "ENGINE": "django.db.backends.postgresql", "HOST": "postgres_test", "PORT": "5432",
        "NAME": "fcp_test_control", "USER": "fcp_test_runner", "PASSWORD": password,
        "CONN_MAX_AGE": 0, "OPTIONS": {"connect_timeout": 5},
        "TEST": {"NAME": "test_fcp_identity"},
    }


def verify_test_cluster():
    """Read-only handshake, performed before pytest-django may create/drop a DB."""
    from django.conf import settings
    from django.db import connections

    if settings.SETTINGS_MODULE != "config.settings.test_database":
        raise ImproperlyConfigured("Database tests must use config.settings.test_database.")
    database = connections["default"]
    expected = isolated_test_database(os.environ)
    if database.settings_dict["NAME"] != expected["NAME"] or any(
        database.settings_dict[key] != expected[key] for key in ("HOST", "PORT", "USER")
    ):
        raise ImproperlyConfigured("Test database settings were modified after validation.")
    if database.settings_dict["TEST"]["NAME"] != expected["TEST"]["NAME"] or database.settings_dict["TEST"].get("MIRROR"):
        raise ImproperlyConfigured("Unsafe test database target or mirror.")
    with database.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user, shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = current_database()")
        name, role, marker = cursor.fetchone()
        cursor.execute("SELECT rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname = current_user")
        privileges = cursor.fetchone()
    database.close()
    if (name, role, marker, privileges) != ("fcp_test_control", "fcp_test_runner", TEST_CLUSTER_MARKER, (False, True, False)):
        raise ImproperlyConfigured("The database-test cluster identity/authority check failed.")

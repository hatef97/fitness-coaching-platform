import os
from pathlib import Path
import subprocess
import sys

import pytest
from django.core.exceptions import ImproperlyConfigured

from config.database_safety import isolated_test_database


def test_database_tests_require_explicit_isolated_authority(tmp_path):
    password = tmp_path / "test-password"
    password.write_text("s" * 64)
    config = {
        "FCP_ENVIRONMENT": "test", "FCP_DATABASE_TEST_MODE": "isolated",
        "FCP_TEST_DATABASE_HOST": "postgres_test", "FCP_TEST_DATABASE_PORT": "5432",
        "FCP_TEST_DATABASE_USER": "fcp_test_runner", "FCP_TEST_DATABASE_NAME": "fcp_test_control",
        "FCP_TEST_DATABASE_TARGET": "test_fcp_identity", "FCP_TEST_DATABASE_PASSWORD_FILE": str(password),
    }
    actual = isolated_test_database(config)
    assert actual["NAME"] == "fcp_test_control"
    assert actual["TEST"]["NAME"] == "test_fcp_identity"
    assert actual["USER"] == "fcp_test_runner"
    for key, value in [
        ("FCP_ENVIRONMENT", "development"), ("FCP_ENVIRONMENT", "demo"),
        ("FCP_ENVIRONMENT", "staging"), ("FCP_ENVIRONMENT", "production"),
        ("FCP_DATABASE_TEST_MODE", ""), ("FCP_TEST_DATABASE_HOST", "postgres"),
        ("FCP_TEST_DATABASE_HOST", "127.0.0.1"), ("FCP_TEST_DATABASE_PORT", "5433"),
        ("FCP_TEST_DATABASE_USER", "fcp_app"), ("FCP_TEST_DATABASE_NAME", "fcp_demo"),
        ("FCP_TEST_DATABASE_TARGET", "fcp_development"), ("DATABASE_NAME", "fcp_demo"),
        ("DATABASE_HOST", "postgres"), ("DATABASE_USER", "fcp_app"),
    ]:
        with pytest.raises(ImproperlyConfigured):
            isolated_test_database({**config, key: value})


def run_guard_probe(arguments, environment=None):
    env = os.environ.copy()
    env.update(DJANGO_SETTINGS_MODULE="config.settings.test")
    env.update(environment or {})
    return subprocess.run([sys.executable, *arguments], cwd=Path(__file__).parents[1], env=env, capture_output=True, text=True, timeout=30)


def test_pytest_database_request_with_pure_settings_fails_before_database_creation():
    result = run_guard_probe(["-m", "pytest", "apps/accounts/tests/test_postgresql.py", "-k", "fresh_postgresql", "--ds=config.settings.test", "-o", "cache_dir=/tmp/fcp-guard-pytest-cache"])
    assert result.returncode != 0
    assert "Database tests must use config.settings.test_database" in result.stdout + result.stderr
    assert "Creating test database" not in result.stdout + result.stderr


@pytest.mark.parametrize("flag", ["--reuse-db", "--nomigrations"])
def test_database_setup_shortcuts_are_rejected_before_connection(tmp_path, flag):
    password = tmp_path / "test-only-password"
    password.write_text("s" * 64)
    environment = {
        "FCP_ENVIRONMENT": "test", "FCP_DATABASE_TEST_MODE": "isolated",
        "FCP_TEST_DATABASE_HOST": "postgres_test", "FCP_TEST_DATABASE_PORT": "5432",
        "FCP_TEST_DATABASE_USER": "fcp_test_runner", "FCP_TEST_DATABASE_NAME": "fcp_test_control",
        "FCP_TEST_DATABASE_TARGET": "test_fcp_identity", "FCP_TEST_DATABASE_PASSWORD_FILE": str(password),
    }
    result = run_guard_probe(["-m", "pytest", "apps/accounts/tests/test_postgresql.py", "-k", "fresh_postgresql", "--ds=config.settings.test_database", flag, "-o", "cache_dir=/tmp/fcp-guard-pytest-cache"], environment)
    assert result.returncode != 0
    assert "fresh migrated isolated databases" in result.stdout + result.stderr
    assert "Creating test database" not in result.stdout + result.stderr


def test_django_native_runner_cannot_initialize_the_pure_settings_database():
    result = run_guard_probe(["manage.py", "test", "accounts", "--noinput", "--settings=config.settings.test"])
    assert result.returncode != 0
    assert "Database tests must use config.settings.test_database" in result.stdout + result.stderr
    assert "Creating test database" not in result.stdout + result.stderr

import io
import os
from pathlib import Path
import secrets
import subprocess
import sys

import pytest
from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, override_settings
from django.views.decorators.debug import sensitive_variables


def gateway_client():
    return Client(enforce_csrf_checks=True, HTTP_HOST="localhost:8080",
                  HTTP_X_FCP_CLIENT_IP="127.0.0.1" if settings.PHONE_DEMO.enabled else "192.0.2.10",
                  HTTP_X_FORWARDED_PROTO="http")


@pytest.mark.parametrize("cookie_name", ["fcp_refresh", "__Secure-fcp_refresh"])
@sensitive_variables()
def test_exception_reporter_never_discloses_public_refresh_cookie(cookie_name, settings):
    import sys
    from django.test import RequestFactory
    from django.views.debug import ExceptionReporter
    settings.PUBLIC_REFRESH_COOKIE_NAME = cookie_name
    request = RequestFactory().post("/api/v1/auth/session/registration/verify/")
    credential = secrets.token_urlsafe(32)
    request.COOKIES[cookie_name] = credential
    try:
        raise RuntimeError("controlled reporter check")
    except RuntimeError:
        reporter = ExceptionReporter(request, *sys.exc_info())
        leaked = credential in reporter.get_traceback_text() or credential in reporter.get_traceback_html()
    assert leaked is False


def test_unsafe_bootstrap_rejects_missing_csrf_but_valid_proof_reaches_method_guard():
    client = gateway_client()
    denied = client.post("/api/v1/auth/csrf/", {})
    assert denied.status_code == 403
    assert denied.json()["code"] == "CSRF_FAILED"
    token = client.get("/api/v1/auth/csrf/").json()["csrfToken"]
    assert client.post("/api/v1/auth/csrf/", {}, HTTP_X_CSRFTOKEN=token).status_code == 405


@pytest.mark.parametrize("headers", [
    {"HTTP_X_FCP_CLIENT_IP": "not-an-ip"},
    {"HTTP_X_FORWARDED_PROTO": "https,http"},
    {"REMOTE_ADDR": "203.0.113.1"},
    {"HTTP_HOST": "untrusted.example"},
])
def test_gateway_and_host_claims_are_rejected(headers):
    assert gateway_client().get("/api/v1/auth/csrf/", **headers).status_code == 400


def test_administration_has_no_password_only_entry():
    for path in ["/admin/", "/admin/login/", "/admin/security/enroll/", "/admin/api-docs/"]:
        response = gateway_client().get(path)
        assert response.status_code == 403
        assert "no-store" in response.headers["Cache-Control"]
        assert 'dir="rtl"' in response.content.decode()
        assert "<form" not in response.content.decode()


def test_admin_csrf_failure_is_a_persian_html_response():
    response = gateway_client().post("/admin/login/", {})
    assert response.status_code == 403
    assert response.headers["Content-Type"].startswith("text/html")
    assert 'lang="fa"' in response.content.decode()


@pytest.mark.parametrize("command", ["migrate", "makemigrations"])
def test_schema_commands_refuse_runtime_authority(command):
    with override_settings(SETTINGS_MODULE="config.settings.local", FCP_DATABASE_ACCESS="runtime"), pytest.raises(CommandError, match="P1-002"):
        call_command(command, stdout=io.StringIO(), stderr=io.StringIO())


def test_custom_identity_does_not_enable_deployment_administration_or_default_user():
    assert settings.AUTH_USER_MODEL == "accounts.User"
    from django.contrib.auth import get_user_model
    assert get_user_model()._meta.db_table == "accounts_user"
    assert apps.is_installed("django.contrib.auth")
    assert apps.is_installed("django.contrib.admin")
    assert apps.is_installed("django.contrib.sessions")
    assert not any(model._meta.db_table == "auth_user" for model in apps.get_models())
    assert settings.FCP_ADMIN_LOGIN_ENABLED is False
    assert settings.AUTHENTICATION_BACKENDS == ["apps.admin_security.backends.AdministratorBackend"]


def test_system_checks_and_genuine_admin_assets_are_available_without_admin():
    call_command("check", stdout=io.StringIO())
    assert finders.find("admin/css/base.css") is not None


@override_settings(SECURE_SSL_REDIRECT=False, CSRF_COOKIE_SECURE=True, SESSION_COOKIE_SECURE=True)
def test_secure_profile_sets_secure_httponly_csrf_cookie():
    response = gateway_client().get("/api/v1/auth/csrf/", HTTP_X_FORWARDED_PROTO="https")
    assert response.cookies["fcp_csrf"]["secure"]
    assert response.cookies["fcp_csrf"]["httponly"]


def production_environment(tmp_path):
    env = os.environ.copy()
    key = tmp_path / "django-secret"
    password = tmp_path / "database-password"
    smtp_password = tmp_path / "smtp-password"
    key.write_text(secrets.token_urlsafe(64))
    password.write_text(secrets.token_urlsafe(64))
    smtp_password.write_text(secrets.token_urlsafe(32))
    env.update(
        DJANGO_SETTINGS_MODULE="config.settings.production", FCP_ENVIRONMENT="production",
        DJANGO_SECRET_KEY_FILE=str(key), DATABASE_PASSWORD_FILE=str(password),
        DJANGO_ALLOWED_HOSTS="fitness.example.test",
        DJANGO_CSRF_TRUSTED_ORIGINS="https://fitness.example.test",
        FCP_TRUSTED_PROXY_IPS="192.0.2.2",
        DATABASE_NAME="fcp_synthetic_config_test", EMAIL_HOST="smtp.example.test", EMAIL_PORT="587",
        EMAIL_HOST_USER="mailer@example.test", SMTP_PASSWORD_FILE=str(smtp_password),
        DEFAULT_FROM_EMAIL="no-reply@fitness.example.test",
    )
    return env


@pytest.mark.parametrize("override", [
    {"FCP_ENVIRONMENT": "demo"},
    {"DJANGO_CSRF_TRUSTED_ORIGINS": "http://fitness.example.test"},
    {"DJANGO_ALLOWED_HOSTS": "*"},
    {"DJANGO_ALLOWED_HOSTS": ".example.test"},
    {"DJANGO_CSRF_TRUSTED_ORIGINS": "https://*.example.test"},
    {"DJANGO_CSRF_TRUSTED_ORIGINS": "https://fitness.example.test/unexpected"},
    {"DJANGO_CSRF_TRUSTED_ORIGINS": "https://user:password@fitness.example.test"},
    {"FCP_TRUSTED_PROXY_IPS": "*"},
    {"EMAIL_HOST": "mailpit"},
    {"DJANGO_SECRET_KEY_FILE": ""},
])
def test_production_configuration_rejects_local_or_insecure_inputs(tmp_path, override):
    env = production_environment(tmp_path)
    env.update(override)
    result = subprocess.run([sys.executable, "manage.py", "check"], cwd=Path(__file__).parents[1],
                            env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "ImproperlyConfigured" in result.stderr


def test_production_configuration_checks_do_not_connect_to_database(tmp_path):
    result = subprocess.run([sys.executable, "manage.py", "check", "--deploy"],
                            cwd=Path(__file__).parents[1], env=production_environment(tmp_path),
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    assert "SystemCheckError" not in result.stderr


@pytest.mark.parametrize("override", [
    {"EMAIL_HOST_USER": ""}, {"SMTP_PASSWORD_FILE": ""},
    {"DEFAULT_FROM_EMAIL": "invalid-sender"}, {"EMAIL_HOST": "::1"},
    {"OTP_CHALLENGE_RETENTION_SECONDS": "-1"}, {"OTP_CHALLENGE_RETENTION_SECONDS": "86401"},
])
def test_production_requires_provider_identity_and_mounted_credential(tmp_path, override):
    env = production_environment(tmp_path)
    env.update(override)
    result = subprocess.run([sys.executable, "manage.py", "check"], cwd=Path(__file__).parents[1],
                            env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "ImproperlyConfigured" in result.stderr


def test_production_http_excludes_local_docs_inbox_and_uses_secure_cookies(tmp_path):
    program = '''
import django
django.setup()
from django.test import Client
client = Client(enforce_csrf_checks=True, HTTP_HOST="fitness.example.test", REMOTE_ADDR="192.0.2.2",
                HTTP_X_FCP_CLIENT_IP="203.0.113.2", HTTP_X_FORWARDED_PROTO="https")
for path in ["/api/docs/", "/api/schema/", "/_dev/mail/"]:
    assert client.get(path).status_code == 404
assert client.get("/admin/").status_code == 403
response = client.get("/api/v1/auth/csrf/")
assert response.status_code == 200
cookie = response.cookies["fcp_csrf"]
assert cookie["secure"] and cookie["httponly"] and cookie["samesite"] == "Strict"
print("Production HTTP boundary and secure CSRF cookie checks passed; no provider delivery or database connection.")
'''
    result = subprocess.run([sys.executable, "-c", program], cwd=Path(__file__).parents[1],
                            env=production_environment(tmp_path), capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr


def test_administration_wrapper_preserves_production_docs_and_cookie_boundary(tmp_path):
    env = production_environment(tmp_path)
    env["DJANGO_SETTINGS_MODULE"] = "config.settings.administration"
    program = '''
import django
django.setup()
from django.conf import settings
from django.urls import resolve, Resolver404
for path in ["/api/docs/", "/api/schema/"]:
    try:
        resolve(path)
    except Resolver404:
        pass
    else:
        raise AssertionError("Local interactive documentation exposed by deployed wrapper")
assert resolve("/admin/security/enroll/").url_name == "admin-enroll"
assert settings.SESSION_COOKIE_SECURE and settings.CSRF_COOKIE_SECURE
assert settings.SESSION_COOKIE_HTTPONLY and settings.SESSION_COOKIE_SAMESITE == "Strict"
assert settings.SESSION_COOKIE_PATH == "/admin/"
print("Deployed Administration wrapper retains private docs and secure scoped cookies; no database connection.")
'''
    result = subprocess.run([sys.executable, "-c", program], cwd=Path(__file__).parents[1],
                            env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr

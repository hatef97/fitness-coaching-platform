import os
from pathlib import Path

import django
from django.core.exceptions import ImproperlyConfigured
from config.phone_demo import configure_phone_demo

BASE_DIR = Path(__file__).resolve().parents[2]
PHONE_DEMO = configure_phone_demo(os.environ)
SECRET_KEY = ""  # The asset-only settings never serve HTTP.
DEBUG = False
FCP_OPERATIONS_ENABLED = False
DEFAULT_EXCEPTION_REPORTER_FILTER = "shared.exception_reports.PublicCredentialReporterFilter"
ALLOWED_HOSTS = []
ROOT_URLCONF = "config.urls"
ASGI_APPLICATION = "config.asgi.application"
AUTH_USER_MODEL = "accounts.User"
INSTALLED_APPS = [
    # Earlier apps override contrib.auth management commands. Keep its generic
    # password/superuser entry points behind controlled operator recovery.
    "apps.admin_security.apps.AdminSecurityConfig",
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.admin.apps.SimpleAdminConfig",
    "django.contrib.staticfiles",
    "django_otp",
    "rest_framework",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    "apps.accounts.apps.AccountsConfig",
    "apps.public_auth.apps.PublicAuthConfig",
    "apps.security_audit.apps.SecurityAuditConfig",
    "apps.coaching.apps.CoachingConfig",
    "apps.engagements.apps.EngagementsConfig",
    "apps.assessments.apps.AssessmentsConfig",
    "apps.finance.apps.FinanceConfig",
]
MIDDLEWARE = [
    "shared.middleware.PrivateResponseMiddleware",
    "shared.middleware.TrustedGatewayMiddleware",
    "shared.middleware.ApiRequestMiddleware",
    "shared.middleware.RestoreReadinessMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.admin_security.otp_middleware.AdministratorOTPMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "apps.admin_security.middleware.AdministratorGateMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "shared.api.api_exception_handler",
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "UNAUTHENTICATED_USER": None,
    "UNAUTHENTICATED_TOKEN": None,
}
SPECTACULAR_SETTINGS = {
    "TITLE": "Hamghadam Fitness Coaching Platform — Phase 2", "VERSION": "0.2.0-candidate",
    "OAS_VERSION": "3.1.0", "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_DIST": "SIDECAR", "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
    "REDOC_DIST": "SIDECAR", "COMPONENT_SPLIT_REQUEST": True,
}
DATA_UPLOAD_MAX_MEMORY_SIZE = 16384
# ASGI/body and parsed-file spools are bounded by upload_boundary and reside in
# the Phase2 backend's tmpfs. Ordinary API bodies retain their 16KiB limit.
FILE_UPLOAD_MAX_MEMORY_SIZE = 64*1024
try:
    OTP_CHALLENGE_RETENTION_SECONDS = int(os.environ.get("OTP_CHALLENGE_RETENTION_SECONDS", "86400"))
except ValueError:
    raise ImproperlyConfigured("OTP metadata retention must be a whole number of seconds.") from None
if not 0 <= OTP_CHALLENGE_RETENTION_SECONDS <= 86400:
    raise ImproperlyConfigured("OTP metadata retention must be between zero and 24 hours.")
DEFAULT_FROM_EMAIL = "no-reply@fitness.example.test"
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "HOST": os.environ.get("DATABASE_HOST", "postgres"),
    "PORT": os.environ.get("DATABASE_PORT", "5432"),
    "NAME": os.environ.get("DATABASE_NAME", ""),
    "USER": os.environ.get("DATABASE_USER", "fcp_app"),
    "PASSWORD": "",
    "CONN_MAX_AGE": 0,
}}
REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "1025"))
EMAIL_TIMEOUT = 10
LANGUAGE_CODE = "fa"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
STATIC_URL = "/django-static/"
STATIC_ROOT = BASE_DIR / "static-collected"
STATICFILES_DIRS = []
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
CSRF_COOKIE_NAME = "fcp_csrf"
PUBLIC_REFRESH_COOKIE_NAME = "__Secure-fcp_refresh"
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Strict"
CSRF_COOKIE_SECURE = True
CSRF_FAILURE_VIEW = "apps.public_auth.api.csrf_failure"
SESSION_COOKIE_NAME = "fcp_admin_session"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = "Strict"
SESSION_COOKIE_PATH = "/admin/"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = False
FCP_TRUSTED_PROXY_IPS = frozenset()
# Keep deployment access denied until controlled provisioning/enrollment is ready.
FCP_ADMIN_LOGIN_ENABLED = False
FCP_LIMITER_PREFIX = os.environ.get("FCP_LIMITER_PREFIX", "fcp:limits")
AUTHENTICATION_BACKENDS = ["apps.admin_security.backends.AdministratorBackend"]
SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_AGE = 28800
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 14}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
PASSWORD_HASHERS = ["django.contrib.auth.hashers.Argon2PasswordHasher"]
TEST_RUNNER = "config.testing.IsolatedDiscoverRunner"

"""Isolated local TLS verification; never a production configuration."""
from django.core.exceptions import ImproperlyConfigured
from .local import *

if (os.environ.get("FCP_ENVIRONMENT") != "test" or
        DATABASES["default"]["NAME"] != "fcp_tls_tests"):
    raise ImproperlyConfigured("TLS test settings require the isolated fcp_tls_tests database.")
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
PUBLIC_REFRESH_COOKIE_NAME = "__Secure-fcp_refresh"
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 0  # Local test CA only; no host-wide persistent HSTS change.

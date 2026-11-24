"""Exact isolated phone-demo HTTPS rehearsal; never production/deployment."""
from django.core.exceptions import ImproperlyConfigured
from .administration import *

if (os.environ.get("FCP_LOCAL_TLS_TEST") != "1" or not PHONE_DEMO.enabled or
        os.environ.get("FCP_ENVIRONMENT") != "demo" or
        DATABASES["default"]["NAME"] != "fcp_phone_demo" or
        set(CSRF_TRUSTED_ORIGINS) != {"https://localhost:8087", "https://127.0.0.1:8087"}):
    raise ImproperlyConfigured("HTTPS rehearsal requires the exact explicitly enabled local synthetic phone demo.")

CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
PUBLIC_REFRESH_COOKIE_NAME = "__Secure-fcp_refresh"
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 0  # Local private CA; do not persist a host-wide HSTS policy.

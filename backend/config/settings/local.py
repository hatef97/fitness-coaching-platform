import os

from django.core.exceptions import ImproperlyConfigured

from .base import *
from .environment import explicit_list, proxy_addresses, secret_file

if os.environ.get("FCP_ENVIRONMENT") not in {"development", "demo", "test"}:
    raise ImproperlyConfigured("Local settings require an explicit non-production environment.")
SECRET_KEY = secret_file("DJANGO_SECRET_KEY_FILE")
DATABASES["default"]["PASSWORD"] = secret_file("DATABASE_PASSWORD_FILE")
ALLOWED_HOSTS = explicit_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = explicit_list("DJANGO_CSRF_TRUSTED_ORIGINS")
FCP_TRUSTED_PROXY_IPS = proxy_addresses()
CSRF_COOKIE_SECURE = False
PUBLIC_REFRESH_COOKIE_NAME = "fcp_refresh"
SESSION_COOKIE_SECURE = False
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
# Local exceptions live only here. DEBUG remains false even in the local demo.

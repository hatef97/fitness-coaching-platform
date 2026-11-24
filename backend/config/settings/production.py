import os
from django.core.exceptions import ImproperlyConfigured

from .base import *
from .environment import explicit_list, production_origins, proxy_addresses, secret_file, provider_host, smtp_password
from apps.accounts.validation import canonical_email
from django.core.exceptions import ValidationError

if os.environ.get("FCP_ENVIRONMENT") != "production":
    raise ImproperlyConfigured("Production settings require the production environment.")
SECRET_KEY = secret_file("DJANGO_SECRET_KEY_FILE")
DATABASES["default"]["PASSWORD"] = secret_file("DATABASE_PASSWORD_FILE")
ALLOWED_HOSTS = explicit_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = production_origins()
EMAIL_HOST = provider_host(EMAIL_HOST)
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_USE_TLS = True
EMAIL_USE_SSL = False
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "").strip()
if not EMAIL_HOST_USER:
    raise ImproperlyConfigured("Production SMTP requires its configured provider identity.")
EMAIL_HOST_PASSWORD = smtp_password()
try:
    DEFAULT_FROM_EMAIL = canonical_email(os.environ.get("DEFAULT_FROM_EMAIL", ""))
except ValidationError:
    raise ImproperlyConfigured("Production SMTP requires a valid configured sender.") from None
FCP_TRUSTED_PROXY_IPS = proxy_addresses()

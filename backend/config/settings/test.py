import secrets

from .base import *

SECRET_KEY = secrets.token_urlsafe(64)
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]
CSRF_TRUSTED_ORIGINS = ["http://localhost:8080"]
FCP_TRUSTED_PROXY_IPS = frozenset({"127.0.0.1"})
CSRF_COOKIE_SECURE = False
PUBLIC_REFRESH_COOKIE_NAME = "fcp_refresh"
SESSION_COOKIE_SECURE = False
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
# Pure/regression tests remain database-free. The guarded fixture refuses DB setup
# here; database tests must explicitly select the separate test_database settings.
DATABASES["default"].update(NAME="fcp_p1001_unconnected_test", HOST="127.0.0.1", USER="fcp_no_database_access")

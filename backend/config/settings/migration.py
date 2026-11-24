"""Explicit one-shot migration authority; not an HTTP-serving configuration."""
import os

if os.environ.get("FCP_ENVIRONMENT") == "production":
    from .production import *
else:
    from .local import *

from .environment import secret_file

DATABASES["default"].update(USER="fcp_migrator", PASSWORD=secret_file("MIGRATION_DATABASE_PASSWORD_FILE"))
FCP_DATABASE_ACCESS = "migration"

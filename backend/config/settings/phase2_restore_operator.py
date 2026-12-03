"""One-shot trusted restore operation, never a web/worker settings module."""
from .phase2_restore import *
from .environment import secret_file

DATABASES['default'].update(USER='fcp_migrator',PASSWORD=secret_file('MIGRATION_DATABASE_PASSWORD_FILE'))
FCP_DATABASE_ACCESS='migration'

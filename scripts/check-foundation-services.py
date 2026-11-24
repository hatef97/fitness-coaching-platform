"""Read-only, P1-001-only service probe. Run on stdin inside the backend container."""
import json
import os
import smtplib

if os.environ.get("FCP_ENVIRONMENT") not in {"development", "demo", "test"}:
    raise RuntimeError("This foundation probe is restricted to local/demo/test.")

import django
django.setup()
from django.conf import settings
from django.db import connection
from redis import Redis

with connection.cursor() as cursor:
    cursor.execute("SELECT current_user, rolsuper, rolcreatedb FROM pg_roles WHERE rolname = current_user")
    role, superuser, createdb = cursor.fetchone()
    cursor.execute("SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public'")
    tables = cursor.fetchone()[0]
    cursor.execute("SHOW server_version")
    version = cursor.fetchone()[0]
redis_ok = Redis.from_url(settings.REDIS_URL).ping()
with smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=5) as smtp:
    smtp_code = smtp.noop()[0]
result = {
    "environment": os.environ["FCP_ENVIRONMENT"], "database_role": role,
    "superuser": superuser, "can_create_database": createdb,
    "public_table_count": tables, "postgres_version": version,
    "redis_ping": redis_ok, "smtp_noop_status": smtp_code,
}
print(json.dumps(result))
assert role == "fcp_app" and not superuser and not createdb and tables == 0
assert redis_ok and smtp_code == 250

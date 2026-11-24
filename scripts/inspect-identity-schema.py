"""Inspect only the P1-002 isolated rehearsal; verify runtime rights with rolled-back writes."""
import json
import os
from pathlib import Path
import uuid

import django
import psycopg
from psycopg.errors import InsufficientPrivilege

django.setup()
from django.db import connection

database = connection.settings_dict
if (os.environ.get("FCP_ENVIRONMENT"), database["HOST"], database["NAME"], database["USER"]) != (
    "test", "postgres_test", "test_fcp_migrations", "fcp_migrator"
):
    raise RuntimeError("Schema verification is restricted to the isolated migration rehearsal.")

with connection.cursor() as cursor:
    cursor.execute("SELECT shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = current_database()")
    if cursor.fetchone()[0] != "fcp-isolated-migration-rehearsal-v1":
        raise RuntimeError("Wrong migration-rehearsal cluster marker.")
    cursor.execute("SELECT version(), current_user, current_database()")
    version, owner, name = cursor.fetchone()
    cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename")
    tables = []
    for (table,) in cursor.fetchall():
        cursor.execute("SELECT column_name, data_type, udt_name, is_nullable, column_default, character_maximum_length FROM information_schema.columns WHERE table_schema = 'public' AND table_name = %s ORDER BY ordinal_position", [table])
        columns = [dict(zip(("name", "type", "postgres_type", "nullable", "default", "maximum_length"), row)) for row in cursor.fetchall()]
        cursor.execute("SELECT conname, contype, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = %s::regclass ORDER BY conname", [table])
        constraints = [dict(zip(("name", "kind", "definition"), row)) for row in cursor.fetchall()]
        cursor.execute("SELECT indexname, indexdef FROM pg_indexes WHERE schemaname = 'public' AND tablename = %s ORDER BY indexname", [table])
        indexes = [dict(zip(("name", "definition"), row)) for row in cursor.fetchall()]
        tables.append({"table": table, "columns": columns, "constraints": constraints, "indexes": indexes})
    cursor.execute("SELECT app, name, applied FROM django_migrations ORDER BY applied, app, name")
    migrations = [{"app": app, "name": migration, "applied": applied.isoformat()} for app, migration, applied in cursor.fetchall()]

parameters = connection.get_connection_params()
parameters.update(user="fcp_app", password=Path(os.environ["DATABASE_PASSWORD_FILE"]).read_text().strip())
with psycopg.connect(**parameters) as runtime:
    with runtime.cursor() as cursor:
        cursor.execute("SELECT current_user, rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname = current_user")
        role, superuser, createdb, createrole = cursor.fetchone()
        assert (role, superuser, createdb, createrole) == ("fcp_app", False, False, False)
        for sql in ("CREATE TABLE p1002_runtime_forbidden (id integer)", "ALTER TABLE accounts_user ADD COLUMN p1002_runtime_forbidden integer"):
            try:
                with runtime.transaction():
                    cursor.execute(sql)
            except InsufficientPrivilege:
                pass
            else:
                raise AssertionError("Runtime DDL unexpectedly permitted")
        identity = uuid.uuid4()
        cursor.execute("INSERT INTO accounts_user (id, email, account_category, display_name, password, is_active, is_staff, is_superuser, email_verified_at, admin_security_version, mfa_version, created_at, updated_at) VALUES (%s, %s, 'ATHLETE', '', '!synthetic-unusable', true, false, false, now(), 0, 0, now(), now())", [identity, "runtime-probe@example.test"])
        cursor.execute("SELECT id FROM accounts_user WHERE id = %s", [identity])
        assert cursor.fetchone()[0] == identity
        if "security_audit_event" in {table["table"] for table in tables}:
            event_id = uuid.uuid4()
            cursor.execute("INSERT INTO security_audit_event (id, action, outcome, occurred_at, target_id, target_reference, operator_id, unverified_operator_claim, administrator_actor_id, correlation_id, reason) VALUES (%s, 'PROVISION_ADMIN', 'SUCCESS', now(), NULL, NULL, 'isolated-probe', '', NULL, %s, 'rolled back runtime permissions probe')", [event_id, uuid.uuid4()])
            cursor.execute("SELECT id FROM security_audit_event WHERE id = %s", [event_id])
            assert cursor.fetchone()[0] == event_id
            for sql in ("UPDATE security_audit_event SET reason='forbidden' WHERE id=%s",
                        "DELETE FROM security_audit_event WHERE id=%s",
                        "TRUNCATE security_audit_event"):
                try:
                    with runtime.transaction():
                        cursor.execute(sql, [event_id] if "%s" in sql else None)
                        raise AssertionError("Runtime audit mutation unexpectedly permitted")
                except InsufficientPrivilege:
                    pass
    runtime.rollback()

result = {"database": name, "migration_owner": owner, "postgres_version": version, "tables": tables, "applied_migrations": migrations, "runtime_probe": {"role": role, "superuser": superuser, "createdb": createdb, "createrole": createrole, "create_denied": True, "alter_denied": True, "insert_select_rolled_back": True, "audit_update_delete_truncate_denied": "security_audit_event" in {table["table"] for table in tables}}}
Path("/evidence/schema.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"database": name, "tables": [table["table"] for table in tables], "runtime_probe": result["runtime_probe"], "evidence": "/evidence/schema.json"}))

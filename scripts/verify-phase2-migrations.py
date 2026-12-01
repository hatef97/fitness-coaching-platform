"""Actual fresh/populated migration rehearsal only on the marked Phase2 DB."""
import json
import os
from pathlib import Path
import sys
import secrets
import hashlib
from datetime import timedelta
from tempfile import TemporaryDirectory

import psycopg
from phase2_test_target import EXPECTED, require_target


def main():
    require_target("/run/phase2-target.json")
    password = Path("/run/secrets/migration_password").read_text().strip()
    with psycopg.connect(host="postgres_test", dbname=EXPECTED["database"], user="fcp_migrator", password=password, connect_timeout=5) as connection:
        actual = connection.execute("SELECT current_database(),current_user,shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()").fetchone()
        if actual != (EXPECTED["database"], "fcp_migrator", "fcp-phase2-isolated-v1"):
            raise ValueError("Migration target marker mismatch")
    os.environ.update(
        DJANGO_SETTINGS_MODULE="config.settings.migration", FCP_ENVIRONMENT="test",
        DATABASE_HOST="postgres_test", DATABASE_NAME=EXPECTED["database"], DATABASE_USER="fcp_app",
        DATABASE_PASSWORD_FILE="/run/secrets/database_password",
        MIGRATION_DATABASE_PASSWORD_FILE="/run/secrets/migration_password",
        DJANGO_SECRET_KEY_FILE="/run/secrets/django_secret", DJANGO_ALLOWED_HOSTS="localhost",
        DJANGO_CSRF_TRUSTED_ORIGINS="http://localhost:8088", FCP_TRUSTED_PROXY_IPS="127.0.0.1",
    )
    sys.path.insert(0, "/app")
    import django
    django.setup()
    from django.core.management import call_command
    from django.contrib.auth import get_user_model
    from django.contrib.auth.hashers import make_password
    from django.db import connection
    from django.apps import apps
    from django.db.migrations.loader import MigrationLoader
    from django.db.migrations.state import ProjectState
    from django.db.migrations.autodetector import MigrationAutodetector
    from django.utils import timezone
    from django.utils import translation
    from apps.accounts.models import AthleteProfile, CoachProfile
    from apps.public_auth.models import PublicSession
    from apps.admin_security.models import AdminTOTPDevice, RecoveryCode, EnrollmentGrant
    from django.contrib.sessions.models import Session
    from cryptography.fernet import Fernet
    User = get_user_model()
    models = (User, AthleteProfile, CoachProfile, PublicSession, AdminTOTPDevice, RecoveryCode, EnrollmentGrant, Session)
    # Compare existing columns/rows BEFORE the first forward migration too.
    # New additive columns are allowed; no old value may silently change.
    # These transient row values are never printed or written into evidence.
    from psycopg import sql
    existing_tables=set(connection.introspection.table_names())
    forward_before={}
    for model in models:
        table=model._meta.db_table
        if table not in existing_tables:continue
        with connection.cursor() as cursor:
            columns=[item.name for item in connection.introspection.get_table_description(cursor,table)]
            query=sql.SQL('SELECT {} FROM {} ORDER BY {}').format(
                sql.SQL(',').join(map(sql.Identifier,columns)),sql.Identifier(table),sql.Identifier(model._meta.pk.column))
            cursor.execute(query)
            forward_before[table]=(query,cursor.fetchall())
    call_command("migrate", interactive=False, verbosity=1)
    for table,(query,previous) in forward_before.items():
        with connection.cursor() as cursor:
            cursor.execute(query)
            if cursor.fetchall()!=previous:
                raise RuntimeError('Forward migration changed an existing identity/security row')
    user, created = User.objects.get_or_create(
        email="phase2-rehearsal@example.test",
        defaults={"account_category": "ATHLETE", "email_verified_at": timezone.now(), "password": "!synthetic-unusable", "display_name": "Synthetic Rehearsal"},
    )
    AthleteProfile.objects.get_or_create(user=user)
    coach, _ = User.objects.get_or_create(phone="+989000000001", defaults={
        "identity_kind": "PHONE_DEMO", "account_category": "COACH",
        "demo_otp_confirmed_at": timezone.now(), "password": "!synthetic-unusable",
        "display_name": "Synthetic Demo Coach"})
    CoachProfile.objects.get_or_create(user=coach)
    admin, _ = User.objects.get_or_create(email="phase2-rehearsal-admin@example.test", defaults={
        "account_category": "ADMINISTRATOR", "is_staff": True,
        "password": make_password(secrets.token_urlsafe(32)),
        "display_name": "Synthetic Administrator"})
    # Ephemeral synthetic factor: no usable secret/password is logged or retained.
    AdminTOTPDevice.objects.get_or_create(user=admin, defaults={"name": "Synthetic factor",
        "issued_mfa_version": admin.mfa_version, "confirmed": True,
        "secret_ciphertext": Fernet(Fernet.generate_key()).encrypt(secrets.token_bytes(20)).decode()})
    RecoveryCode.objects.get_or_create(user=admin, defaults={"issued_mfa_version": admin.mfa_version,
        "code_digest": hashlib.sha256(secrets.token_bytes(32)).hexdigest()})
    EnrollmentGrant.objects.get_or_create(user=admin, defaults={"issued_mfa_version": admin.mfa_version,
        "token_digest": hashlib.sha256(secrets.token_bytes(32)).hexdigest(),
        "expires_at": timezone.now() + timedelta(hours=1), "operator_id": "synthetic-rehearsal"})
    PublicSession.objects.get_or_create(user=coach, defaults={
        "refresh_digest": hashlib.sha256(secrets.token_bytes(32)).hexdigest(),
        "expires_at": timezone.now() + timedelta(days=1)})
    Session.objects.get_or_create(session_key="synthetic-migration-rehearsal", defaults={
        "session_data": "non-identifying-synthetic-session", "expire_date": timezone.now() + timedelta(days=1)})
    def snapshot():
        return {model._meta.label: list(model.objects.order_by("pk").values()) for model in models}
    before = snapshot()
    with TemporaryDirectory(prefix="fcp-phase2-private-") as directory:
        private = Path(directory) / "synthetic.enc"
        private.write_bytes(Fernet(Fernet.generate_key()).encrypt(b"non-identifying synthetic private fixture"))
        private_digest = hashlib.sha256(private.read_bytes()).digest()
        call_command("migrate", interactive=False, verbosity=1)
        # The delivered makemigrations command deliberately permits only its
        # original isolated-test settings. Keep that guard unchanged; perform
        # this read-only comparison after our own marked-target checks instead.
        with translation.override(None):
            loader = MigrationLoader(connection)
            changes = MigrationAutodetector(loader.project_state(), ProjectState.from_apps(apps)).changes(graph=loader.graph)
        if changes:
            print(json.dumps({"model_state_changes": {app: [operation.describe() for migration in migrations for operation in migration.operations] for app, migrations in changes.items()}}))
            raise RuntimeError("Model state differs from delivered migrations")
        if before != snapshot() or private_digest != hashlib.sha256(private.read_bytes()).digest():
            raise RuntimeError("Populated identity, session, factor or private fixture changed")
    if user.has_usable_password() or coach.has_usable_password() or coach.phone_verified_at is not None:
        raise RuntimeError("Delivered public authentication boundary changed")
    tables = connection.introspection.table_names()
    if "auth_user" in tables or not {"accounts_user", "public_auth_publicsession", "security_audit_event"} <= set(tables):
        raise RuntimeError("Delivered Phase1 schema missing")
    runtime_counter_restricted = None
    if "engagements_engagement" in tables:
        runtime_password = Path('/run/secrets/database_password').read_text().strip()
        with psycopg.connect(host='postgres_test', dbname=EXPECTED['database'], user='fcp_app',
                password=runtime_password, connect_timeout=5) as runtime:
            permissions = runtime.execute("""SELECT has_column_privilege(current_user,'coaching_coachoffering','occupied_count','UPDATE'),
                has_column_privilege(current_user,'coaching_coachoffering','capacity_limit','UPDATE'),
                has_function_privilege(current_user,'fcp_engagement_guard()','EXECUTE'),
                has_schema_privilege(current_user,'public','CREATE')""").fetchone()
            if permissions != (False, True, False, False):
                raise RuntimeError('Runtime capacity/function grants are unsafe')
            runtime.commit()
            try:
                runtime.execute('UPDATE coaching_coachoffering SET occupied_count=occupied_count WHERE false')
            except psycopg.errors.InsufficientPrivilege:
                runtime.rollback()
                runtime_counter_restricted = True
            else:
                raise RuntimeError('Runtime counter assignment was unexpectedly permitted')
    return {"fresh_or_repeated_rehearsal": True, "synthetic_fixture_created": created,
        "forward_existing_tables_checked": len(forward_before),
        "forward_existing_rows_preserved": True if forward_before else None,
        "populated_identity_sessions_profiles_mfa_preserved": True, "private_fixture_preserved": True,
        "physical_table_count": len(tables), "migration_noop": True,
        "runtime_counter_restricted": runtime_counter_restricted,
        "limitation": "Delivered Phase1 baseline only; each future Phase2 migration requires populated upgrade verification"}


if __name__ == "__main__":
    try:
        print(json.dumps(main(), sort_keys=True))
    except Exception as error:
        print(json.dumps({"error": type(error).__name__, "verification": "failed"}))
        sys.exit(1)

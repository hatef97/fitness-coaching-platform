"""Rehearse the real expand history only inside pytest's guarded disposable PG DB."""
from datetime import timedelta
import secrets

import pytest
from django.contrib.auth.hashers import make_password
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone


@pytest.mark.django_db(transaction=True)
def test_populated_legacy_migration_preserves_identity_profile_admin_factors_challenges_and_sessions():
    assert connection.settings_dict["NAME"] == "test_fcp_identity"
    executor = MigrationExecutor(connection)
    final_targets = executor.loader.graph.leaf_nodes()
    original = {"accounts": "0004_athleteprofile_coachprofile", "public_auth": "0002_publicsession"}
    old_targets = [(app, original.get(app, migration)) for app, migration in final_targets]
    executor.migrate(old_targets)
    old = executor.loader.project_state(old_targets).apps
    User = old.get_model("accounts", "User")
    now = timezone.now()
    password = secrets.token_urlsafe(48)
    try:
        athlete = User.objects.create(email="migration-athlete@example.test", account_category="ATHLETE",
            email_verified_at=now, password="!unusable", display_name="Synthetic athlete")
        coach = User.objects.create(email="migration-coach@example.test", account_category="COACH",
            email_verified_at=now, password="!unusable", display_name="Synthetic coach")
        admin = User.objects.create(email="migration-admin@example.test", account_category="ADMINISTRATOR",
            is_staff=True, password=make_password(password), admin_security_version=4, mfa_version=7)
        old.get_model("accounts", "AthleteProfile").objects.create(user=athlete)
        old.get_model("accounts", "CoachProfile").objects.create(user=coach, credential_verified=False)
        old.get_model("admin_security", "AdminTOTPDevice").objects.create(user=admin, name="Preserved factor",
            confirmed=True, issued_mfa_version=7, secret_ciphertext="encrypted-fixture-not-a-secret", last_accepted_step=12)
        old.get_model("admin_security", "RecoveryCode").objects.create(user=admin, issued_mfa_version=7,
            code_digest="a" * 64, consumed_at=now)
        old.get_model("sessions", "Session").objects.create(session_key="preserved-admin-session",
            session_data="opaque-fixture-not-a-live-session", expire_date=now + timedelta(hours=3))
        sessions = old.get_model("public_auth", "PublicSession")
        sessions.objects.create(user=athlete, refresh_digest="b" * 64, expires_at=now + timedelta(hours=2))
        sessions.objects.create(user=coach, refresh_digest="c" * 64, expires_at=now + timedelta(hours=1), revoked_at=now)
        old.get_model("public_auth", "OTPChallenge").objects.create(email=athlete.email, purpose="LOGIN",
            subject_user=athlete, eligible=True, code_digest="d" * 64,
            mail_payload_ciphertext="encrypted-outbox-fixture", expires_at=now + timedelta(minutes=5))
        models = [("accounts", "User"), ("accounts", "AthleteProfile"), ("accounts", "CoachProfile"),
            ("admin_security", "AdminTOTPDevice"), ("admin_security", "RecoveryCode"),
            ("sessions", "Session"), ("public_auth", "PublicSession"), ("public_auth", "OTPChallenge")]
        snapshots = {}
        for app, name in models:
            model = old.get_model(app, name)
            fields = [field.attname for field in model._meta.local_fields]
            snapshots[(app, name)] = (fields, list(model.objects.order_by(model._meta.pk.name).values_list(*fields)))
        executor = MigrationExecutor(connection)
        executor.migrate(final_targets)
        current = executor.loader.project_state(final_targets).apps
        for (app, name), (fields, expected) in snapshots.items():
            model = current.get_model(app, name)
            actual = list(model.objects.order_by(model._meta.pk.name).values_list(*fields))
            if actual != expected:
                raise AssertionError("Existing fields/relationships changed in " + app + "." + name)
        from apps.accounts.models import User as CurrentUser
        assert CurrentUser.objects.get(pk=admin.pk).check_password(password)
        assert CurrentUser.objects.filter(identity_kind="EMAIL", phone__isnull=True,
            phone_verified_at__isnull=True, demo_otp_confirmed_at__isnull=True).count() == 3
        assert current.get_model("public_auth", "OTPChallenge").objects.get().channel == "EMAIL"
    finally:
        # Restore the disposable test schema even if the assertion fails; never
        # apply this backwards rehearsal to a local development/demo database.
        MigrationExecutor(connection).migrate(final_targets)

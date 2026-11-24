from concurrent.futures import ThreadPoolExecutor
import io
import secrets
from threading import Barrier
import uuid

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import DataError, IntegrityError, close_old_connections, connection, connections, transaction
from django.utils import timezone


@pytest.mark.django_db
def test_fresh_postgresql_schema_uses_only_the_custom_identity():
    User = get_user_model()
    user = User.objects.create_user(" Person+Tag@EXAMPLE.COM ", account_category="ATHLETE", email_verified_at=timezone.now())
    retrieved = User.objects.get_by_natural_key("PERSON+TAG@EXAMPLE.COM")
    assert retrieved.id == user.id
    assert isinstance(retrieved.id, uuid.UUID)
    assert retrieved.email == "person+tag@example.com"
    assert not retrieved.has_usable_password()
    assert connection.vendor == "postgresql"
    assert connection.settings_dict["NAME"] == "test_fcp_identity"
    tables = set(connection.introspection.table_names())
    assert "accounts_user" in tables
    assert "auth_user" not in tables
    assert "django_session" in tables
    assert "django_admin_log" in tables
    assert "admin_security_admintotpdevice" in tables
    assert "public_auth_otpchallenge" in tables
    assert {"accounts_athleteprofile", "accounts_coachprofile", "public_auth_publicsession"} <= tables


@pytest.mark.django_db
@pytest.mark.parametrize("email", ["UPPER@example.com", " person@example.com", "person@example.com ", "per\tson@example.com", "کاربر@example.com", "person@example.com\n", '"a\x01b"@example.com', '"a\x7fb"@example.com'])
def test_direct_writes_cannot_store_noncanonical_email(email):
    User = get_user_model()
    with pytest.raises(IntegrityError), transaction.atomic():
        # bulk_create deliberately bypasses save()/clean()/manager normalization.
        User.objects.bulk_create([User(email=email, account_category="ATHLETE", email_verified_at=timezone.now())])


@pytest.mark.django_db
@pytest.mark.parametrize("overrides", [
    {"account_category": "UNKNOWN"}, {"account_category": ""}, {"account_category": "ATHLETE,COACH"},
    {"account_category": "athlete"}, {"is_staff": True}, {"is_superuser": True},
    {"account_category": "COACH", "is_staff": True, "is_superuser": True},
    {"account_category": "ADMINISTRATOR", "password": "argon2$synthetic", "is_staff": False},
    {"account_category": "ADMINISTRATOR", "password": "argon2$synthetic", "is_superuser": True},
    {"email_verified_at": None}, {"password": "argon2$synthetic"},
    {"account_category": "ADMINISTRATOR", "is_staff": True},
    {"account_category": "ADMINISTRATOR", "is_staff": True, "password": "plain-text"},
    {"is_active": None}, {"admin_security_version": -1}, {"mfa_version": -1},
    {"display_name": "a"},
])
def test_database_rejects_invalid_category_and_security_state(overrides):
    User = get_user_model()
    values = {"email": "person@example.com", "account_category": "ATHLETE", "email_verified_at": timezone.now(), **overrides}
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.bulk_create([User(**values)])


def identity_values(category, **overrides):
    values = {"account_category": category, "email_verified_at": timezone.now(), **overrides}
    if category == "ADMINISTRATOR":
        # Test-only synthetic hash envelope for direct constraint tests, never a login credential.
        values.update(is_staff=True, password="argon2$synthetic-not-an-authenticator")
    return values


@pytest.mark.django_db
@pytest.mark.parametrize("category,active,superuser", [
    ("ATHLETE", True, False), ("ATHLETE", False, False),
    ("COACH", True, False), ("COACH", False, False),
    ("ADMINISTRATOR", True, False), ("ADMINISTRATOR", False, False),
    ("ADMINISTRATOR", True, True), ("ADMINISTRATOR", False, True),
])
def test_valid_category_and_activity_states_remain_representable(category, active, superuser):
    User = get_user_model()
    user = User(email="person@example.com", **identity_values(category, is_active=active, is_superuser=superuser))
    User.objects.bulk_create([user])
    actual = User.objects.get(pk=user.id)
    assert (actual.account_category, actual.is_active, actual.is_superuser) == (category, active, superuser)


@pytest.mark.django_db
@pytest.mark.parametrize("first,second", [("ATHLETE", "COACH"), ("ATHLETE", "ADMINISTRATOR"), ("ADMINISTRATOR", "COACH")])
def test_direct_duplicate_email_is_unique_across_categories(first, second):
    User = get_user_model()
    original = User(email="person@example.com", **identity_values(first))
    User.objects.bulk_create([original])
    with pytest.raises(IntegrityError) as error, transaction.atomic():
        User.objects.bulk_create([User(email="person@example.com", **identity_values(second))])
    assert error.value.__cause__.sqlstate == "23505"
    assert User.objects.get(email="person@example.com").id == original.id


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("first,second", [("ATHLETE", "COACH"), ("ATHLETE", "ADMINISTRATOR"), ("COACH", "ADMINISTRATOR")])
def test_concurrent_equivalent_email_creates_exactly_one_identity(first, second):
    from apps.accounts.validation import canonical_email

    User = get_user_model()
    barrier = Barrier(2, timeout=10)

    def insert(category, email):
        close_old_connections()
        try:
            user = User(email=canonical_email(email), **identity_values(category))
            with transaction.atomic():
                barrier.wait()
                User.objects.bulk_create([user])
            return "created", user.id
        except IntegrityError as error:
            return error.__cause__.sqlstate, None
        finally:
            connections["default"].close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        attempts = [executor.submit(insert, first, " Person+Tag@EXAMPLE.COM "), executor.submit(insert, second, "person+tag@example.com")]
        results = [attempt.result(timeout=20) for attempt in attempts]
    assert sorted(status for status, _ in results) == ["23505", "created"]
    assert User.objects.count() == 1
    assert User.objects.get(email="person+tag@example.com").id == next(identity for status, identity in results if status == "created")


@pytest.mark.django_db
def test_uuid_primary_key_rejects_duplicate_and_invalid_identity():
    User = get_user_model()
    original = User.objects.create_user("one@example.com", **identity_values("ATHLETE"))
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.bulk_create([User(id=original.id, email="two@example.com", **identity_values("COACH"))])
    with pytest.raises(DataError), transaction.atomic(), connection.cursor() as cursor:
        cursor.execute("UPDATE accounts_user SET id = %s WHERE id = %s", ["invalid-uuid", original.id])
    assert User.objects.count() == 1


@pytest.mark.django_db
def test_admin_password_storage_is_argon2_without_enabling_admin_access():
    from django.core.exceptions import ValidationError
    User = get_user_model()
    password = secrets.token_urlsafe(32)
    admin = User.objects.create_user("Admin@EXAMPLE.COM", password=password, account_category="ADMINISTRATOR", is_staff=True)
    assert admin.password.startswith("argon2$")
    assert admin.check_password(password)
    public = User(email="public@example.com", **identity_values("ATHLETE"))
    with pytest.raises(ValidationError):
        public.set_password(password)


@pytest.mark.django_db(transaction=True)
def test_repeated_migrations_are_noop_and_preserve_existing_identity():
    User = get_user_model()
    user = User.objects.create_user("existing@example.com", **identity_values("ATHLETE"))
    output = io.StringIO()
    call_command("migrate", interactive=False, stdout=output)
    assert "No migrations to apply" in output.getvalue()
    call_command("makemigrations", check=True, dry_run=True, stdout=io.StringIO())
    assert User.objects.get(pk=user.id).email == "existing@example.com"

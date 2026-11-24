from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import IntegrityError, close_old_connections, transaction, connection
import uuid
from django.utils import timezone

from apps.accounts.models import User


def demo_user(**overrides):
    fields = {"email": None, "phone": "+989123456789", "identity_kind": "PHONE_DEMO",
        "account_category": "ATHLETE", "demo_otp_confirmed_at": timezone.now()}
    fields.update(overrides)
    return User(**fields)


@pytest.mark.django_db
def test_phone_identity_needs_no_fabricated_email_or_phone_ownership_claim():
    user = demo_user()
    user.save()
    stored = User.objects.get(pk=user.pk)
    assert stored.email is None and stored.email_verified_at is None
    assert stored.phone == "+989123456789" and stored.phone_verified_at is None
    assert stored.demo_otp_confirmed_at is not None and not stored.has_usable_password()
    assert str(stored) == stored.phone


@pytest.mark.django_db
@pytest.mark.parametrize("change", [
    {"phone": "09123456789"}, {"phone": "+98912345678"}, {"phone": ""}, {"phone": None},
    {"phone": "+98912345678\n"}, {"email": "fake@example.test"},
    {"demo_otp_confirmed_at": None}, {"phone_verified_at": timezone.now()},
    {"email_verified_at": timezone.now()}, {"identity_kind": "UNKNOWN"},
    {"account_category": "ADMINISTRATOR", "is_staff": True, "password": "argon2$synthetic"},
])
def test_database_rejects_invalid_phone_or_demo_identity_context(change):
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.bulk_create([demo_user(**change)])


@pytest.mark.django_db
def test_legacy_email_rows_keep_values_and_nullable_phone_without_a_uniqueness_collision():
    for address in ["legacy-one@example.test", "legacy-two@example.test"]:
        user = User.objects.create_user(address, account_category="ATHLETE", email_verified_at=timezone.now())
        stored = User.objects.get(pk=user.pk)
        assert stored.email == address and stored.phone is None and stored.identity_kind == "EMAIL"
        assert stored.demo_otp_confirmed_at is None and stored.phone_verified_at is None
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.bulk_create([User(email=None, account_category="ATHLETE", email_verified_at=timezone.now())])


@pytest.mark.django_db(transaction=True)
def test_concurrent_phone_identity_inserts_have_one_database_winner():
    barrier = Barrier(2)

    def insert():
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            try:
                with transaction.atomic():
                    demo_user().save()
                return True
            except IntegrityError:
                return False
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: insert(), range(2)))
    assert sorted(results) == [False, True]
    assert User.objects.filter(phone="+989123456789").count() == 1


@pytest.mark.django_db
def test_existing_email_application_can_insert_using_its_original_column_contract():
    identity = uuid.uuid4()
    with connection.cursor() as cursor:
        cursor.execute("""INSERT INTO accounts_user
            (id,email,password,account_category,display_name,is_active,is_staff,is_superuser,
             email_verified_at,admin_security_version,mfa_version,created_at,updated_at)
            VALUES (%s,'old-binary@example.test','!synthetic','ATHLETE','',true,false,false,
                    now(),0,0,now(),now())""", [identity])
    stored = User.objects.get(pk=identity)
    assert stored.identity_kind == "EMAIL" and stored.phone is None

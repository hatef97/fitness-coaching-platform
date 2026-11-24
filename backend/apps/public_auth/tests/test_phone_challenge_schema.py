from datetime import timedelta

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.public_auth.models import OTPChallenge


@pytest.mark.django_db
def test_phone_demo_challenge_has_an_explicit_nonmail_channel_without_plaintext_outbox():
    now = timezone.now()
    challenge = OTPChallenge.objects.create(channel="PHONE_DEMO", phone="+989123456789", email=None,
        purpose="REGISTRATION", selected_category="COACH", eligible=True,
        code_digest="0" * 64, expires_at=now + timedelta(minutes=5), delivery_status="SUPPRESSED")
    stored = OTPChallenge.objects.get(pk=challenge.pk)
    assert stored.channel == "PHONE_DEMO" and stored.mail_payload_ciphertext is None
    assert stored.email is None and stored.phone == "+989123456789"


@pytest.mark.django_db
@pytest.mark.parametrize("overrides", [
    {"email": "fake@example.test"}, {"phone": None}, {"phone": "09123456789"},
    {"channel": "EMAIL"}, {"channel": "SMS"}, {"mail_payload_ciphertext": "forbidden"},
    {"delivery_status": "PENDING"}, {"delivery_status": "LEASED"}, {"delivery_status": "SENT"},
])
def test_database_prevents_phone_challenge_email_mixup_or_accidental_mail_delivery(overrides):
    fields = {"channel": "PHONE_DEMO", "phone": "+989123456789", "email": None,
        "purpose": "REGISTRATION", "selected_category": "ATHLETE", "eligible": True,
        "code_digest": "0" * 64, "expires_at": timezone.now() + timedelta(minutes=5),
        "delivery_status": "SUPPRESSED"}
    fields.update(overrides)
    with pytest.raises(IntegrityError), transaction.atomic():
        OTPChallenge.objects.bulk_create([OTPChallenge(**fields)])

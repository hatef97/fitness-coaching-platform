"""Historical EMAIL outbox fixtures in the disposable test database only.

No public email endpoint is exercised or restored by these compatibility tests.
"""
from datetime import timedelta
import json
import secrets
import uuid

from django.utils import timezone
from apps.public_auth.models import OTPChallenge
from apps.public_auth.otp import challenge_digest, mail_cipher


def legacy_mail_challenge(role="ATHLETE"):
    now = timezone.now()
    code = f"{secrets.randbelow(100_000_000):08d}"
    challenge = OTPChallenge(email=f"legacy-outbox-{uuid.uuid4().hex}@example.test",
        purpose="REGISTRATION", selected_category=role, eligible=True,
        created_at=now, expires_at=now + timedelta(minutes=5), next_attempt_at=now)
    challenge.code_digest = challenge_digest(challenge, code)
    challenge.mail_payload_ciphertext = mail_cipher().encrypt(json.dumps({"code": code}).encode()).decode("ascii")
    challenge.save()
    return challenge

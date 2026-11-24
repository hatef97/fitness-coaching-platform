"""One bounded outbox lease at a time; SMTP never holds a database lock."""
from dataclasses import dataclass, field
from datetime import timedelta
import json
import smtplib

from cryptography.fernet import InvalidToken
from django.core.mail import EmailMessage
from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from shared.secrets import SecretUnavailable
from .models import OTPChallenge
from .otp import mail_cipher


@dataclass(repr=False)
class MailLease:
    challenge_id: object
    purpose: str
    email: str = field(repr=False)
    ciphertext: str = field(repr=False)
    lease_until: object
    attempt: int


def expire_challenges():
    now = timezone.now()
    OTPChallenge.objects.filter(expires_at__lte=now, mail_payload_ciphertext__isnull=False).update(
        mail_payload_ciphertext=None, delivery_status=OTPChallenge.Delivery.EXPIRED, lease_until=None)
    # Only temporary authentication state governed by the approved 24h policy.
    stale = list(OTPChallenge.objects.filter(
        expires_at__lte=now,
        created_at__lt=now - timedelta(seconds=settings.OTP_CHALLENGE_RETENTION_SECONDS),
    ).values_list("pk", flat=True)[:100])
    OTPChallenge.objects.filter(pk__in=stale).delete()


@sensitive_variables()
def claim_mail():
    now = timezone.now()
    with transaction.atomic():
        challenge = (OTPChallenge.objects.select_for_update(skip_locked=True)
                     .filter(expires_at__gt=now, invalidated_at__isnull=True, consumed_at__isnull=True,
                             mail_payload_ciphertext__isnull=False, next_attempt_at__lte=now)
                     .filter(Q(delivery_status="PENDING") | Q(delivery_status="LEASED", lease_until__lte=now))
                     .order_by("next_attempt_at", "id").first())
        if challenge is None:
            return None
        if not challenge.eligible or challenge.delivery_attempts >= 3:
            challenge.delivery_status = "SUPPRESSED" if not challenge.eligible else "FAILED"
            challenge.mail_payload_ciphertext = None
            challenge.lease_until = None
            challenge.save(update_fields=["delivery_status", "mail_payload_ciphertext", "lease_until"])
            return False
        challenge.delivery_attempts += 1
        challenge.delivery_status = "LEASED"
        challenge.lease_until = now + timedelta(seconds=30)
        challenge.save(update_fields=["delivery_attempts", "delivery_status", "lease_until"])
        return MailLease(challenge.id, challenge.purpose, challenge.email, challenge.mail_payload_ciphertext,
                         challenge.lease_until, challenge.delivery_attempts)


@sensitive_variables()
def deliver_one():
    expire_challenges()
    lease = claim_mail()
    if lease is None:
        return "idle"
    if lease is False:
        return "suppressed"
    try:
        payload = json.loads(mail_cipher().decrypt(lease.ciphertext.encode("ascii")))
        code = payload["code"]
        if not isinstance(code, str) or len(code) != 8 or not code.isascii() or not code.isdigit():
            raise ValueError
        # This call runs after the leasing transaction has committed.
        delivered = EmailMessage(
            "کد تأیید ورود سکوی مربیگری" if lease.purpose == "LOGIN" else "کد تأیید ثبت‌نام سکوی مربیگری",
            f"کد تأیید شما: {code}\nاعتبار این کد پنج دقیقه از زمان درخواست است.\nاگر شما درخواست نداده‌اید، این ایمیل را نادیده بگیرید.",
            to=[lease.email],
        ).send(fail_silently=False)
        success = delivered == 1
    except (SecretUnavailable, InvalidToken, ValueError, KeyError, UnicodeError, OSError, smtplib.SMTPException):
        success = False
    now = timezone.now()
    changes = {"lease_until": None}
    if success:
        changes.update(delivery_status="SENT", mail_payload_ciphertext=None)
    elif lease.attempt >= 3:
        changes.update(delivery_status="FAILED", mail_payload_ciphertext=None)
    else:
        changes.update(delivery_status="PENDING", next_attempt_at=now + timedelta(seconds=15 if lease.attempt == 1 else 60))
    # A replaced, expired or re-leased row must not be revived by a late worker.
    OTPChallenge.objects.filter(pk=lease.challenge_id, delivery_status="LEASED", lease_until=lease.lease_until,
                                invalidated_at__isnull=True, consumed_at__isnull=True).update(**changes)
    return "sent" if success else "retry_or_failed"

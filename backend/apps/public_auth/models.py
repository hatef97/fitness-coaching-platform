import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class OTPChallenge(models.Model):
    class Channel(models.TextChoices):
        EMAIL = "EMAIL", "Legacy email"
        PHONE_DEMO = "PHONE_DEMO", "Local demo; not phone ownership"

    class Purpose(models.TextChoices):
        REGISTRATION = "REGISTRATION"
        LOGIN = "LOGIN"

    class Delivery(models.TextChoices):
        PENDING = "PENDING"
        LEASED = "LEASED"
        SENT = "SENT"
        SUPPRESSED = "SUPPRESSED"
        FAILED = "FAILED"
        EXPIRED = "EXPIRED"
        INVALIDATED = "INVALIDATED"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    purpose = models.CharField(max_length=16, choices=Purpose.choices)
    email = models.EmailField(max_length=254, null=True)
    channel = models.CharField(max_length=16, choices=Channel.choices,
                               default=Channel.EMAIL, db_default=Channel.EMAIL)
    phone = models.CharField(max_length=13, null=True)
    selected_category = models.CharField(max_length=16, null=True)
    subject_user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.CASCADE)
    eligible = models.BooleanField()
    code_digest = models.CharField(max_length=64, editable=False)
    mail_payload_ciphertext = models.TextField(null=True, editable=False)
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    consumed_at = models.DateTimeField(null=True)
    invalidated_at = models.DateTimeField(null=True)
    failed_attempts = models.PositiveSmallIntegerField(default=0)
    delivery_status = models.CharField(max_length=16, choices=Delivery.choices, default=Delivery.PENDING)
    delivery_attempts = models.PositiveSmallIntegerField(default=0)
    next_attempt_at = models.DateTimeField(default=timezone.now)
    lease_until = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=(
                models.Q(channel="EMAIL", email__isnull=False, phone__isnull=True)
                | (models.Q(channel="PHONE_DEMO", email__isnull=True, phone__isnull=False,
                            phone__regex=r"^\+989[0-9]{9}$", mail_payload_ciphertext__isnull=True,
                            lease_until__isnull=True, delivery_attempts=0,
                            delivery_status__in=["SUPPRESSED", "INVALIDATED", "EXPIRED"])
                   & ~models.Q(phone__regex=r"[^+0-9]"))
            ), name="otp_channel_contact_delivery"),
            models.CheckConstraint(condition=(
                models.Q(purpose="REGISTRATION", selected_category__isnull=False, selected_category__in=["ATHLETE", "COACH"], subject_user__isnull=True)
                | models.Q(purpose="LOGIN", selected_category__isnull=True)
            ), name="otp_purpose_context"),
            models.CheckConstraint(condition=models.Q(expires_at__gt=models.F("created_at")), name="otp_expiry_after_creation"),
            models.CheckConstraint(condition=models.Q(failed_attempts__lte=5), name="otp_max_failures"),
            models.CheckConstraint(condition=models.Q(delivery_attempts__lte=3), name="otp_max_delivery_attempts"),
            models.CheckConstraint(condition=models.Q(delivery_status__in=["PENDING", "LEASED", "SENT", "SUPPRESSED", "FAILED", "EXPIRED", "INVALIDATED"]), name="otp_delivery_state"),
        ]
        indexes = [
            models.Index(fields=["phone", "purpose", "created_at"], name="otp_phone_purpose_created"),
            models.Index(fields=["email", "purpose", "created_at"], name="otp_email_purpose_created"),
            models.Index(fields=["next_attempt_at"], condition=models.Q(delivery_status__in=["PENDING", "LEASED"]), name="otp_due_delivery"),
        ]


class PublicSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    refresh_digest = models.CharField(max_length=64, unique=True, editable=False)
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [models.CheckConstraint(
            condition=models.Q(expires_at__gt=models.F("created_at")), name="public_session_expiry_after_creation")]
        indexes = [models.Index(fields=["user", "expires_at"], name="public_session_user_expiry"),
                   models.Index(fields=["expires_at"], condition=models.Q(revoked_at__isnull=True), name="public_session_active_expiry")]

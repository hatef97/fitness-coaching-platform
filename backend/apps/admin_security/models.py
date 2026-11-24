import re
import secrets
import time
import uuid

from django.db import models, transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables
from django_otp.models import Device, ThrottlingMixin, TimestampMixin
from django_otp.oath import TOTP

from apps.accounts.models import User
from shared.secrets import admin_cipher, decrypt_admin_secret
from .backends import administrator_eligible


class AdminTOTPDevice(TimestampMixin, ThrottlingMixin, Device):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    confirmed = models.BooleanField(default=False)
    issued_mfa_version = models.PositiveBigIntegerField()
    secret_ciphertext = models.TextField(editable=False)
    key_id = models.CharField(max_length=32, default="admin-mfa-v1", editable=False)
    last_accepted_step = models.BigIntegerField(default=-1)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user"], name="admin_one_totp_device")]

    @classmethod
    def generate(cls, user):
        if not administrator_eligible(user):
            raise ValueError("A dedicated Administrator is required.")
        return cls.objects.create(user=user, name="Authenticator",
                                  issued_mfa_version=user.mfa_version,
                                  secret_ciphertext=admin_cipher().encrypt(secrets.token_bytes(20)).decode("ascii"))

    def get_throttle_factor(self):
        return 1

    @sensitive_variables()
    def verify_token(self, token):
        return self._verify_token(token, enrolling=False)

    @sensitive_variables()
    def confirm_enrollment_token(self, token):
        return self._verify_token(token, enrolling=True)

    @sensitive_variables()
    def _verify_token(self, token, *, enrolling):
        # Always serialize User -> Device, including direct library-style calls.
        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=self.user_id)
            current = type(self).objects.select_for_update().get(pk=self.pk)
            if (not administrator_eligible(user) or current.confirmed == enrolling
                    or current.issued_mfa_version != user.mfa_version
                    or not current.verify_is_allowed()[0]):
                return False
            secret = decrypt_admin_secret(current.secret_ciphertext)
            totp = TOTP(secret, step=30, digits=6, drift=0)
            totp.time = time.time()
            valid = (isinstance(token, str) and re.fullmatch(r"[0-9]{6}", token) is not None
                     and totp.verify(int(token), tolerance=1, min_t=current.last_accepted_step + 1))
            if valid:
                if enrolling:
                    current.confirmed = True
                current.last_accepted_step = totp.t()
                current.throttle_reset(commit=False)
                current.last_used_at = timezone.now()
            else:
                current.throttle_increment(commit=False)
            current.save()
            self.refresh_from_db()
            return valid


class EnrollmentGrant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollment_grants")
    token_digest = models.CharField(max_length=64, unique=True, editable=False)
    issued_mfa_version = models.PositiveBigIntegerField()
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True)
    revoked_at = models.DateTimeField(null=True)
    operator_id = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user"],
            condition=models.Q(used_at__isnull=True, revoked_at__isnull=True), name="admin_one_pending_grant")]


class RecoveryCode(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="recovery_codes")
    issued_mfa_version = models.PositiveBigIntegerField()
    code_digest = models.CharField(max_length=64, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    consumed_at = models.DateTimeField(null=True)
    revoked_at = models.DateTimeField(null=True)

import uuid

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.hashers import identify_hasher, make_password
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.functions import Length, Lower
from django.db.models.lookups import Exact, GreaterThanOrEqual, LessThanOrEqual

from .validation import canonical_email, canonical_phone


def unusable_password():
    return make_password(None)


class UserManager(BaseUserManager):
    use_in_migrations = True

    @classmethod
    def normalize_email(cls, email):
        return canonical_email(email)

    def get_by_natural_key(self, email):
        return self.get(email=canonical_email(email))

    async def aget_by_natural_key(self, email):
        return await self.aget(email=canonical_email(email))

    def create_user(self, email=None, password=None, **fields):
        # Trusted persistence primitive, not registration/provisioning authorization.
        user = self.model(email=canonical_email(email) if email is not None else None, **fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, *args, **kwargs):
        raise ValueError("Administrator provisioning requires the controlled provision_admin operator workflow.")


class User(AbstractBaseUser, PermissionsMixin):
    class IdentityKind(models.TextChoices):
        EMAIL = "EMAIL", "ایمیل پیشین یا مدیریت"
        PHONE_DEMO = "PHONE_DEMO", "شمارهٔ نمایشی؛ بدون اثبات مالکیت"

    class Category(models.TextChoices):
        ATHLETE = "ATHLETE", "ورزشکار"
        COACH = "COACH", "مربی"
        ADMINISTRATOR = "ADMINISTRATOR", "مدیر"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(max_length=254, unique=True, null=True, blank=True)
    phone = models.CharField(max_length=13, unique=True, null=True, blank=True)
    identity_kind = models.CharField(max_length=16, choices=IdentityKind.choices,
                                    default=IdentityKind.EMAIL, db_default=IdentityKind.EMAIL)
    phone_verified_at = models.DateTimeField(null=True, blank=True)
    demo_otp_confirmed_at = models.DateTimeField(null=True, blank=True)
    account_category = models.CharField(max_length=16, choices=Category.choices)
    display_name = models.CharField(max_length=80, blank=True, default="")
    password = models.CharField(max_length=128, default=unusable_password)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    admin_security_version = models.PositiveBigIntegerField(default=0)
    mfa_version = models.PositiveBigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["account_category"]

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Exact(models.F("email"), Lower("email")), name="user_email_lowercase"),
            models.CheckConstraint(condition=models.Q(email__regex=r"^[!-~]+$") & ~models.Q(email__regex=r"[^!-~]"), name="user_email_ascii_visible"),
            models.CheckConstraint(condition=models.Q(account_category__in=["ATHLETE", "COACH", "ADMINISTRATOR"]), name="user_category_valid"),
            models.CheckConstraint(condition=(models.Q(account_category__in=["ATHLETE", "COACH"], is_staff=False, is_superuser=False) | models.Q(account_category="ADMINISTRATOR", is_staff=True)), name="user_category_flags"),
            models.CheckConstraint(condition=models.Q(phone__isnull=True) | (models.Q(phone__regex=r"^\+989[0-9]{9}$") & ~models.Q(phone__regex=r"[^+0-9]")), name="user_phone_canonical"),
            models.CheckConstraint(condition=(
                models.Q(identity_kind="EMAIL", email__isnull=False, phone__isnull=True,
                         phone_verified_at__isnull=True, demo_otp_confirmed_at__isnull=True)
                & (models.Q(account_category="ADMINISTRATOR") | models.Q(email_verified_at__isnull=False))
            ) | models.Q(identity_kind="PHONE_DEMO", account_category__in=["ATHLETE", "COACH"],
                         email__isnull=True, email_verified_at__isnull=True, phone__isnull=False,
                         phone_verified_at__isnull=True, demo_otp_confirmed_at__isnull=False),
                name="user_identity_proof_context"),
            models.CheckConstraint(condition=(models.Q(account_category__in=["ATHLETE", "COACH"], password__startswith="!") | models.Q(account_category="ADMINISTRATOR", password__startswith="argon2$")), name="user_category_password"),
            models.CheckConstraint(condition=(models.Q(display_name="") | (GreaterThanOrEqual(Length("display_name"), 2) & LessThanOrEqual(Length("display_name"), 80))), name="user_display_name_length"),
        ]

    def clean(self):
        # Avoid AbstractBaseUser's NFKC identity transform; use the approved policy.
        if self.email is not None:
            self.email = canonical_email(self.email)
        if self.phone is not None:
            self.phone = canonical_phone(self.phone)
        if self.account_category in {self.Category.ATHLETE, self.Category.COACH}:
            if self.has_usable_password():
                raise ValidationError({"password": "حساب عمومی فقط با رمز یک‌بارمصرف وارد می‌شود."})
        elif self.account_category == self.Category.ADMINISTRATOR:
            try:
                if identify_hasher(self.password).algorithm != "argon2":
                    raise ValueError("Unsupported administrator hash")
            except ValueError as error:
                raise ValidationError({"password": "گذرواژهٔ مدیر باید با روش امن تأییدشده ذخیره شود."}) from error

    def save(self, *args, **kwargs):
        self.clean()
        return super().save(*args, **kwargs)

    def set_password(self, raw_password):
        if self.account_category != self.Category.ADMINISTRATOR and raw_password is not None:
            raise ValidationError("حساب ورزشکار و مربی گذرواژه ندارد.")
        super().set_password(raw_password)

    def __str__(self):
        return self.email or self.phone or str(self.pk)

    def check_password(self, raw_password):
        if self.account_category != self.Category.ADMINISTRATOR:
            return False
        return super().check_password(raw_password)

    async def acheck_password(self, raw_password):
        if self.account_category != self.Category.ADMINISTRATOR:
            return False
        return await super().acheck_password(raw_password)


class AthleteProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="athlete_profile")
    participation_status = models.CharField(max_length=20, choices=[('UNKNOWN', 'UNKNOWN'),
        ('ADULT_DECLARED', 'ADULT_DECLARED'), ('UNDERAGE_DECLARED', 'UNDERAGE_DECLARED')], default='UNKNOWN', db_default='UNKNOWN')
    participation_epoch = models.PositiveBigIntegerField(default=0, db_default=0)
    participation_updated_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(participation_status__in=['UNKNOWN', 'ADULT_DECLARED', 'UNDERAGE_DECLARED']), name='athlete_participation_valid')]


class CoachProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="coach_profile")
    credential_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

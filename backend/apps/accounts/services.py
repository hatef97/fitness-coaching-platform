"""Public account invariants, shared by creation and authorization."""
from django.utils import timezone
from django.conf import settings
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import Permission
from django.views.decorators.debug import sensitive_variables

from .models import AthleteProfile, CoachProfile, User
from .validation import canonical_display_name
from .validation import canonical_email, canonical_phone


def create_public_account(email, category):
    """Caller owns the transaction containing User, profile and session creation."""
    if category not in {User.Category.ATHLETE, User.Category.COACH}:
        raise ValueError("A public category is required.")
    user = User.objects.create_user(email=email, account_category=category,
                                    email_verified_at=timezone.now())
    profile = AthleteProfile if category == User.Category.ATHLETE else CoachProfile
    profile.objects.create(user=user)
    return user


def create_phone_demo_account(phone, category):
    """Approved local challenge caller owns User/profile/session transaction."""
    phone = canonical_phone(phone)
    if (category not in {User.Category.ATHLETE, User.Category.COACH} or
            not settings.PHONE_DEMO.enabled or phone not in settings.PHONE_DEMO.numbers):
        raise ValueError("An eligible local synthetic public identity is required.")
    user = User.objects.create_user(phone=phone, account_category=category,
        identity_kind=User.IdentityKind.PHONE_DEMO, demo_otp_confirmed_at=timezone.now())
    profile = AthleteProfile if category == User.Category.ATHLETE else CoachProfile
    profile.objects.create(user=user)
    return user


def provision_administrator(user_id, email, password):
    """Controlled caller owns authorization and the enclosing transaction."""
    user = User(id=user_id, email=canonical_email(email), account_category=User.Category.ADMINISTRATOR,
                is_active=True, is_staff=True, is_superuser=False)
    validate_password(password, user=user)
    user.set_password(password)
    user.save(force_insert=True)
    user.user_permissions.add(Permission.objects.get(content_type__app_label="accounts", codename="view_user"))
    return user


def lock_administrator(user_id):
    """Authentication transaction owns this lock before MFA state locks."""
    return User.objects.select_for_update().filter(pk=user_id,
        account_category=User.Category.ADMINISTRATOR, is_staff=True).first()


@sensitive_variables()
def replace_administrator_password(user, password):
    """Authorized recovery caller owns the User lock and surrounding audit transaction."""
    if user.account_category != User.Category.ADMINISTRATOR or not user.is_staff:
        raise ValueError("A dedicated Administrator is required.")
    validate_password(password, user=user)
    user.set_password(password)
    user.admin_security_version += 1
    user.save(update_fields=["password", "admin_security_version"])


def invalidate_administrator_mfa(user):
    """Authorized recovery caller holds User while invalidating associated factors."""
    if user.account_category != User.Category.ADMINISTRATOR or not user.is_staff:
        raise ValueError("A dedicated Administrator is required.")
    user.admin_security_version += 1
    user.mfa_version += 1
    user.save(update_fields=["admin_security_version", "mfa_version"])


def public_account_eligible(user):
    if (not user.is_active or user.is_staff or user.is_superuser or
            user.has_usable_password()):
        return False
    legacy = user.identity_kind == User.IdentityKind.EMAIL and user.email is not None and user.email_verified_at is not None
    demo = (user.identity_kind == User.IdentityKind.PHONE_DEMO and settings.PHONE_DEMO.enabled
        and user.phone in settings.PHONE_DEMO.numbers and user.demo_otp_confirmed_at is not None
        and user.phone_verified_at is None)
    if not (legacy or demo):
        return False
    athlete = AthleteProfile.objects.filter(user_id=user.pk).exists()
    coach = CoachProfile.objects.filter(user_id=user.pk).exists()
    return ((user.account_category == User.Category.ATHLETE and athlete and not coach) or
            (user.account_category == User.Category.COACH and coach and not athlete))


def lock_public_login_account(user_id, phone):
    """Caller owns session -> challenge -> account transaction ordering."""
    user = User.objects.select_for_update().filter(pk=user_id, phone=phone,
        identity_kind=User.IdentityKind.PHONE_DEMO).first()
    return user if user is not None and public_account_eligible(user) else None


def profile_complete(user):
    try:
        return canonical_display_name(user.display_name) == user.display_name
    except ValidationError:
        return False


def update_public_display_name(user_id, display_name):
    """Caller owns the transaction and has locked its authoritative session."""
    user = User.objects.select_for_update().get(pk=user_id)
    if not public_account_eligible(user):
        return None
    user.display_name = canonical_display_name(display_name)
    user.save(update_fields=["display_name"])
    return own_account(user)


def own_account(user):
    result = {"id": str(user.pk), "email": user.email,
              "phone": user.phone, "identity_kind": user.identity_kind,
              "phone_verified": user.phone_verified_at is not None,
              "verification_method": "DEMO_OTP" if user.identity_kind == User.IdentityKind.PHONE_DEMO else "LEGACY_EMAIL",
              "role": user.account_category, "profile": {"display_name": user.display_name},
              "email_verified": user.email_verified_at is not None,
              "profile_complete": profile_complete(user)}
    if user.account_category == User.Category.COACH:
        result["coach_verification_status"] = "VERIFIED" if user.coach_profile.credential_verified else "UNVERIFIED"
    return result

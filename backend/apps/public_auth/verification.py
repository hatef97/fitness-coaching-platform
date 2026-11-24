"""Purpose-bound OTP consumption and atomic public session establishment."""
import hmac
from django.conf import settings

from django.db import IntegrityError, transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import User
from apps.accounts.services import create_phone_demo_account, lock_public_login_account
from .models import OTPChallenge
from .otp import challenge_digest
from .sessions import create_session, lock_refresh_session


def _record_failed_attempt(challenge, now):
    challenge.failed_attempts += 1
    if challenge.failed_attempts == 5:
        challenge.invalidated_at = now
        challenge.mail_payload_ciphertext = None
        challenge.lease_until = None
        challenge.delivery_status = OTPChallenge.Delivery.INVALIDATED
    challenge.save()


@sensitive_variables()
def verify_registration(challenge_id, code, previous_refresh=None):
    with transaction.atomic():
        # Common session -> challenge -> account lock order. A waiter observes
        # revocation committed by verification/refresh/logout before proceeding.
        previous = lock_refresh_session(previous_refresh)
        challenge = OTPChallenge.objects.select_for_update().filter(pk=challenge_id).first()
        now = timezone.now()
        if (challenge is None or challenge.purpose != OTPChallenge.Purpose.REGISTRATION or
                challenge.channel != OTPChallenge.Channel.PHONE_DEMO or not settings.PHONE_DEMO.enabled or
                challenge.phone not in settings.PHONE_DEMO.numbers or
                challenge.consumed_at or challenge.invalidated_at or challenge.expires_at <= now or
                challenge.failed_attempts >= 5):
            return None
        valid = (challenge.eligible and
                 challenge.selected_category in {User.Category.ATHLETE, User.Category.COACH} and
                 hmac.compare_digest(challenge.code_digest, challenge_digest(challenge, code)))
        if not valid:
            _record_failed_attempt(challenge, now)
            return None  # Commit the security counter before presenting failure.
        if User.objects.filter(phone=challenge.phone).exists():
            return None
        if previous is not None and previous.revoked_at is not None:
            # A concurrent replacement/logout won. Do not consume the OTP or
            # create a competing session from this stale browser context.
            return None
        try:
            with transaction.atomic():  # Unique-email race fails inside a savepoint.
                user = create_phone_demo_account(challenge.phone, challenge.selected_category)
                issued = create_session(user)
                if previous is not None and previous.expires_at > now:
                    previous.revoked_at = now
                    previous.save(update_fields=["revoked_at"])
        except IntegrityError as error:
            cause = error.__cause__
            # Only the identity race is generic. Other constraint failures remain
            # service failures and roll back the entire account/challenge unit.
            if getattr(cause, "sqlstate", None) == "23505" and User.objects.filter(phone=challenge.phone).exists():
                return None
            raise
        challenge.consumed_at = now
        challenge.mail_payload_ciphertext = None
        challenge.lease_until = None
        challenge.save()
        return issued


@sensitive_variables()
def verify_login(challenge_id, code, previous_refresh=None):
    with transaction.atomic():
        previous = lock_refresh_session(previous_refresh)
        challenge = OTPChallenge.objects.select_for_update().filter(pk=challenge_id).first()
        now = timezone.now()
        if (challenge is None or challenge.purpose != OTPChallenge.Purpose.LOGIN or
                challenge.channel != OTPChallenge.Channel.PHONE_DEMO or not settings.PHONE_DEMO.enabled or
                challenge.phone not in settings.PHONE_DEMO.numbers or
                challenge.consumed_at or challenge.invalidated_at or challenge.expires_at <= now or
                challenge.failed_attempts >= 5):
            return None
        valid = (challenge.eligible and
                 hmac.compare_digest(challenge.code_digest, challenge_digest(challenge, code)))
        user = lock_public_login_account(challenge.subject_user_id, challenge.phone) if valid else None
        if user is None:
            _record_failed_attempt(challenge, now)
            return None
        if previous is not None and previous.revoked_at is not None:
            return None
        issued = create_session(user)
        if previous is not None and previous.expires_at > now:
            previous.revoked_at = now
            previous.save(update_fields=["revoked_at"])
        challenge.consumed_at = now
        challenge.mail_payload_ciphertext = None
        challenge.lease_until = None
        challenge.save()
        return issued

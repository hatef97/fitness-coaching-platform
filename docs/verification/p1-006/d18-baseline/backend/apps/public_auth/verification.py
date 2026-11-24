"""Registration OTP consumption and caller-owned atomic account/session creation."""
import hmac

from django.db import IntegrityError, transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import User
from apps.accounts.services import create_public_account
from .models import OTPChallenge
from .otp import challenge_digest
from .sessions import create_session


@sensitive_variables()
def verify_registration(challenge_id, code):
    with transaction.atomic():
        challenge = OTPChallenge.objects.select_for_update().filter(pk=challenge_id).first()
        now = timezone.now()
        if (challenge is None or challenge.purpose != OTPChallenge.Purpose.REGISTRATION or
                challenge.consumed_at or challenge.invalidated_at or challenge.expires_at <= now or
                challenge.failed_attempts >= 5):
            return None
        valid = (challenge.eligible and
                 challenge.selected_category in {User.Category.ATHLETE, User.Category.COACH} and
                 hmac.compare_digest(challenge.code_digest, challenge_digest(challenge, code)))
        if not valid:
            challenge.failed_attempts += 1
            if challenge.failed_attempts == 5:
                challenge.invalidated_at = now
                challenge.mail_payload_ciphertext = None
                challenge.lease_until = None
                challenge.delivery_status = OTPChallenge.Delivery.INVALIDATED
            challenge.save()
            return None  # Commit the security counter before presenting failure.
        if User.objects.filter(email=challenge.email).exists():
            return None
        try:
            with transaction.atomic():  # Unique-email race fails inside a savepoint.
                user = create_public_account(challenge.email, challenge.selected_category)
                issued = create_session(user)
        except IntegrityError as error:
            cause = error.__cause__
            # Only the identity race is generic. Other constraint failures remain
            # service failures and roll back the entire account/challenge unit.
            if getattr(cause, "sqlstate", None) == "23505" and User.objects.filter(email=challenge.email).exists():
                return None
            raise
        challenge.consumed_at = now
        challenge.mail_payload_ciphertext = None
        challenge.lease_until = None
        challenge.save()
        return issued

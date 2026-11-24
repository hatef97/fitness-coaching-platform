"""Purpose-bound phone demo challenges; legacy encrypted outbox remains readable."""
from dataclasses import dataclass, field
from datetime import timedelta
import hashlib
import hmac
import json
import secrets
import uuid

from cryptography.fernet import Fernet
from django.conf import settings
from django.db import connection, transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import User
from apps.accounts.validation import canonical_phone
from apps.accounts.services import public_account_eligible
from shared.rate_limits import enforce_limits
from shared.secrets import mounted_secret, SecretUnavailable
from .models import OTPChallenge


GENERIC_REQUEST_MESSAGE = "اگر درخواست واجد شرایط باشد، می‌توانید مرحلهٔ تأیید را ادامه دهید."


class PhoneAuthenticationUnavailable(Exception):
    pass


@sensitive_variables()
def mail_cipher():
    try:
        return Fernet(mounted_secret("OTP_MAIL_KEY_FILE"))
    except (ValueError, TypeError):
        raise SecretUnavailable("Required security material is unavailable.") from None


@sensitive_variables()
def challenge_digest(challenge, code):
    context = [str(challenge.id), challenge.purpose, challenge.email,
               challenge.selected_category, str(challenge.subject_user_id or ""), code]
    if challenge.channel == OTPChallenge.Channel.PHONE_DEMO:
        context = ["PHONE_DEMO", "phone-demo", str(challenge.id), challenge.purpose,
                   challenge.phone, challenge.selected_category, str(challenge.subject_user_id or ""), code]
    return hmac.new(mounted_secret("OTP_PEPPER_FILE"),
                    json.dumps(context, separators=(",", ":")).encode(), hashlib.sha256).hexdigest()


@dataclass(frozen=True)
class RequestAccepted:
    challenge_id: uuid.UUID
    expires_in: int = 300
    message: str = GENERIC_REQUEST_MESSAGE
    demo_otp: str | None = field(default=None, repr=False)
    demo_mode: bool = True
    resend_after: int = 60


@sensitive_variables()
def request_registration(phone, role, client_ip):
    if role not in {User.Category.ATHLETE, User.Category.COACH}:
        raise ValueError("A public category is required.")
    return request_challenge(phone, OTPChallenge.Purpose.REGISTRATION, role, client_ip)


def request_login(phone, client_ip):
    return request_challenge(phone, OTPChallenge.Purpose.LOGIN, None, client_ip)


@sensitive_variables()
def request_challenge(phone, purpose, role, client_ip):
    phone = canonical_phone(phone)
    demo = settings.PHONE_DEMO
    if not demo.enabled or not demo.accepts_client(client_ip):
        raise PhoneAuthenticationUnavailable()
    phone_scope = f"otp-{purpose.lower()}-phone"
    limits = demo.request_limits
    enforce_limits([
        (f"{phone_scope}-cooldown", phone, limits.cooldown, 1),
        (phone_scope, phone, 900, limits.phone_15m),
        (phone_scope, phone, 86400, limits.phone_day),
        ("otp-request-ip", client_ip, 900, limits.ip_15m),
        ("otp-request-ip", client_ip, 86400, limits.ip_day),
    ])
    now = timezone.now()
    code = f"{secrets.randbelow(100_000_000):08d}"
    challenge = OTPChallenge(purpose=purpose, email=None, phone=phone,
                             channel=OTPChallenge.Channel.PHONE_DEMO,
                             delivery_status=OTPChallenge.Delivery.SUPPRESSED,
                             selected_category=role, created_at=now,
                             expires_at=now + timedelta(minutes=5), next_attempt_at=now)
    # Bind LOGIN to the current eligible public identity before protection. No
    # User is created; verification must recheck its current eligibility later.
    if purpose == OTPChallenge.Purpose.LOGIN:
        subject = User.objects.filter(phone=phone, identity_kind=User.IdentityKind.PHONE_DEMO).first()
        challenge.subject_user_id = subject.pk if subject is not None and public_account_eligible(subject) else None
    challenge.code_digest = challenge_digest(challenge, code)
    with transaction.atomic():
        # Serialize replacement across app workers without creating a User.
        lock = int.from_bytes(hashlib.sha256(f"PHONE_DEMO\0{purpose}\0{phone}".encode()).digest()[:8], signed=True)
        with connection.cursor() as cursor:
            cursor.execute("SET LOCAL lock_timeout = '2s'")
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [lock])
        challenge.eligible = phone in demo.numbers and (not User.objects.filter(phone=phone).exists()
                              if purpose == OTPChallenge.Purpose.REGISTRATION
                              else challenge.subject_user_id is not None)
        OTPChallenge.objects.filter(phone=phone, channel=OTPChallenge.Channel.PHONE_DEMO, purpose=challenge.purpose,
                                    consumed_at__isnull=True, invalidated_at__isnull=True).update(
            invalidated_at=now, mail_payload_ciphertext=None,
            delivery_status=OTPChallenge.Delivery.INVALIDATED, lease_until=None)
        challenge.save(force_insert=True)
    return RequestAccepted(challenge.id, demo_otp=code if phone in demo.numbers else None,
                           resend_after=limits.cooldown)

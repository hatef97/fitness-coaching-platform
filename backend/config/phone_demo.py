"""Fail-closed authority for the isolated university demo; never SMS ownership."""
from dataclasses import dataclass
import ipaddress
import json
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured, ValidationError

from apps.accounts.validation import canonical_phone
from shared.network import canonical_ip


@dataclass(frozen=True)
class RequestLimits:
    cooldown: int = 60
    phone_15m: int = 5
    phone_day: int = 20
    ip_15m: int = 20
    ip_day: int = 100


DEMO_REQUEST_LIMITS = RequestLimits(30, 10, 100, 120, 1000)
REQUEST_OVERRIDES = {
    "COOLDOWN_SECONDS": ("cooldown", 10, 120),
    "PHONE_15M": ("phone_15m", 1, 30),
    "PHONE_DAY": ("phone_day", 1, 300),
    "IP_15M": ("ip_15m", 1, 300),
    "IP_DAY": ("ip_day", 1, 3000),
}
OVERRIDE_PREFIX = "FCP_PHONE_DEMO_OTP_"


def request_limits(environment):
    values = {}
    if any(name.removeprefix(OVERRIDE_PREFIX) not in REQUEST_OVERRIDES
           for name in environment if name.startswith(OVERRIDE_PREFIX)):
        raise ImproperlyConfigured("Unknown local phone-demo OTP limit override.")
    for suffix, (field, minimum, maximum) in REQUEST_OVERRIDES.items():
        raw = environment.get(OVERRIDE_PREFIX + suffix, str(getattr(DEMO_REQUEST_LIMITS, field)))
        if (not isinstance(raw, str) or not 1 <= len(raw) <= 5 or not raw.isascii()
                or not raw.isdecimal() or not minimum <= int(raw) <= maximum):
            raise ImproperlyConfigured("Local phone-demo OTP limits must be bounded positive integers.")
        values[field] = int(raw)
    if values["phone_15m"] > values["phone_day"] or values["ip_15m"] > values["ip_day"]:
        raise ImproperlyConfigured("Local phone-demo short-window limits must not exceed daily limits.")
    return RequestLimits(**values)


@dataclass(frozen=True)
class PhoneDemo:
    enabled: bool = False
    numbers: frozenset[str] = frozenset()
    request_limits: RequestLimits = DEMO_REQUEST_LIMITS

    def accepts_client(self, value):
        if not self.enabled:
            return False
        try:
            address = canonical_ip(value)
            return ipaddress.ip_address(address).is_loopback or address == "172.29.195.1"
        except ValueError:
            return False


def configure_phone_demo(environment):
    flag = environment.get("FCP_PHONE_DEMO_ENABLED", "0")
    if flag == "0":
        if any(name.startswith(OVERRIDE_PREFIX) for name in environment):
            raise ImproperlyConfigured("Local phone-demo OTP overrides require the guarded enabled demo.")
        return PhoneDemo(request_limits=RequestLimits())
    required = {"FCP_PHONE_DEMO_ENABLED": "1", "FCP_ENVIRONMENT": "demo",
        "FCP_LOCAL_PROFILE": "phone-demo", "DATABASE_NAME": "fcp_phone_demo",
        "FCP_TRUSTED_PROXY_IPS": "172.29.194.2"}
    if any(environment.get(name) != value for name, value in required.items()):
        raise ImproperlyConfigured("Phone OTP disclosure requires the exact isolated local synthetic demo profile.")
    if set(environment.get("DJANGO_ALLOWED_HOSTS", "").split(",")) != {"localhost", "127.0.0.1"}:
        raise ImproperlyConfigured("Phone demo requires loopback-only allowed hosts and its trusted gateway.")
    try:
        location = Path(environment["FCP_PHONE_DEMO_NUMBERS_FILE"])
        if not location.is_file() or location.stat().st_size > 65536:
            raise ValueError()
        manifest = json.loads(location.read_text(encoding="utf-8"))
        numbers = manifest["synthetic_numbers"]
        if (manifest.get("purpose") != "local-university-demo-synthetic-only" or
                not isinstance(numbers, list) or not 1 <= len(numbers) <= 512 or
                not all(isinstance(number, str) and canonical_phone(number) == number for number in numbers) or
                len(set(numbers)) != len(numbers)):
            raise ValueError()
    except (OSError, KeyError, TypeError, ValueError, ValidationError):
        raise ImproperlyConfigured("Phone demo requires a valid private canonical synthetic allowlist.") from None
    return PhoneDemo(True, frozenset(numbers), request_limits(environment))

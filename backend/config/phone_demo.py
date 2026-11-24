"""Fail-closed authority for the isolated university demo; never SMS ownership."""
from dataclasses import dataclass
import ipaddress
import json
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured, ValidationError

from apps.accounts.validation import canonical_phone
from shared.network import canonical_ip


@dataclass(frozen=True)
class PhoneDemo:
    enabled: bool = False
    numbers: frozenset[str] = frozenset()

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
        return PhoneDemo()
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
    return PhoneDemo(True, frozenset(numbers))

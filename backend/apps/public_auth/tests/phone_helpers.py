"""Synthetic identities for guarded PostgreSQL/API tests, never runtime configuration."""
from dataclasses import replace
import secrets

from django.conf import settings
from apps.accounts.validation import canonical_phone


def allow_phone(phone=None):
    phone = canonical_phone(phone or f"+989{secrets.randbelow(1_000_000_000):09d}")
    settings.PHONE_DEMO = replace(settings.PHONE_DEMO, numbers=settings.PHONE_DEMO.numbers | {phone})
    return phone


def transient_code(response):
    code = response.json().get("demo_otp")
    valid = isinstance(code, str) and len(code) == 8 and code.isascii() and code.isdecimal()
    assert valid, "Expected real transient synthetic challenge; secret value omitted"
    return code

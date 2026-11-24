"""Synthetic identities for guarded PostgreSQL/API tests, never runtime configuration."""
import secrets

from apps.accounts.validation import canonical_phone


def canonical_test_phone(phone=None):
    """Return a controlled test number without changing authentication policy."""
    return canonical_phone(phone or f"+989{secrets.randbelow(1_000_000_000):09d}")


def transient_code(response):
    code = response.json().get("demo_otp")
    valid = isinstance(code, str) and len(code) == 8 and code.isascii() and code.isdecimal()
    assert valid, "Expected real transient synthetic challenge; secret value omitted"
    return code

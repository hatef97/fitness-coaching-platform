import ipaddress
import os
from pathlib import Path
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured
from django.views.decorators.debug import sensitive_variables
from shared.network import canonical_ip


def secret_file(variable):
    location = os.environ.get(variable)
    if not location:
        raise ImproperlyConfigured(f"{variable} must name a mounted secret file.")
    value = Path(location).read_text(encoding="utf-8").strip()
    if len(value) < 48 or value.lower().startswith(("change", "example", "placeholder")):
        raise ImproperlyConfigured(f"{variable} is missing or unsafe.")
    return value


def explicit_list(variable):
    items = [item.strip() for item in os.environ.get(variable, "").split(",") if item.strip()]
    if not items or any("*" in item or item.startswith(".") for item in items):
        raise ImproperlyConfigured(f"{variable} must be explicit and non-wildcard.")
    return items


def production_origins():
    origins = explicit_list("DJANGO_CSRF_TRUSTED_ORIGINS")
    for origin in origins:
        try:
            parsed = urlsplit(origin)
            parsed.port  # Validate malformed or out-of-range port syntax too.
            valid = (parsed.scheme == "https" and parsed.hostname
                     and not parsed.hostname.startswith(".")
                     and not parsed.username and not parsed.password
                     and not parsed.path and not parsed.query and not parsed.fragment)
        except ValueError:
            valid = False
        if not valid:
            raise ImproperlyConfigured("Production CSRF origins must be exact HTTPS origins without paths or credentials.")
    return origins


def proxy_addresses():
    values = explicit_list("FCP_TRUSTED_PROXY_IPS")
    try:
        return frozenset(canonical_ip(value) for value in values)
    except ValueError as error:
        raise ImproperlyConfigured("Trusted proxies must be individual valid IPs.") from error


@sensitive_variables()
def smtp_password():
    try:
        location = os.environ["SMTP_PASSWORD_FILE"]
        value = Path(location).read_text(encoding="utf-8").strip()
        if not value:
            raise ValueError
        return value
    except (KeyError, OSError, ValueError):
        raise ImproperlyConfigured("Production SMTP requires a nonempty mounted credential.") from None


def provider_host(host):
    host = host.strip().lower()
    if (not host or any(character.isspace() for character in host) or "/" in host or "@" in host
            or host in {"mailpit", "localhost", "localhost.localdomain"} or host.endswith(".localhost")):
        raise ImproperlyConfigured("Production must use a configured SMTP provider, not a local inbox.")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        if ":" in host:
            raise ImproperlyConfigured("Production SMTP host is invalid.") from None
    else:
        if address.is_loopback or address.is_unspecified:
            raise ImproperlyConfigured("Production SMTP must not use a loopback/local inbox.")
    return host

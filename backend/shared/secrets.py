"""Read independent mounted keys; never include file contents in exceptions."""
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from django.views.decorators.debug import sensitive_variables


class SecretUnavailable(Exception):
    pass


@sensitive_variables()
def mounted_secret(variable, minimum=32):
    try:
        path = os.environ[variable]
        value = Path(path).read_bytes().strip()
        if len(value) < minimum:
            raise ValueError
        return value
    except (KeyError, OSError, ValueError):
        raise SecretUnavailable("Required security material is unavailable.") from None


@sensitive_variables()
def admin_cipher():
    try:
        return Fernet(mounted_secret("ADMIN_MFA_KEY_FILE"))
    except (ValueError, TypeError):
        raise SecretUnavailable("Required security material is unavailable.") from None


@sensitive_variables()
def decrypt_admin_secret(ciphertext):
    try:
        return admin_cipher().decrypt(ciphertext.encode("ascii"))
    except (InvalidToken, ValueError, UnicodeError):
        raise SecretUnavailable("Required security material is unavailable.") from None

"""One-time enrollment grants and exclusively created private presentation."""
from contextlib import contextmanager
from datetime import timedelta
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets

from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from shared.secrets import mounted_secret
from .models import EnrollmentGrant


@sensitive_variables()
def enrollment_digest(token):
    return hmac.new(mounted_secret("ADMIN_ENROLLMENT_PEPPER_FILE"),
                    token.encode("ascii"), hashlib.sha256).hexdigest()


@contextmanager
@sensitive_variables()
def private_enrollment_grant(output_path):
    """Enclose the caller's transaction/commit; remove only this failed call's output."""
    path = Path(output_path).resolve()
    if not path.parent.is_dir():
        raise ValueError("The private output directory must already exist.")
    created = False

    @sensitive_variables()
    def present(user, operator_id):
        nonlocal created
        token = secrets.token_urlsafe(32)
        expiry = timezone.now() + timedelta(minutes=15)
        EnrollmentGrant.objects.create(user=user, token_digest=enrollment_digest(token),
            issued_mfa_version=user.mfa_version, expires_at=expiry, operator_id=operator_id)
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        created = True
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump({"user_id": str(user.pk), "grant": token, "expires_at": expiry.isoformat()}, stream)
            stream.flush()
            os.fsync(stream.fileno())

    try:
        yield present
    except Exception:
        if created:
            path.unlink()
        raise

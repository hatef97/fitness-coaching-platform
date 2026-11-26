"""Individual operator authorization from the restricted read-only host store."""
from dataclasses import dataclass
import json
import os
from pathlib import Path

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.views.decorators.debug import sensitive_variables

from apps.security_audit.services import operator_identifier


class OperatorDenied(Exception):
    def __init__(self, verified_id=""):
        self.verified_id = verified_id
        super().__init__("Operator authorization denied.")


@dataclass(frozen=True)
class VerifiedOperator:
    id: str
    action: str


@sensitive_variables()
def authorize_operator(operator_id, credential, action):
    try:
        if not settings.FCP_OPERATIONS_ENABLED or not operator_identifier(operator_id):
            raise OperatorDenied()
        store = json.loads(Path(os.environ["OPERATOR_AUTHORIZATION_STORE_FILE"]).read_text(encoding="utf-8"))
        if type(store.get("version")) is not int or store["version"] != 1 or not isinstance(store.get("operators"), list):
            raise OperatorDenied()
        matches = [row for row in store["operators"] if row.get("id") == operator_id]
        if len(matches) != 1:
            # Spend a password-hash operation for missing identities too.
            make_password(credential)
            raise OperatorDenied()
        row = matches[0]
        encoded = row.get("credential_hash", "")
        if not encoded.startswith("argon2$") or not check_password(credential, encoded):
            raise OperatorDenied()
        permissions = row.get("permissions")
        if (not isinstance(permissions, list) or
                not all(value in {"provision_admin", "reset_admin_password", "reset_admin_mfa", "provision_demo_coach"} for value in permissions) or
                action not in permissions):
            raise OperatorDenied(operator_id)
        return VerifiedOperator(operator_id, action)
    except (OSError, KeyError, ValueError, TypeError, AttributeError):
        raise OperatorDenied() from None

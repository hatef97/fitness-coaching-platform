"""One-shot controlled synthetic fixture, never an HTTP or automatic signup path.

Uses the existing authorized command with a temporary, single-action synthetic
operator credential. The original Administrator authorization store is untouched.
"""
import io
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID


def main():
    if (len(sys.argv) != 4 or sys.argv[1] not in {"--user-id", "--phone"} or sys.argv[3] != "--confirm-synthetic" or
            os.environ.get("DATABASE_NAME") != "fcp_phone_demo" or os.environ.get("FCP_ENVIRONMENT") != "demo" or
            os.environ.get("FCP_LOCAL_PROFILE") != "phone-demo" or os.environ.get("FCP_PHONE_DEMO_ENABLED") != "1"):
        raise ValueError("Exact synthetic operator profile required")
    user_id = UUID(sys.argv[2]) if sys.argv[1] == "--user-id" else None
    sys.path.insert(0, "/app")
    import django
    django.setup()
    from django.conf import settings
    from django.contrib.auth.hashers import make_password
    from django.core.management import call_command
    from django.db import connection
    from apps.accounts.models import User
    if not settings.FCP_OPERATIONS_ENABLED or not settings.PHONE_DEMO.enabled:
        raise ValueError("Explicit operator authority required")
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(),current_user")
        if cursor.fetchone() != ("fcp_phone_demo", "fcp_app"):
            raise ValueError("Foreign database authority")
    path = Path("/run/phase2-synthetic-phones.json")
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
        raise ValueError("Controlled synthetic manifest required")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    user = User.objects.get(pk=user_id) if user_id else User.objects.get(phone=sys.argv[2])
    user_id = user.pk
    if (manifest.get("purpose") != "local-university-demo-synthetic-only" or
            user.phone not in manifest.get("synthetic_numbers", []) or user.identity_kind != "PHONE_DEMO" or
            user.account_category != "COACH" or not user.display_name.startswith("مربی مصنوعی")):
        raise ValueError("Only explicitly marked synthetic Coach fixtures are supported")
    credential = secrets.token_urlsafe(32)
    with TemporaryDirectory(prefix="phone-coach-fixture-") as directory:
        store = Path(directory) / "operator.json"
        store.write_text(json.dumps({"version": 1, "operators": [{"id": "synthetic-phase2-demo",
            "credential_hash": make_password(credential), "permissions": ["provision_demo_coach"]}]}), encoding="utf-8")
        os.chmod(store, 0o600)
        os.environ["OPERATOR_AUTHORIZATION_STORE_FILE"] = str(store)
        # Controlled fixture input, matching the existing professor Admin driver.
        # The command still performs real Argon2/action/context authorization.
        with patch("getpass.getpass", return_value=credential):
            call_command("provision_phase2_demo_coach", user_id=str(user_id), operator_id="synthetic-phase2-demo",
                         confirm_synthetic=True, stdout=io.StringIO())
    print(json.dumps({"synthetic_coach_eligible": True, "professional_credentials_verified": False,
                      "original_operator_store_modified": False}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("SYNTHETIC_COACH_PROVISION_REFUSED: confirm the exact local fixture and operator context; private diagnostics omitted.", file=sys.stderr)
        sys.exit(1)

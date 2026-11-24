"""Local-only HTTPS rehearsal cannot become a deployed phone-auth bypass."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from tests.test_phone_demo_configuration import demo_environment


def configuration_probe(tmp_path, change=None):
    environment = os.environ.copy()
    environment.update(demo_environment(tmp_path))
    for variable in ["DJANGO_SECRET_KEY_FILE", "DATABASE_PASSWORD_FILE"]:
        path = tmp_path / variable
        path.write_text("s" * 64)
        environment[variable] = str(path)
    environment.update(FCP_LOCAL_TLS_TEST="1",
        DJANGO_CSRF_TRUSTED_ORIGINS="https://localhost:8087,https://127.0.0.1:8087")
    environment.update(change or {})
    code = """import json
from config.settings import phone_demo_tls as c
print(json.dumps({'phone_demo':c.PHONE_DEMO.enabled,'csrf_secure':c.CSRF_COOKIE_SECURE,
'session_secure':c.SESSION_COOKIE_SECURE,'refresh_name':c.PUBLIC_REFRESH_COOKIE_NAME,
'redirect':c.SECURE_SSL_REDIRECT,'hsts':c.SECURE_HSTS_SECONDS,'admin_mfa_gate':c.FCP_ADMIN_LOGIN_ENABLED}))
"""
    return subprocess.run([sys.executable, "-c", code], env=environment,
        cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=10)


def test_exact_phone_demo_https_rehearsal_has_secure_cookies_and_no_persistent_hsts(tmp_path):
    result = configuration_probe(tmp_path)
    assert result.returncode == 0, "Local TLS configuration must load; private values omitted"
    assert json.loads(result.stdout) == {"phone_demo": True, "csrf_secure": True, "session_secure": True,
        "refresh_name": "__Secure-fcp_refresh", "redirect": True, "hsts": 0, "admin_mfa_gate": True}


@pytest.mark.parametrize("change", [{"FCP_LOCAL_TLS_TEST": "0"}, {"FCP_PHONE_DEMO_ENABLED": "0"},
    {"FCP_ENVIRONMENT": "production"}, {"DATABASE_NAME": "fcp_development"},
    {"DJANGO_CSRF_TRUSTED_ORIGINS": "https://untrusted.example"}])
def test_phone_demo_tls_rejects_missing_explicit_gate_deployment_or_wrong_target(tmp_path, change):
    assert configuration_probe(tmp_path, change).returncode != 0

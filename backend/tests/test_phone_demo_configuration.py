import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from django.core.exceptions import ImproperlyConfigured

from config.phone_demo import configure_phone_demo


def demo_environment(tmp_path):
    path = tmp_path / "synthetic-phones.json"
    path.write_text(json.dumps({"purpose": "local-university-demo-synthetic-only",
        "synthetic_numbers": ["+989000000001", "+989000000002"]}), encoding="utf-8")
    return {"FCP_PHONE_DEMO_ENABLED": "1", "FCP_LOCAL_PROFILE": "phone-demo",
        "FCP_ENVIRONMENT": "demo", "DATABASE_NAME": "fcp_phone_demo",
        "FCP_TRUSTED_PROXY_IPS": "172.29.194.2", "DJANGO_ALLOWED_HOSTS": "localhost,127.0.0.1",
        "FCP_PHONE_DEMO_NUMBERS_FILE": str(path)}


def test_demo_is_disabled_by_default_even_with_a_frontend_or_debug_flag():
    assert not configure_phone_demo({"DEBUG": "true", "NEXT_PUBLIC_DEMO_OTP": "1"}).enabled


def test_only_exact_isolated_synthetic_demo_configuration_enables_disclosure(tmp_path):
    configured = configure_phone_demo(demo_environment(tmp_path))
    assert configured.enabled and len(configured.numbers) == 2
    assert configured.accepts_client("127.0.0.1") and configured.accepts_client("::1")
    # Docker Desktop maps loopback-published traffic to the explicit bridge
    # ingress. Only this fixed profile's trusted edge may assert that address.
    assert configured.accepts_client("172.29.195.1")
    assert not configured.accepts_client("172.29.194.1")
    assert not configured.accepts_client("172.29.194.128")
    assert not configured.accepts_client("192.0.2.10")


@pytest.mark.parametrize("change", [
    {"FCP_ENVIRONMENT": "production"}, {"FCP_ENVIRONMENT": "development"},
    {"FCP_LOCAL_PROFILE": "professor-demo"}, {"DATABASE_NAME": "fcp_professor_demo"},
    {"FCP_TRUSTED_PROXY_IPS": "127.0.0.1"}, {"DJANGO_ALLOWED_HOSTS": "*"},
    {"FCP_PHONE_DEMO_ENABLED": "true"}, {"FCP_PHONE_DEMO_NUMBERS_FILE": ""},
])
def test_unsafe_or_deployed_demo_configuration_fails_closed(tmp_path, change):
    environment = demo_environment(tmp_path)
    environment.update(change)
    with pytest.raises(ImproperlyConfigured):
        configure_phone_demo(environment)


@pytest.mark.parametrize("numbers", [[], ["09123456789"], ["+989000000001", "+989000000001"],
    ["+989000000001", "arbitrary"]])
def test_demo_allowlist_is_explicit_canonical_unique_and_nonempty(tmp_path, numbers):
    environment = demo_environment(tmp_path)
    path = tmp_path / "synthetic-phones.json"
    path.write_text(json.dumps({"purpose": "local-university-demo-synthetic-only", "synthetic_numbers": numbers}), encoding="utf-8")
    with pytest.raises(ImproperlyConfigured):
        configure_phone_demo(environment)


@pytest.mark.parametrize("module", ["production", "administration", "operations", "migration", "local"])
def test_deployed_wrappers_reject_disclosure_before_loading_any_secret(tmp_path, module):
    environment = os.environ.copy()
    environment.update(demo_environment(tmp_path))
    environment["FCP_ENVIRONMENT"] = "production"
    result = subprocess.run([sys.executable, "-c", "import config.settings." + module],
        env=environment, cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True)
    assert result.returncode != 0
    assert "Phone OTP disclosure requires the exact isolated local synthetic demo profile." in result.stderr

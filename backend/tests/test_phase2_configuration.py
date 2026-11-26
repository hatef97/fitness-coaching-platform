"""Public preparation/probe boundaries; no database access in these tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import runpy
from unittest.mock import Mock

import pytest

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_probe_refuses_runtime_database_authority_before_network_access(tmp_path):
    marker = tmp_path / "target.json"
    marker.write_text(json.dumps({
        "purpose": "phase2-isolated-synthetic-test", "profile": "phase2-test",
        "project": "fcp-p2-test", "database": "fcp_phase2_test", "bucket": "fcp-phase2-private",
    }))
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/verify-phase2-services.py"), "--check-target", "--target-file", str(marker)],
        env={**os.environ, "FCP_PHASE2_PROFILE": "phase2-test", "DATABASE_HOST": "postgres"},
        text=True, capture_output=True, timeout=15,
    )
    assert result.returncode != 0
    assert json.loads(result.stdout)["verification"] == "failed"
    assert "Traceback" not in result.stderr


def test_isolated_storage_has_no_published_ports_or_bootstrap_keys_in_probe():
    config = yaml.safe_load((ROOT / "infra/compose.phase2-test.yaml").read_text())
    assert config["name"] == "fcp-p2-test"
    assert config["networks"]["phase2_private"]["internal"] is True
    for service in config["services"].values():
        assert not service.get("ports")
        assert service["networks"] == ["phase2_private"]
        assert service["mem_limit"]
    root_keys = {"minio_root_user", "minio_root_password"}
    assert root_keys.isdisjoint(config["services"]["compatibility"]["secrets"])
    assert root_keys <= set(config["services"]["storage_bootstrap"]["secrets"])
    assert config["services"]["postgres_test"]["environment"]["POSTGRES_DB"] == "fcp_phase2_test"
    assert config["services"]["minio"]["environment"]["MINIO_BROWSER"] == "off"


def test_foundations_can_run_without_starting_or_mounting_unqualified_storage():
    config = yaml.safe_load((ROOT / "infra/compose.phase2-test.yaml").read_text())
    default_services = {name for name, service in config["services"].items() if not service.get("profiles")}
    assert default_services == {"postgres_test", "redis_test"}
    probe = config["services"]["foundations"]
    assert "--foundations" in probe["command"]
    assert set(probe["depends_on"]) == {"postgres_test", "redis_test"}
    assert set(probe["secrets"]) == {"database_password", "migration_password", "assessment_key"}


@pytest.mark.parametrize("marker", [None, {"flags": ["on"]}])
def test_redis_probe_rejects_unmarked_service_before_any_fixture_write(marker):
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        probe = runpy.run_path(str(ROOT / "scripts/verify-phase2-services.py"))
    finally:
        sys.path.pop(0)
    cache = Mock()
    cache.acl_getuser.return_value = marker
    with pytest.raises(RuntimeError, match="Redis.*marker"):
        probe["verify_redis_compatibility"](cache)
    cache.set.assert_not_called()
    cache.delete.assert_not_called()

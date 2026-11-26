"""One fail-closed identity contract for isolated Phase2 operation probes."""
import json
import os
from pathlib import Path

EXPECTED = {
    "purpose": "phase2-isolated-synthetic-test", "profile": "phase2-test",
    "project": "fcp-p2-test", "database": "fcp_phase2_test", "bucket": "fcp-phase2-private",
}


def require_target(location):
    runtime_database = ("DATABASE_HOST", "DATABASE_PORT", "DATABASE_NAME", "DATABASE_USER", "DATABASE_PASSWORD", "DATABASE_PASSWORD_FILE", "DATABASE_URL")
    if any(os.environ.get(name) for name in runtime_database):
        raise ValueError("Runtime database authority is forbidden in isolated probes")
    if os.environ.get("FCP_ENVIRONMENT") not in (None, "test", "phase2-test"):
        raise ValueError("Non-test environment is forbidden")
    if os.environ.get("FCP_DATABASE_NAME", EXPECTED["database"]) != EXPECTED["database"]:
        raise ValueError("Isolated database name mismatch")
    path = Path(location)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 16384:
        raise ValueError("Invalid test target marker")
    marker = json.loads(path.read_text())
    if os.environ.get("FCP_PHASE2_PROFILE") != "phase2-test" or marker != EXPECTED:
        raise ValueError("Refusing target outside isolated Phase2 fixture")
    return marker

"""Compare public application source hashes and operator-store mount isolation."""
from datetime import datetime, timezone
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--record", default="docs/verification/p1-012/runtime-source-and-isolation.json")
parser.add_argument("--environment", choices=["admin-tests", "professor-demo", "phone-demo"], default="admin-tests")
args = parser.parse_args()
path = (root / args.record).resolve()
if not path.is_relative_to(root / "docs/verification") or path.exists():
    raise RuntimeError("A new verification destination inside docs/verification is required.")
containers = [f"fcp-p1001-{args.environment}-backend-1", f"fcp-p1001-{args.environment}-mail-worker-1"]
checks = []
for container in containers:
    inspected = json.loads(subprocess.check_output(["docker", "inspect", container], text=True, timeout=12))[0]
    environment = dict(value.split("=", 1) for value in inspected["Config"]["Env"] if "=" in value)
    destinations = {mount["Destination"] for mount in inspected["Mounts"]}
    expected_database = {"professor-demo": "fcp_professor_demo", "admin-tests": "fcp_admin_tests", "phone-demo": "fcp_phone_demo"}[args.environment]
    assert environment["FCP_ENVIRONMENT"] == ("test" if args.environment == "admin-tests" else "demo")
    assert environment["DATABASE_NAME"] == expected_database
    if args.environment == "phone-demo" and "backend" in container:
        assert environment["FCP_LOCAL_PROFILE"] == "phone-demo" and environment["FCP_PHONE_DEMO_ENABLED"] == "1"
    elif args.environment == "phone-demo":
        # The historical EMAIL/maintenance worker cannot disclose demo codes.
        assert environment.get("FCP_PHONE_DEMO_ENABLED", "0") != "1"
    assert "OPERATOR_AUTHORIZATION_STORE_FILE" not in environment
    assert not any("operator_authorization_store" in value for value in destinations)
    checks.append({"container": container, "image_id": inspected["Image"],
                   "operator_store_environment_absent": True, "operator_store_mount_absent": True})
    if "mail-worker" in container:
        assert "ADMIN_MFA_KEY_FILE" not in environment
relative_paths = sorted(str(path.relative_to(root / "backend")).replace("\\", "/")
    for directory in ["apps", "config", "shared"] for path in (root / "backend" / directory).rglob("*.py")
    if "tests" not in path.parts and "__pycache__" not in path.parts)
result = subprocess.run(["docker", "exec", "-i", containers[0], "python", "-", *relative_paths],
    input=(root / "scripts/inspect-runtime-source.py").read_text(), capture_output=True, text=True, check=True, timeout=20)
rows = json.loads(result.stdout)
mismatches = [row["path"] for row in rows
    if hashlib.sha256((root / "backend" / row["path"]).read_bytes()).hexdigest() != row["sha256"]]
assert not mismatches, mismatches
record = {"utc": datetime.now(timezone.utc).isoformat(), "container_checks": checks,
          "database": expected_database, "matched_product_python_files": len(rows), "mismatches": mismatches, "files": rows}
image_names = [f"fcp-p1001-{args.environment}-{name}-1" for name in ("backend", "mail-worker", "frontend", "gateway")]
inspected_images = json.loads(subprocess.check_output(["docker", "inspect", *image_names], text=True, timeout=12))
record["images"] = {item["Name"].lstrip("/"): item["Image"] for item in inspected_images}
path.write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps({"matched_product_python_files": len(rows), "mismatches": mismatches,
                  "operator_store_absent_from_web_and_worker": True, "evidence": str(path.relative_to(root))}))

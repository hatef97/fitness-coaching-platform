"""Fresh-volume proof of the approved cached artifact, not a registry/security scan.

Reuses the frozen ordinary SDK compatibility driver. New isolated volumes and
synthetic credentials only; no application or historical storage volume is read.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "docs/verification/p2-004/silo-compatibility"
IMAGE = "docker.io/pgsty/silo@sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd"


def main():
    evidence = ROOT / "docs/verification/p2-024"
    evidence.mkdir(parents=True, exist_ok=True)
    receipt = evidence / "clean-pinned-storage-install.json"
    if receipt.exists():
        receipt = evidence / ("clean-pinned-storage-install-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    records = []

    def run(command, timeout=60):
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=timeout)
        records.append({"command": command, "exit_code": result.returncode,
                        "stdout": result.stdout, "stderr": result.stderr})
        if result.returncode:
            raise RuntimeError("Recorded ordinary installation operation failed")
        return result.stdout

    state = {"started": datetime.now(timezone.utc).isoformat(), "records": records,
             "artifact": IMAGE, "fresh_registry_pull_verified": False,
             "signature_or_attestation_verified": False, "existing_volumes_deleted": False,
             "driver_sha256": {name: hashlib.sha256((PROOF / name).read_bytes()).hexdigest()
                               for name in ("compose.yaml", "prepare-evaluation.py", "check.py")}}
    base = None
    phone = "fcp-p1001-phone-demo-frontend-1"
    restore_phone = False
    try:
        identity = json.loads(run(["docker", "image", "inspect", "--format",
                                   "{{json .}}", IMAGE]))
        # Retain only public artifact identity, not Docker runtime configuration.
        records[-1]["stdout"] = "Public image identity extracted into artifact_identity"
        if not any(item.endswith(IMAGE.split("@", 1)[1]) for item in identity["RepoDigests"]):
            raise RuntimeError("Approved manifest identity unavailable")
        state["artifact_identity"] = {"image_id": identity["Id"], "repo_digests": identity["RepoDigests"],
                                      "platform": identity["Os"] + "/" + identity["Architecture"]}
        inspected = json.loads(run(["docker", "inspect", "--format", "{{json .}}", phone]))
        records[-1]["stdout"] = "Owned frontend identity/state verified; runtime environment omitted"
        labels = inspected["Config"]["Labels"]
        if labels.get("com.docker.compose.project") != "fcp-p1001-phone-demo" or labels.get("com.docker.compose.service") != "frontend":
            raise RuntimeError("Unexpected frontend identity")
        restore_phone = inspected["State"]["Running"]
        if restore_phone:
            run(["docker", "stop", phone])
        prepared = json.loads(run([sys.executable, str(PROOF / "prepare-evaluation.py")]))
        state["new_project"] = prepared["project"]
        base = ["docker", "compose", "--env-file", prepared["env_file"], "-f", str(PROOF / "compose.yaml")]
        run(base + ["config", "--quiet"])
        run(base + ["run", "--rm", "--no-deps", "initialize"])
        run(base + ["up", "-d", "--no-deps", "storage", "recovery"])
        names = [prepared["project"] + "-" + name + "-1" for name in ("storage", "recovery")]
        for _ in range(20):
            health = run(["docker", "inspect", "--format", "{{.State.Health.Status}}", *names]).splitlines()
            if health == ["healthy", "healthy"]:
                break
            time.sleep(1)
        else:
            raise RuntimeError("Fresh pinned installation not healthy")
        run(base + ["run", "--rm", "--no-deps", "check"])
        state["fresh_volume_install_and_standard_sdk_checks_passed"] = True
    finally:
        cleanup_ok = True
        if base:
            try:
                run(base + ["stop", "storage", "recovery"])
            except Exception:
                cleanup_ok = False
        if restore_phone:
            try:
                run(["docker", "start", phone])
                for _ in range(30):
                    restored_health = run(["docker", "inspect", "--format", "{{.State.Health.Status}}", phone]).strip()
                    if restored_health == "healthy":
                        state["owned_frontend_health_verified"] = True
                        break
                    time.sleep(1)
                else:
                    raise RuntimeError("Owned frontend did not return healthy")
            except Exception:
                cleanup_ok = False
        state["new_services_stopped_and_owned_frontend_restored"] = cleanup_ok
        state["finished"] = datetime.now(timezone.utc).isoformat()
        with receipt.open("x", encoding="utf-8") as output:
            output.write(json.dumps(state, indent=2) + "\n")
        if not cleanup_ok:
            raise RuntimeError("Recorded owned-service recovery requires attention")
    print("Clean pinned cached-artifact installation and ordinary SDK proof passed; no registry-pull claim.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("CLEAN_INSTALL_NOT_VERIFIED: inspect the bounded sanitized receipt; no existing data removed.", file=sys.stderr)
        sys.exit(1)

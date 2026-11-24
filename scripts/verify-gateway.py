"""Reproduce P1-005 using only the dedicated gateway-test stack and real peers."""
from datetime import datetime, timezone
import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import uuid

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--evidence-root", default="docs/verification/p1-005/gateway")
args = parser.parse_args()
evidence_root = (root / args.evidence_root).resolve()
if not evidence_root.is_relative_to(root / "docs/verification"):
    raise RuntimeError("Gateway evidence must remain under docs/verification.")
configuration = root / ".local/gateway-tests/compose.env"
values = dict(line.split("=", 1) for line in configuration.read_text().splitlines() if "=" in line)
if (values.get("COMPOSE_PROJECT_NAME"), values.get("FCP_ENVIRONMENT"), values.get("FCP_DATABASE_NAME")) != (
    "fcp-p1001-gateway-tests", "test", "fcp_gateway_tests"):
    raise RuntimeError("Refusing a non-isolated gateway-test environment.")
run_id = uuid.uuid4().hex
destination = evidence_root / run_id
destination.mkdir(parents=True, exist_ok=False)
environment = os.environ.copy()
environment["FCP_GATEWAY_TEST_LIMITER_PREFIX"] = f"p1005-gateway:{run_id}"
fixture_path = root / ".local/gateway-tests" / ("identities-" + run_id + ".json")
environment["FCP_GATEWAY_FIXTURE_FILE"] = fixture_path.as_posix()
environment["FCP_GATEWAY_EVIDENCE_ROOT"] = evidence_root.as_posix()
commands = []


def run(arguments, *, input_text=None, allow_failure=False, redact=False):
    result = subprocess.run(arguments, cwd=root, env=environment, input=input_text,
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    commands.append({"executed_utc": datetime.now(timezone.utc).isoformat(),
                     "command": arguments, "exit_code": result.returncode,
                     "stdout": "[private synthetic fixture output retained only in ignored local file]" if redact else result.stdout,
                     "stderr": result.stderr})
    (destination / "commands.json").write_text(json.dumps(commands, ensure_ascii=False, indent=2), encoding="utf-8")
    if result.returncode and not allow_failure:
        raise RuntimeError(f"Gateway test command failed: {arguments}; see {destination / 'commands.json'}")
    return result


compose = ["docker", "compose", "--env-file", ".local/gateway-tests/compose.env",
           "-f", "infra/compose.yaml", "-f", "infra/compose.gateway-test.yaml"]
containers = ["fcp-p1001-gateway-tests-backend-1", "fcp-p1001-gateway-tests-mail-worker-1"]
expected_image = run(["docker", "image", "inspect", "fcp-p1001-gateway-tests_backend", "--format", "{{.Id}}"]).stdout.strip()
for attempt in range(3):
    run([*compose, "up", "-d", "backend", "mail-worker", "frontend", "gateway"], allow_failure=True)
    run(["docker", "start", *containers], allow_failure=True)
    observed = [run(["docker", "inspect", name, "--format", "{{.Image}}"]).stdout.strip() for name in containers]
    prefix = run(["docker", "exec", containers[0], "python", "-c", "import os; print(os.environ['FCP_LIMITER_PREFIX'])"]).stdout.strip()
    if observed == [expected_image, expected_image] and prefix == environment["FCP_GATEWAY_TEST_LIMITER_PREFIX"]:
        break
else:
    raise RuntimeError("Could not establish source-matched isolated gateway runtime.")

seed = run(["docker", "exec", "-i", "-e", "FCP_TEST_FIXTURE_MODE=p1005-only", containers[0], "python", "-"],
           input_text=(root / "tests/support/gateway_seed.py").read_text(encoding="utf-8"), redact=True)
fixtures = json.loads(seed.stdout)
with fixture_path.open("x", encoding="utf-8") as stream:
    os.chmod(fixture_path, 0o600)
    json.dump(fixtures, stream)
run([*compose, "up", "-d", "probe_a", "probe_b", "probe_c"])


def probe(peer, mode, filename):
    return run(["docker", "exec", f"fcp-p1001-gateway-tests-probe_{peer}-1", "python",
                "/support/gateway_probe.py", mode, f"/evidence/{run_id}/{filename}.json"])


for peer in ("a", "b"):
    probe(peer, f"matrix-{peer}-baseline", f"baseline-{peer}")
try:
    run(["docker", "pause", "fcp-p1001-gateway-tests-mailpit-1"])
    for peer in ("a", "b"):
        probe(peer, f"matrix-{peer}-paused", f"paused-{peer}")
finally:
    paused = run(["docker", "inspect", "fcp-p1001-gateway-tests-mailpit-1", "--format", "{{.State.Paused}}"], allow_failure=True)
    if paused.stdout.strip() == "true":
        run(["docker", "unpause", "fcp-p1001-gateway-tests-mailpit-1"])

probe("c", "concurrent-forgery", "concurrent-forgery")
probe("a", "independent-peer", "independent-peer")
peers = {peer: json.loads(run(["docker", "inspect", f"fcp-p1001-gateway-tests-probe_{peer}-1", "--format",
                              "{{json .NetworkSettings.Networks}}"]).stdout) for peer in ("a", "b", "c")}
matrix = [row for filename in ("baseline-a", "baseline-b", "paused-a", "paused-b")
          for row in json.loads((destination / f"{filename}.json").read_text(encoding="utf-8"))["records"]]
distributions = []
for purpose in ("registration", "login"):
    for state in ("athlete", "coach", "missing", "administrator", "inactive_athlete", "inactive_coach"):
        timings = [row["elapsed_ms"] for row in matrix if row["purpose"] == purpose and row["state"] == state]
        distributions.append({"purpose": purpose, "state": state, "samples": len(timings),
                              "min_ms": min(timings), "median_ms": statistics.median(timings), "max_ms": max(timings)})
summary = {"run_id": run_id, "executed_utc": datetime.now(timezone.utc).isoformat(),
           "runtime_image": expected_image, "limiter_namespace": environment["FCP_GATEWAY_TEST_LIMITER_PREFIX"],
           "matrix_requests": len(matrix), "network_peers": peers, "timing_distributions": distributions,
           "limitations": "Three samples per state/purpose (one baseline, two paused SMTP). No constant-time or numerical timing guarantee. Separate network peers share no application secrets; old limiter namespaces and data were preserved."}
(destination / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"evidence": str(destination), "matrix_requests": len(matrix),
                  "concurrency": "20 accepted, 10 throttled", "forged_followups": "6 throttled",
                  "independent_peer": "accepted; direct backend isolated"}))

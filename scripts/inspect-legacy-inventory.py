"""Read-only aggregate inventory of fixed local profiles; never emit identities."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("development", "demo", "test", "gateway-tests", "admin-tests", "tls-tests", "professor-demo")
destination = ROOT / "docs/verification/cp1-01/schema/legacy-inventory.json"
if destination.exists():
    raise RuntimeError("Preserve the existing inventory; choose a new explicitly reviewed record for a repeat.")

manifest = json.loads((ROOT / "docs/demo/phase-1-synthetic-accounts.json").read_text(encoding="utf-8"))
addresses = [item["email"] for item in manifest["public_accounts"]] + [manifest["administrator"]["email"]]
if len(addresses) != 3 or not all(re.fullmatch(r"(?:restore|admin)-[a-f0-9-]{32,36}@example\.test", x) for x in addresses):
    raise RuntimeError("Only the previously generated synthetic manifest identities may be compared.")
results = []
for profile in PROFILES:
    database = "fcp_" + profile.replace("-", "_")
    query = """SELECT json_build_object('database',current_database(),'accounts',count(*),
        'public_accounts',count(*) FILTER(WHERE account_category IN ('ATHLETE','COACH')),
        'reserved_example_test_accounts',count(*) FILTER(WHERE email ~ '@example[.]test$')) FROM accounts_user"""
    commands = ["docker", "exec", "-e", "PGOPTIONS=-c default_transaction_read_only=on",
        f"fcp-p1001-{profile}-postgres-1", "psql", "-X", "-q", "-t", "-A", "-U", "fcp_app", "-d", database, "-c"]
    observed = subprocess.run(commands + [query], capture_output=True, text=True, encoding="utf-8")
    if observed.returncode:
        raise RuntimeError("Local aggregate inventory unavailable; no cutover approved for " + profile)
    record = json.loads(observed.stdout)
    record["selected_for_cutover"] = False
    record["provenance"] = "Reserved test-domain counts alone do not certify every row; legacy runtime/data remain untouched"
    if profile == "professor-demo":
        literals = ",".join("'" + address + "'" for address in addresses)
        selected = subprocess.run(commands + ["SELECT count(*) FROM accounts_user WHERE email IN (" + literals + ")"],
            capture_output=True, text=True, encoding="utf-8", check=True)
        if int(selected.stdout.strip()) != 3:
            raise RuntimeError("Historical selected synthetic identities do not match; block their cutover.")
        record["confirmed_selected_synthetic_manifest_identities"] = 3
        record["provenance_sources"] = ["docs/demo/phase-1-synthetic-accounts.json", "tests/e2e/public-account.ts", "tests/e2e/prepare-admin-fixture.py"]
    results.append(record)

result = {"observed_utc": datetime.now(timezone.utc).isoformat(), "read_only": True,
    "profiles": results, "personal_identifiers_or_credentials_emitted": False,
    "cutover_policy": "Only a new empty isolated phone-demo target is selected. Existing stacks/data remain unchanged. Real or unconfirmed affected identities block any future legacy cutover.",
    "legacy_relogin_limit": "Confirmed synthetic legacy users retain original valid sessions/data, but cannot initiate new email login on an approved phone-only candidate; no guessed phone/linking/reassignment."}
destination.parent.mkdir(parents=True, exist_ok=True)
destination.write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps({"profiles": len(results), "accounts": sum(r["accounts"] for r in results),
    "reserved_test_domain_accounts": sum(r["reserved_example_test_accounts"] for r in results),
    "confirmed_selected_manifest_identities": 3, "existing_environment_cutovers": 0, "database_writes": 0}))

"""Compare nonsecret demo identities with the exact synthetic PostgreSQL target."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-names", action="store_true", help="Correct documentation names from observed data; never mutate accounts.")
    args = parser.parse_args()
    path = ROOT / "docs/demo/phase-1-synthetic-accounts.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    selected = manifest["public_accounts"]
    assert len(selected) == 2 and {item["role"] for item in selected} == {"ATHLETE", "COACH"}
    emails = [item["email"] for item in selected]
    assert all(re.fullmatch(r"restore-[a-f0-9-]{36}@example\.test", email) for email in emails)
    # Only validated generated synthetic addresses are interpolated; this tool
    # has no arbitrary database/host/SQL input and executes SELECT only.
    literals = ",".join("'" + email + "'" for email in emails)
    query = "SELECT json_build_object('database',current_database(),'accounts',json_agg(json_build_object('email',email,'role',account_category,'display_name',display_name))) FROM accounts_user WHERE email IN (" + literals + ")"
    raw = subprocess.check_output(["docker", "exec", "-e", "PGOPTIONS=-c default_transaction_read_only=on",
        "fcp-p1001-professor-demo-postgres-1", "psql", "-X", "-q", "-t", "-A", "-U", "fcp_app", "-d", "fcp_professor_demo", "-c", query],
        text=True, encoding="utf-8")
    observed = json.loads(raw)
    assert observed["database"] == "fcp_professor_demo"
    accounts = {item["email"]: item for item in observed["accounts"]}
    assert set(accounts) == set(emails)
    for item in selected:
        actual = accounts[item["email"]]
        assert item["role"] == actual["role"], "Selected demo role mismatch"
        if args.refresh_names:
            item["display_name"] = actual["display_name"]
        assert item["display_name"] == actual["display_name"], "Nonsecret demo display name differs from observed PostgreSQL"
    if args.refresh_names:
        path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"selected_public_accounts": len(selected), "identities_roles_names_match_postgresql": True,
                      "database_read_only": True, "documentation_names_refreshed": args.refresh_names}))


if __name__ == "__main__":
    main()

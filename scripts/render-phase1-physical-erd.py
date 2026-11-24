"""Render the actual physical catalog from the guarded PostgreSQL introspection."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BUSINESS = {"accounts_user", "accounts_athleteprofile", "accounts_coachprofile"}
SUPPORT = {"public_auth_otpchallenge", "public_auth_publicsession", "admin_security_admintotpdevice",
           "admin_security_enrollmentgrant", "admin_security_recoverycode", "security_audit_event"}


def render(snapshot):
    tables = snapshot["tables"]
    lines = ["# Phase 1 actual physical ERD and PostgreSQL catalog", "",
        "CP1-01/P1-023 current SELECT-only introspection, PostgreSQL17.12, isolated `fcp_phone_demo`; source: "
        "[phone-schema.json](../verification/cp1-01/cumulative/phone-schema.json). This is the actual migrated candidate, not the semester conceptual model.", "",
        "**18 physical tables: 3 business-domain, 6 application-owned security-support, 9 framework/integration.** "
        "Custom User is business; its permission joins are framework integration. EXT-01 (12-table interpretation) and EXT-02 (deadline) remain unresolved. "
        "No padding, academic-compliance or professor-acceptance claim. Planned later-phase entities are in the separate "
        "[conceptual ERD](phase-1-planned-conceptual-erd.md).", "",
        "The diagram includes every introspected column. PK/FK/UK identify single-column keys; complete composite/partial indexes and all actual constraints appear below. "
        "Nullability, SQL defaults and exact lengths are in the catalog. Django ORM defaults and deletion behavior are distinct from SQL defaults/foreign-key rules.", "", "```mermaid", "erDiagram"]
    edges = []
    for table in tables:
        name = table["table"]
        lines.append(f"  {name} {{")
        for column in table["columns"]:
            key = column["name"]
            constraints = table["constraints"]
            marks = [kind for kind, ctype in (("PK", "p"), ("FK", "f"), ("UK", "u"))
                     if any(c["kind"] == ctype and re.match(r"^(?:PRIMARY KEY|UNIQUE|FOREIGN KEY) \(" + re.escape(key) + r"\)", c["definition"]) for c in constraints)]
            lines.append(f"    {column['postgres_type']} {key}" + (" " + ",".join(marks) if marks else ""))
        lines.append("  }")
        for constraint in table["constraints"]:
            match = re.search(r"FOREIGN KEY \((\w+)\) REFERENCES (\w+)\((\w+)\)", constraint["definition"])
            if not match:
                continue
            field, parent, _ = match.groups()
            nullable = next(c["nullable"] == "YES" for c in table["columns"] if c["name"] == field)
            unique = any(c["kind"] in {"p", "u"} and re.search(r"\(" + re.escape(field) + r"\)", c["definition"]) for c in table["constraints"])
            edges.append(f"  {parent} {'|o' if nullable else '||'}--{'o|' if unique else 'o{'} {name} : {field}")
    lines.extend(edges)
    lines.extend(["```", "", "## Table classification", "", "| Table | Classification |", "| --- | --- |"])
    for table in tables:
        name = table["table"]
        group = "Business domain" if name in BUSINESS else "Application security-support" if name in SUPPORT else "Framework/integration"
        lines.append(f"| `{name}` | {group} |")
    lines += ["", "## Physical fields, constraints and indexes", ""]
    for table in tables:
        lines += ["### " + table["table"], "", "| Column | PostgreSQL type | Nullable | SQL default |", "| --- | --- | --- | --- |"]
        for c in table["columns"]:
            kind = c["type"] + (f"({c['maximum_length']})" if c["maximum_length"] is not None else "")
            default = c["default"] if c["default"] is not None else "No SQL default"
            lines.append(f"| `{c['name']}` | `{kind}` | {c['nullable']} | `{default}` |")
        lines += ["", "```sql"] + [f"-- {c['name']}\n{c['definition']};" for c in table["constraints"]]
        lines += [i["definition"] + ";" for i in table["indexes"]] + ["```", ""]
    lines += ["## Enforcement and scope", "",
        "Exactly-one matching public profile is enforced through atomic account creation and current eligibility interfaces; no cross-table CHECK is claimed. "
        "Public session validity is PostgreSQL-authoritative; JWT expiry alone is insufficient. OTP/refresh/grant/recovery plaintext is absent from these columns. "
        "TOTP and temporary outbox secrets are encrypted; fixed high-entropy credentials and OTP contexts use the documented digests.", "",
        "Current read-only PostgreSQL privilege inspection denies audit UPDATE/DELETE/TRUNCATE and schema CREATE. Earlier guarded-rehearsal rolled-back writes are separate evidence. "
        "Framework Admin logs are not a replacement for the security event interface. Password reset preserves MFA material; MFA reset revokes it. "
        "CP1-01 adds accounts0005/public_auth0003, nullable unique phone and separate demo proof without adding tables. New phone accounts have no fabricated email or ownership timestamp. "
        "Old environments were not cut over. Safe expansion and legacy gates are in [CP1-01 notes](cp1-01-expansion.md) and [migration notes](phase-1-migrations.md).", ""]
    lines += ["![Actual physical relationship overview](../architecture/diagrams/phase-1-physical-overview.svg)", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    snapshot = json.loads((ROOT / "docs/verification/cp1-01/cumulative/phone-schema.json").read_text())
    (ROOT / "docs/database/phase-1-physical-erd.md").write_text(render(snapshot), encoding="utf-8")
    print("Rendered physical ERD/catalog from actual PostgreSQL snapshot; no database mutation.")

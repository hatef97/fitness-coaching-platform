"""Render the observed metadata-only PostgreSQL catalog; never connect to a DB."""
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs/verification/p2-024/current-schema-catalog.json"
OUTPUT = ROOT / "docs/database/phase-2-physical-erd.md"
PHASE1 = set("""accounts_athleteprofile accounts_coachprofile accounts_user accounts_user_groups
accounts_user_user_permissions admin_security_admintotpdevice admin_security_enrollmentgrant
admin_security_recoverycode auth_group auth_group_permissions auth_permission django_admin_log
django_content_type django_migrations django_session public_auth_otpchallenge public_auth_publicsession
security_audit_event""".split())
FRAMEWORK = set("""accounts_user_groups accounts_user_user_permissions auth_group auth_group_permissions
auth_permission django_admin_log django_content_type django_migrations django_session""".split())
SUPPORT = set("""public_auth_otpchallenge public_auth_publicsession admin_security_admintotpdevice
admin_security_enrollmentgrant admin_security_recoverycode security_audit_event engagements_commandreceipt
engagements_workitem finance_mocktransaction""".split())


def names(definition):
    return tuple(value.strip().strip('"') for value in definition.split(","))


def main():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert catalog["read_only"] == "on" and catalog["application_rows_exported"] is False
    columns = catalog["columns"]
    tables = sorted({column["table"] for column in columns})
    assert PHASE1 <= set(tables)
    constraints = catalog["constraints"]
    keys, foreign = {}, []
    for table in tables:
        keys[table] = {"p": [], "u": []}
    for constraint in constraints:
        definition, table = constraint["definition"], constraint["table"]
        if constraint["kind"] in {"p", "u"}:
            match = re.match(r"(?:PRIMARY KEY|UNIQUE(?: NULLS NOT DISTINCT)?) \(([^)]+)\)", definition)
            if match:
                keys[table][constraint["kind"]].append(names(match.group(1)))
        if constraint["kind"] == "f":
            match = re.match(r"FOREIGN KEY \(([^)]+)\) REFERENCES ([a-z_]+)\(([^)]+)\)", definition)
            assert match, "Reconcile an unfamiliar physical FK before rendering"
            foreign.append((table, names(match.group(1)), match.group(2)))
    lines = ["# Phase2 actual cumulative physical ERD and catalog", "",
        f"Observed `{catalog['observed_utc']}` on the marked isolated `{catalog['database']}` using SELECT-only catalog inspection. "
        f"Source baseline `{catalog['source_commit']}`; no application row was exported. "
        "[Metadata evidence](../verification/p2-024/current-schema-catalog.json).", "",
        f"**{len(tables)} actual physical tables; {len(columns)} columns, {len(constraints)} constraints, "
        f"{len(catalog['indexes'])} indexes and {len(catalog['triggers'])} noninternal triggers.** "
        "Phase1 supplied18; Phase2 adds14. Counts are observed engineering inventory, not an academic minimum. "
        "EXT-01/02/03 remain disclosed owner/professor qualifications; no professor acceptance is claimed.", "",
        "The ERD contains every observed column. Normalized diagram type aliases are expanded exactly in the catalog. "
        "PK/FK and unconditional single-column UK are marked; composite/partial/function indexes and SQL constraints remain authoritative below. "
        "SQL defaults/foreign-key actions are distinct from Django ORM defaults/on_delete policies in the linked models.", "",
        "## Inventory", "", "| Table | Origin | Responsibility |", "| --- | --- | --- |"]
    for table in tables:
        kind = "Framework/permission join" if table in FRAMEWORK else "Security/operational support" if table in SUPPORT else "Business domain"
        lines.append(f"| `{table}` | {'Existing Phase1' if table in PHASE1 else 'New Phase2'} | {kind} |")
    lines += ["", "## Cumulative physical ERD", "", "```mermaid", "erDiagram"]
    for table in tables:
        lines.append(f"  {table} {{")
        for column in (value for value in columns if value["table"] == table):
            field = column["name"]
            sql_type = column["type"]
            aliases = {"character varying": "varchar", "timestamp with time zone": "timestamptz",
                       "integer": "int4", "bigint": "int8", "boolean": "bool", "double precision": "float8"}
            normalized = sql_type.split("(", 1)[0]
            normalized = aliases.get(normalized, normalized).replace("[]", "_array").replace(" ", "_")
            tags = []
            if any(field in key for key in keys[table]["p"]): tags.append("PK")
            if any(owner == table and field in fields for owner, fields, _ in foreign): tags.append("FK")
            if (field,) in keys[table]["u"]: tags.append("UK")
            lines.append(f"    {normalized} {field}" + (" " + ",".join(tags) if tags else ""))
        lines.append("  }")
    for child, fields, parent in foreign:
        optional = any(value["nullable"] for value in columns if value["table"] == child and value["name"] in fields)
        unique = fields in keys[child]["u"] or fields in keys[child]["p"]
        left, right = ("o|" if optional else "||"), ("o|" if unique else "o{")
        lines.append(f'  {parent} {left}--{right} {child} : "{",".join(fields)}"')
    lines += ["```", "", "## Exact columns and SQL integrity", "",
        "Only metadata follows. No credential, ciphertext instance, assessment value, private filename or access link is included. "
        "A dash means no SQL default; application defaults are not invented. Identity sequences are stated separately. "
        "Immutable business snapshots, financial/provider/audit records and deletion-work scope also use the actual SQL triggers listed per table. "
        "Runtime ACL/ordinary authorization evidence is in [023](../verification/p2-023/README.md); "
        "DDL alone is not proof of a passed user journey or of protection from infrastructure operators.", ""]
    for table in tables:
        lines += [f"### {table}", ""]
        app = table.split("_", 1)[0]
        if table.startswith("security_audit_"): app = "security_audit"
        if table.startswith("admin_security_"): app = "admin_security"
        if table.startswith("public_auth_"): app = "public_auth"
        model = ROOT / "backend/apps" / app / "models.py"
        if model.is_file(): lines += [f"Application model authority: [{app}/models.py](../../backend/apps/{app}/models.py).", ""]
        lines += ["| Column | Exact PostgreSQL type | Nullable | SQL default / identity |", "| --- | --- | --- | --- |"]
        for column in (value for value in columns if value["table"] == table):
            default = column["default"] or ("GENERATED BY DEFAULT AS IDENTITY" if column["identity"] == "d" else
                "GENERATED ALWAYS AS IDENTITY" if column["identity"] == "a" else "—")
            lines.append(f"| `{column['name']}` | `{column['type']}` | {'Yes' if column['nullable'] else 'No'} | `{default.replace('|', '&#124;')}` |")
        lines += ["", "```sql"]
        for constraint in (value for value in constraints if value["table"] == table):
            lines.append(f"-- {constraint['name']} (validated={constraint['validated']})\n{constraint['definition']};")
        for index in (value for value in catalog["indexes"] if value["table"] == table):
            lines.append(index["definition"] + ";")
        for trigger in (value for value in catalog["triggers"] if value["table"] == table):
            lines.append(f"-- enabled={trigger['enabled']}\n{trigger['definition']};")
        lines += ["```", ""]
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Rendered actual{len(tables)}-table/{len(columns)}-column catalog; no DB connection or data write.")


if __name__ == "__main__":
    main()

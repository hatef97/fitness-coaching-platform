"""Read-only schema/role/count inspection restricted to the new synthetic demo."""
from datetime import datetime, timezone
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = r'''
import json, os
import django
django.setup()
from django.conf import settings
from django.db import connection
if (os.environ.get("FCP_ENVIRONMENT"), connection.settings_dict["NAME"], connection.settings_dict["USER"]) != ("demo", "fcp_professor_demo", "fcp_app"):
    raise RuntimeError("Read-only inspection requires the isolated synthetic professor demo.")
with connection.cursor() as cursor:
    cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")
    names=[row[0] for row in cursor.fetchall()]
    tables=[]
    for name in names:
        cursor.execute("SELECT column_name, udt_name, is_nullable, character_maximum_length FROM information_schema.columns WHERE table_schema='public' AND table_name=%s ORDER BY ordinal_position",[name])
        columns=[dict(zip(("name","postgres_type","nullable","maximum_length"),row)) for row in cursor.fetchall()]
        cursor.execute("SELECT conname, contype, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid=%s::regclass ORDER BY conname",[name])
        constraints=[dict(zip(("name","kind","definition"),row)) for row in cursor.fetchall()]
        tables.append({"table":name,"columns":columns,"constraints":constraints})
    cursor.execute("SELECT account_category,count(*) FROM accounts_user GROUP BY account_category ORDER BY account_category")
    categories=dict(cursor.fetchall())
    cursor.execute("SELECT has_schema_privilege(current_user,'public','CREATE'),has_table_privilege(current_user,'security_audit_event','UPDATE'),has_table_privilege(current_user,'security_audit_event','DELETE'),has_table_privilege(current_user,'security_audit_event','TRUNCATE')")
    forbidden=cursor.fetchone()
    assert forbidden == (False,False,False,False)
    cursor.execute("SELECT app,name FROM django_migrations ORDER BY app,name")
    migrations=cursor.fetchall()
assert settings.DEBUG is False
print(json.dumps({"database":connection.settings_dict["NAME"],"runtime_user":connection.settings_dict["USER"],"debug":settings.DEBUG,"tables":tables,"account_category_counts":categories,"runtime_forbidden_privileges":list(forbidden),"applied_migrations":migrations}))
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", default="docs/verification/p1-017/professor-schema.json")
    args = parser.parse_args()
    destination = (ROOT / args.record).resolve()
    if not destination.is_relative_to(ROOT / "docs/verification") or destination.exists():
        raise RuntimeError("A new evidence destination under docs/verification is required.")
    result = subprocess.run(["docker", "exec", "-i", "fcp-p1001-professor-demo-backend-1", "python", "-"],
                            input=PROGRAM, capture_output=True, text=True, check=True)
    observed = json.loads(result.stdout)
    reference = json.loads((ROOT / "docs/verification/p1-016/schema.json").read_text())
    expected = [{"table": table["table"], "constraints": table["constraints"],
                 "columns": [{key: column[key] for key in ("name", "postgres_type", "nullable", "maximum_length")}
                             for column in table["columns"]]} for table in reference["tables"]]
    assert observed["tables"] == expected, "Professor schema differs from delivered physical catalog"
    destination.write_text(json.dumps({"utc": datetime.now(timezone.utc).isoformat(), **observed}, indent=2))
    print(json.dumps({"physical_catalog_matches": True, "physical_tables": len(expected),
                      "category_counts": observed["account_category_counts"], "debug_false": True,
                      "runtime_ddl_audit_mutation_denied": True}))


if __name__ == "__main__":
    main()

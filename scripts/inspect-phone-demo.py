"""SELECT-only physical catalog and rights for the exact synthetic phone demo."""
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
if (os.environ.get("FCP_ENVIRONMENT"), os.environ.get("FCP_LOCAL_PROFILE"),
        connection.settings_dict["NAME"], connection.settings_dict["USER"], settings.PHONE_DEMO.enabled) != (
        "demo", "phone-demo", "fcp_phone_demo", "fcp_app", True):
    raise RuntimeError("Only the exact isolated synthetic phone demo may be inspected.")
with connection.cursor() as cursor:
    cursor.execute("SELECT current_setting('transaction_read_only'),version()")
    readonly, version = cursor.fetchone()
    assert readonly == "on"
    cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")
    names=[row[0] for row in cursor.fetchall()]
    tables=[]
    for name in names:
        cursor.execute("SELECT column_name,data_type,udt_name,is_nullable,column_default,character_maximum_length FROM information_schema.columns WHERE table_schema='public' AND table_name=%s ORDER BY ordinal_position",[name])
        columns=[dict(zip(("name","type","postgres_type","nullable","default","maximum_length"),row)) for row in cursor.fetchall()]
        cursor.execute("SELECT conname,contype,pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid=%s::regclass ORDER BY conname",[name])
        constraints=[dict(zip(("name","kind","definition"),row)) for row in cursor.fetchall()]
        cursor.execute("SELECT indexname,indexdef FROM pg_indexes WHERE schemaname='public' AND tablename=%s ORDER BY indexname",[name])
        indexes=[dict(zip(("name","definition"),row)) for row in cursor.fetchall()]
        tables.append({"table":name,"columns":columns,"constraints":constraints,"indexes":indexes})
    cursor.execute("SELECT has_schema_privilege(current_user,'public','CREATE'),has_table_privilege(current_user,'security_audit_event','UPDATE'),has_table_privilege(current_user,'security_audit_event','DELETE'),has_table_privilege(current_user,'security_audit_event','TRUNCATE')")
    forbidden=cursor.fetchone()
    assert forbidden == (False,False,False,False)
    cursor.execute("SELECT app,name,applied FROM django_migrations ORDER BY applied,app,name")
    migrations=[{"app":a,"name":n,"applied":t.isoformat()} for a,n,t in cursor.fetchall()]
    cursor.execute("SELECT account_category,count(*) FROM accounts_user GROUP BY account_category ORDER BY account_category")
    categories=dict(cursor.fetchall())
assert settings.DEBUG is False and len(tables)==18
print(json.dumps({"database":"fcp_phone_demo","runtime_user":"fcp_app","postgres_version":version,
    "read_only":True,"debug":False,"tables":tables,"migrations":migrations,
    "account_category_counts":categories,"runtime_forbidden_privileges":list(forbidden)}))
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", default="docs/verification/cp1-01/cumulative/phone-schema.json")
    args = parser.parse_args()
    destination = (ROOT / args.record).resolve()
    if not destination.is_relative_to(ROOT / "docs/verification") or destination.exists():
        raise RuntimeError("Preserve the observed catalog; choose a new reviewed version for a repeat.")
    observed = subprocess.run(["docker", "exec", "-i", "-e", "PGOPTIONS=-c default_transaction_read_only=on",
        "fcp-p1001-phone-demo-backend-1", "python", "-"], input=PROGRAM,
        capture_output=True, text=True, check=True, timeout=20)
    snapshot = json.loads(observed.stdout)
    destination.write_text(json.dumps({"utc": datetime.now(timezone.utc).isoformat(), **snapshot}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"physical_tables": len(snapshot["tables"]), "read_only": True,
        "runtime_ddl_audit_mutation_denied": True, "category_counts": snapshot["account_category_counts"]}))

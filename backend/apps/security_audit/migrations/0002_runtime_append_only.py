from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("security_audit", "0001_initial")]

    operations = [migrations.RunSQL("""
        DO $$ BEGIN
          IF EXISTS (SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
            GRANT SELECT, INSERT ON security_audit_event TO fcp_app;
            REVOKE UPDATE, DELETE, TRUNCATE ON security_audit_event FROM fcp_app;
          END IF;
        END $$;
    """, reverse_sql=migrations.RunSQL.noop)]

from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("security_audit", "0004_phase2_business_append_only")]
    operations = [migrations.RunSQL("""
        CREATE OR REPLACE FUNCTION fcp_phase2_audit_guard() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF TG_OP <> 'INSERT' AND OLD.action LIKE 'P2\\_%' ESCAPE '\\' THEN
            RAISE EXCEPTION 'Phase2 business audit is append-only' USING ERRCODE='23514';
          END IF;
          IF TG_OP = 'INSERT' AND NEW.action LIKE 'P2\\_%' ESCAPE '\\' THEN
            IF jsonb_typeof(NEW.metadata) <> 'object'
               OR NEW.metadata - ARRAY['revision','state','reason_code','section_id','file_id','old_limit','new_limit'] <> '{}'::jsonb
               OR NEW.resource_reference IS NULL
               OR ((NEW.metadata ? 'old_limit' OR NEW.metadata ? 'new_limit') AND
                   (NEW.action <> 'P2_CAPACITY_CHANGED' OR
                    NOT (NEW.metadata->>'old_limit' ~ '^[0-9]{1,10}$') OR
                    NOT (NEW.metadata->>'new_limit' ~ '^[0-9]{1,10}$'))) THEN
              RAISE EXCEPTION 'Invalid business audit metadata' USING ERRCODE='23514';
            END IF;
          END IF;
          IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
          RETURN NEW;
        END $$;
    """, reverse_sql=migrations.RunSQL.noop)]

from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("security_audit", "0003_event_actor_user_event_metadata_event_resource_kind_and_more")]
    operations = [migrations.RunSQL("""
        CREATE FUNCTION fcp_phase2_audit_guard() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF TG_OP <> 'INSERT' AND OLD.action LIKE 'P2\\_%' ESCAPE '\\' THEN
            RAISE EXCEPTION 'Phase2 business audit is append-only' USING ERRCODE='23514';
          END IF;
          IF TG_OP = 'INSERT' AND NEW.action LIKE 'P2\\_%' ESCAPE '\\' THEN
            IF jsonb_typeof(NEW.metadata) <> 'object'
               OR NEW.metadata - ARRAY['revision','state','reason_code','section_id','file_id'] <> '{}'::jsonb
               OR NEW.resource_reference IS NULL THEN
              RAISE EXCEPTION 'Invalid business audit metadata' USING ERRCODE='23514';
            END IF;
          END IF;
          IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
          RETURN NEW;
        END $$;
        CREATE TRIGGER phase2_business_audit_guard BEFORE INSERT OR UPDATE OR DELETE
          ON security_audit_event FOR EACH ROW EXECUTE FUNCTION fcp_phase2_audit_guard();
    """, reverse_sql=migrations.RunSQL.noop)]

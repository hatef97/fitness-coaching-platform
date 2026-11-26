from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("engagements", "0001_initial")]
    operations = [migrations.RunSQL("""
        CREATE FUNCTION fcp_phase2_receipt_guard() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF NOT pg_try_advisory_xact_lock(21472,2) THEN
            RAISE EXCEPTION 'Phase2 gate busy; retry ordered command' USING ERRCODE='40001';
          END IF;
          IF TG_OP = 'DELETE' THEN
            RAISE EXCEPTION 'Command receipts cannot be deleted' USING ERRCODE='23514';
          END IF;
          IF TG_OP = 'UPDATE' AND (
              (to_jsonb(NEW) - 'request_hmac' - 'actor_user_id') IS DISTINCT FROM
              (to_jsonb(OLD) - 'request_hmac' - 'actor_user_id')
              OR (NEW.request_hmac IS DISTINCT FROM OLD.request_hmac AND NEW.request_hmac IS NOT NULL)
              OR (NEW.actor_user_id IS DISTINCT FROM OLD.actor_user_id AND NEW.actor_user_id IS NOT NULL)) THEN
            RAISE EXCEPTION 'Command receipt identity is immutable' USING ERRCODE='23514';
          END IF;
          RETURN NEW;
        END $$;
        CREATE TRIGGER phase2_receipt_guard BEFORE INSERT OR UPDATE OR DELETE
          ON engagements_commandreceipt FOR EACH ROW EXECUTE FUNCTION fcp_phase2_receipt_guard();
        DO $$ BEGIN
          IF EXISTS (SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
            REVOKE UPDATE,DELETE,TRUNCATE ON engagements_commandreceipt FROM fcp_app;
            GRANT UPDATE(request_hmac) ON engagements_commandreceipt TO fcp_app;
          END IF;
        END $$;
    """, reverse_sql=migrations.RunSQL.noop)]

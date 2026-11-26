from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("engagements", "0004_state_capacity_guards")]
    operations = [migrations.RunSQL("""
      CREATE FUNCTION fcp_engagement_history_guard() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered engagement command' USING ERRCODE='40001';
        END IF;
        IF (OLD.accepted_at IS NULL AND NEW.accepted_at IS NOT NULL AND
                NOT (OLD.state='REQUESTED' AND NEW.state='ACCEPTED'))
           OR (OLD.activated_at IS NULL AND NEW.activated_at IS NOT NULL AND
                NOT (OLD.state='ACCEPTED' AND NEW.state='ACTIVE'))
           OR (NEW.closed_at IS NOT NULL AND (NEW.closed_at<NEW.accepted_at OR NEW.closed_at<NEW.activated_at)) THEN
          RAISE EXCEPTION 'Lifecycle history cannot be fabricated' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER engagement_history_guard BEFORE UPDATE ON engagements_engagement
        FOR EACH ROW EXECUTE FUNCTION fcp_engagement_history_guard();
    """, reverse_sql=migrations.RunSQL.noop)]

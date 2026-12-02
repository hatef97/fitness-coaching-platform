from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('finance','0011_paymentattempt_mock_scenario')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_mock_choice_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered Mock selection' USING ERRCODE='40001';
        END IF;
        IF NEW.mock_scenario IS NOT NULL AND NEW.mock_scenario NOT IN ('SUCCESS','FAILURE','CANCEL','PENDING') THEN
          RAISE EXCEPTION 'Invalid Mock scenario' USING ERRCODE='23514';
        END IF;
        IF TG_OP='INSERT' THEN
          IF NEW.mock_scenario IS NOT NULL THEN
            RAISE EXCEPTION 'Attempt starts before Mock selection' USING ERRCODE='23514';
          END IF;
        ELSIF NEW.mock_scenario IS DISTINCT FROM OLD.mock_scenario AND
            (OLD.mock_scenario IS NOT NULL OR OLD.status<>'CREATED' OR NEW.status<>'CREATED') THEN
          RAISE EXCEPTION 'Committed Mock selection cannot be rebound' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_mock_choice_guard() FROM PUBLIC;
      CREATE TRIGGER attempt_mock_choice_guard BEFORE INSERT OR UPDATE ON finance_paymentattempt
        FOR EACH ROW EXECUTE FUNCTION fcp_mock_choice_guard();
    """,reverse_sql=migrations.RunSQL.noop)]

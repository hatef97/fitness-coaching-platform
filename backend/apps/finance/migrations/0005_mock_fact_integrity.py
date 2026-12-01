from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('finance','0004_mocktransaction')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_mock_fact_guard() RETURNS trigger
        LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      DECLARE desired text; parent public.finance_mocktransaction%ROWTYPE; observed timestamptz;
      BEGIN
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Mock history is retained' USING ERRCODE='23514';
        END IF;
        observed:=clock_timestamp();
        IF TG_OP='UPDATE' THEN
          IF (to_jsonb(NEW)-'status'-'confirmed_at'-'updated_at') IS DISTINCT FROM
              (to_jsonb(OLD)-'status'-'confirmed_at'-'updated_at')
             OR OLD.status<>'PENDING' OR NEW.status<>'SUCCESS' OR OLD.scenario<>'PENDING'
             OR OLD.resolve_after IS NULL OR observed<OLD.resolve_after
             OR NEW.confirmed_at IS NULL OR NEW.confirmed_at<OLD.created_at OR NEW.confirmed_at>observed THEN
            RAISE EXCEPTION 'Immutable Mock identity or terminal outcome' USING ERRCODE='23514';
          END IF;
        ELSE
          desired:=CASE NEW.scenario WHEN 'SUCCESS' THEN 'SUCCESS' WHEN 'FAILURE' THEN 'FAILED'
            WHEN 'CANCEL' THEN 'CANCELLED' WHEN 'PENDING' THEN 'PENDING' END;
          IF desired IS NULL OR NEW.status IS DISTINCT FROM desired
             OR (NEW.scenario='PENDING') IS DISTINCT FROM (NEW.resolve_after IS NOT NULL)
             OR NEW.confirmed_at>observed THEN
            RAISE EXCEPTION 'Invalid Mock scenario outcome' USING ERRCODE='23514';
          END IF;
          IF NEW.kind='REFUND' THEN
            SELECT * INTO parent FROM public.finance_mocktransaction WHERE id=NEW.parent_charge_id FOR UPDATE;
            IF NOT FOUND OR parent.kind<>'CHARGE' OR parent.status<>'SUCCESS'
               OR NEW.invoice_reference IS DISTINCT FROM parent.invoice_reference
               OR NEW.amount_irr IS DISTINCT FROM parent.amount_irr OR NEW.currency IS DISTINCT FROM parent.currency THEN
              RAISE EXCEPTION 'Mock refund must match its actual confirmed charge' USING ERRCODE='23514';
            END IF;
          END IF;
        END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_mock_fact_guard() FROM PUBLIC;
      CREATE TRIGGER mock_fact_guard BEFORE INSERT OR UPDATE OR DELETE ON finance_mocktransaction
        FOR EACH ROW EXECUTE FUNCTION fcp_mock_fact_guard();
      DO $$ BEGIN
        IF EXISTS(SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
          REVOKE DELETE,TRUNCATE ON finance_mocktransaction FROM fcp_app;
        END IF;
      END $$;
    """,reverse_sql=migrations.RunSQL.noop)]

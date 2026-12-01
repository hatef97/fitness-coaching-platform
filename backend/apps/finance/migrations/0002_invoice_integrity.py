from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('finance','0001_initial')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_invoice_guard() RETURNS trigger
        LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered invoice command' USING ERRCODE='40001';
        END IF;
        IF TG_OP<>'INSERT' THEN
          RAISE EXCEPTION 'Invoice commercial history is immutable' USING ERRCODE='23514';
        END IF;
        IF NOT EXISTS(SELECT FROM public.engagements_engagement WHERE id=NEW.engagement_id
            AND state='ACCEPTED' AND price_irr=NEW.amount_irr) THEN
          RAISE EXCEPTION 'Invoice must match accepted contract' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_invoice_guard() FROM PUBLIC;
      CREATE TRIGGER invoice_guard BEFORE INSERT OR UPDATE OR DELETE ON finance_invoice
        FOR EACH ROW EXECUTE FUNCTION fcp_invoice_guard();
      DO $$ BEGIN
        IF EXISTS(SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
          REVOKE UPDATE,DELETE,TRUNCATE ON finance_invoice FROM fcp_app;
        END IF;
      END $$;
    """,reverse_sql=migrations.RunSQL.noop)]

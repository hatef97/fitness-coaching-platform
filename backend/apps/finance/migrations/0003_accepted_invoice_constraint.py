from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('finance','0002_invoice_integrity')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_accepted_invoice_guard() RETURNS trigger
        LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      BEGIN
        IF NEW.accepted_at IS NOT NULL AND NOT EXISTS(
            SELECT FROM public.finance_invoice WHERE engagement_id=NEW.id AND amount_irr=NEW.price_irr AND currency='IRR') THEN
          RAISE EXCEPTION 'Accepted contract requires its matching invoice' USING ERRCODE='23514';
        END IF;
        RETURN NULL;
      END $$;
      REVOKE ALL ON FUNCTION fcp_accepted_invoice_guard() FROM PUBLIC;
      CREATE CONSTRAINT TRIGGER accepted_invoice_guard AFTER INSERT OR UPDATE ON engagements_engagement
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_accepted_invoice_guard();
    """,reverse_sql=migrations.RunSQL.noop)]

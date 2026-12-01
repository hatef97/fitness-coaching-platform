from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('coaching','0003_package_identity_guard'),
        ('assessments','0003_unpaid_eligibility_closure'),('finance','0003_accepted_invoice_constraint')]
    operations=[migrations.RunSQL("""
      CREATE OR REPLACE FUNCTION fcp_offering_capacity_guard() RETURNS trigger
        LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered offering command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='INSERT' AND NEW.occupied_count<>0 THEN
          RAISE EXCEPTION 'Initial occupancy must be zero' USING ERRCODE='23514';
        END IF;
        -- Depth2: engagement transition. Depth3: eligibility trigger ->
        -- engagement transition. Runtime still has NO counter-column grant;
        -- only the revoked-execution SECURITY DEFINER engagement trigger writes it.
        IF TG_OP='UPDATE' AND (NEW.id IS DISTINCT FROM OLD.id OR NEW.coach_profile_id IS DISTINCT FROM OLD.coach_profile_id
            OR (NEW.occupied_count IS DISTINCT FROM OLD.occupied_count AND pg_trigger_depth() NOT IN (2,3))) THEN
          RAISE EXCEPTION 'Offering identity/counter cannot be assigned' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
    """,reverse_sql=migrations.RunSQL.noop)]

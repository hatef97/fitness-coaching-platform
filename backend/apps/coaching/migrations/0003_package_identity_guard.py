from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("coaching", "0002_servicepackage")]
    operations = [migrations.RunSQL("""
        CREATE FUNCTION fcp_package_identity_guard() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF NOT pg_try_advisory_xact_lock(21472,2) THEN
            RAISE EXCEPTION 'Phase2 gate busy; retry ordered package command' USING ERRCODE='40001';
          END IF;
          IF NEW.id IS DISTINCT FROM OLD.id OR NEW.offering_id IS DISTINCT FROM OLD.offering_id THEN
            RAISE EXCEPTION 'Package identity and ownership are immutable' USING ERRCODE='23514';
          END IF;
          RETURN NEW;
        END $$;
        CREATE TRIGGER package_identity_guard BEFORE UPDATE ON coaching_servicepackage
          FOR EACH ROW EXECUTE FUNCTION fcp_package_identity_guard();
    """, reverse_sql=migrations.RunSQL.noop)]

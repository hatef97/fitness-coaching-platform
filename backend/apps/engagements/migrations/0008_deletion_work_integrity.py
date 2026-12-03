from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('engagements','0007_readonly_operational_projection'),('assessments','0007_attachment_integrity')]
    operations=[migrations.RunSQL("""
      -- Preserve legacy metadata without inventing a precise missing timestamp.
      -- An earlier known request time is a conservative expiry lower bound;
      -- copying a backup must never turn uncertainty into a later deadline.
      UPDATE engagements_workitem w SET scope=w.scope || jsonb_build_object(
        'effective_deletion_at',CASE WHEN NOT (w.scope ? 'field_code') AND s.deletion_effective_at IS NOT NULL
          THEN s.deletion_effective_at ELSE e.requested_at END,
        'time_basis',CASE WHEN NOT (w.scope ? 'field_code') AND s.deletion_effective_at IS NOT NULL
          THEN 'EXACT' ELSE 'CONSERVATIVE_LOWER_BOUND' END)
      FROM assessments_assessmentsection s JOIN engagements_engagement e ON e.id=s.engagement_id
      WHERE w.kind='DELETE_SCOPE' AND w.resource_type='assessment_section' AND w.resource_id=s.id
        AND NOT (w.scope ? 'effective_deletion_at');
      UPDATE engagements_workitem w SET scope=w.scope || jsonb_build_object(
        'effective_deletion_at',COALESCE(a.deleted_at,e.requested_at),
        'time_basis',CASE WHEN a.deleted_at IS NOT NULL THEN 'EXACT' ELSE 'CONSERVATIVE_LOWER_BOUND' END)
      FROM assessments_attachment a JOIN assessments_assessmentsection s ON s.id=a.section_id
        JOIN engagements_engagement e ON e.id=s.engagement_id
      WHERE w.kind='DELETE_SCOPE' AND w.resource_type='attachment' AND w.resource_id=a.id
        AND NOT (w.scope ? 'effective_deletion_at');
      UPDATE engagements_workitem SET scope=jsonb_set(scope,'{effective_deletion_at}',
        to_jsonb(to_char((scope->>'effective_deletion_at')::timestamptz AT TIME ZONE 'UTC',
          'YYYY-MM-DD"T"HH24:MI:SS.US') || '+00:00'))
        WHERE kind='DELETE_SCOPE' AND scope ? 'effective_deletion_at';

      CREATE FUNCTION fcp_deletion_work_guard() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF TG_OP='DELETE' THEN
          IF OLD.kind='DELETE_SCOPE' THEN
            RAISE EXCEPTION 'Retain deletion history' USING ERRCODE='23514';
          END IF;
          RETURN OLD;
        END IF;
        IF TG_OP='UPDATE' AND (OLD.kind='DELETE_SCOPE' OR NEW.kind='DELETE_SCOPE') AND
            ROW(NEW.id,NEW.kind,NEW.dedupe_key,NEW.resource_type,NEW.resource_id,NEW.scope,NEW.created_at)
            IS DISTINCT FROM ROW(OLD.id,OLD.kind,OLD.dedupe_key,OLD.resource_type,OLD.resource_id,OLD.scope,OLD.created_at) THEN
          RAISE EXCEPTION 'Deletion identity and effective time immutable' USING ERRCODE='23514';
        END IF;
        IF NEW.kind='DELETE_SCOPE' AND NEW.resource_type IN ('attachment','assessment_section') THEN
          IF jsonb_typeof(NEW.scope->'effective_deletion_at') IS DISTINCT FROM 'string'
             OR COALESCE(NEW.scope->>'time_basis','') NOT IN ('EXACT','CONSERVATIVE_LOWER_BOUND')
             OR NOT (NEW.scope->>'effective_deletion_at' ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\\.[0-9]{1,6})?(Z|[+-][0-9]{2}:[0-9]{2})$') THEN
            RAISE EXCEPTION 'Deletion effective time required' USING ERRCODE='23514';
          END IF;
          BEGIN
            PERFORM (NEW.scope->>'effective_deletion_at')::timestamptz;
          EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN
            RAISE EXCEPTION 'Invalid deletion effective time' USING ERRCODE='23514';
          END;
        END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_deletion_work_guard() FROM PUBLIC;
      CREATE TRIGGER deletion_work_guard BEFORE INSERT OR UPDATE OR DELETE ON engagements_workitem
        FOR EACH ROW EXECUTE FUNCTION fcp_deletion_work_guard();
      DO $$ BEGIN
        IF EXISTS(SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
          REVOKE DELETE,TRUNCATE ON engagements_workitem FROM fcp_app;
        END IF;
      END $$;
    """,reverse_sql=migrations.RunSQL.noop)]

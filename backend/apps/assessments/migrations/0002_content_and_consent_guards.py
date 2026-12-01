from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('assessments','0001_initial')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_assessment_envelope_valid(value jsonb) RETURNS boolean
        LANGUAGE sql IMMUTABLE AS $$ SELECT value IS NULL OR (
          jsonb_typeof(value)='object' AND value-'alg'-'kid'-'nonce'-'ciphertext'-'schema_version'='{}'::jsonb
          AND value->>'alg'='A256GCM' AND value->>'kid'='data-v1' AND value->'schema_version'='1'::jsonb
          AND jsonb_typeof(value->'nonce')='string' AND jsonb_typeof(value->'ciphertext')='string'
          AND length(value->>'ciphertext')<=21867
          AND value->>'nonce' ~ '^[A-Za-z0-9_-]{16}$' AND value->>'ciphertext' ~ '^[A-Za-z0-9_-]+$'
          AND value ?& ARRAY['alg','kid','nonce','ciphertext','schema_version']) $$;
      ALTER TABLE assessments_assessmentsection ADD CONSTRAINT assessment_encrypted_envelopes
        CHECK (fcp_assessment_envelope_valid(draft_payload) IS TRUE AND fcp_assessment_envelope_valid(shared_payload) IS TRUE);
      CREATE FUNCTION fcp_assessment_section_guard() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered assessment command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='DELETE' THEN RAISE EXCEPTION 'Retain opaque assessment identity' USING ERRCODE='23514'; END IF;
        IF TG_OP='UPDATE' THEN
          IF ROW(NEW.id,NEW.engagement_id,NEW.kind,NEW.schema_version) IS DISTINCT FROM ROW(OLD.id,OLD.engagement_id,OLD.kind,OLD.schema_version)
             OR NEW.shared_revision<OLD.shared_revision OR NEW.draft_revision<OLD.draft_revision OR NEW.access_epoch<OLD.access_epoch
             OR (OLD.deletion_effective_at IS NOT NULL AND NEW.deletion_effective_at IS DISTINCT FROM OLD.deletion_effective_at)
             OR (NEW.shared_payload IS DISTINCT FROM OLD.shared_payload AND NEW.shared_payload IS NOT NULL AND NEW.shared_revision<=OLD.shared_revision) THEN
            RAISE EXCEPTION 'Invalid assessment history' USING ERRCODE='23514';
          END IF;
          IF OLD.kind='INITIAL' AND NEW.shared_payload IS DISTINCT FROM OLD.shared_payload AND NEW.shared_payload IS NOT NULL
             AND EXISTS(SELECT FROM engagements_engagement WHERE id=OLD.engagement_id AND activated_at IS NULL) THEN
            RAISE EXCEPTION 'Initial review fixed before activation' USING ERRCODE='23514';
          END IF;
        END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER assessment_section_guard BEFORE INSERT OR UPDATE OR DELETE ON assessments_assessmentsection
        FOR EACH ROW EXECUTE FUNCTION fcp_assessment_section_guard();
      CREATE FUNCTION fcp_consent_guard() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered consent command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='DELETE' THEN RAISE EXCEPTION 'Retain non-medical consent evidence' USING ERRCODE='23514'; END IF;
        IF TG_OP='UPDATE' AND ((to_jsonb(NEW)-'revoked_at'-'revocation_reason') IS DISTINCT FROM (to_jsonb(OLD)-'revoked_at'-'revocation_reason')
            OR (OLD.revoked_at IS NOT NULL AND ROW(NEW.revoked_at,NEW.revocation_reason) IS DISTINCT FROM ROW(OLD.revoked_at,OLD.revocation_reason))) THEN
          RAISE EXCEPTION 'Consent identity and revocation immutable' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER consent_guard BEFORE INSERT OR UPDATE OR DELETE ON assessments_consentgrant
        FOR EACH ROW EXECUTE FUNCTION fcp_consent_guard();
      CREATE FUNCTION fcp_consent_association_guard() RETURNS trigger LANGUAGE plpgsql AS $$
      DECLARE invalid boolean; section_uuid uuid;
      BEGIN
        IF TG_TABLE_NAME='assessments_assessmentsection' THEN section_uuid:=NEW.id;
        ELSE section_uuid:=NEW.section_id; END IF;
        SELECT EXISTS(SELECT FROM assessments_consentgrant g JOIN assessments_assessmentsection s ON s.id=g.section_id
            JOIN engagements_engagement e ON e.id=s.engagement_id
          WHERE g.section_id=section_uuid
            AND (g.recipient_offering_id<>e.offering_id OR
              g.purpose<>CASE s.kind WHEN 'INITIAL' THEN 'INITIAL_REVIEW_THROUGH_ACTIVE' ELSE 'ACTIVE_COACHING' END OR
              (g.revoked_at IS NULL AND (g.shared_revision<>s.shared_revision OR s.shared_payload IS NULL OR s.deletion_effective_at IS NOT NULL)))) INTO invalid;
        IF invalid THEN RAISE EXCEPTION 'Consent recipient/revision mismatch' USING ERRCODE='23514'; END IF;
        RETURN NULL;
      END $$;
      CREATE CONSTRAINT TRIGGER consent_association_guard AFTER INSERT OR UPDATE ON assessments_consentgrant
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_consent_association_guard();
      CREATE CONSTRAINT TRIGGER section_consent_association_guard AFTER INSERT OR UPDATE ON assessments_assessmentsection
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_consent_association_guard();
    """,reverse_sql=migrations.RunSQL.noop)]

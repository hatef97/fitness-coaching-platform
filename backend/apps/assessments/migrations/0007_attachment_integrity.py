from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('assessments','0006_private_attachments')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_attachment_guard() RETURNS trigger LANGUAGE plpgsql AS $$
      DECLARE selected_section assessments_assessmentsection; engagement_uuid uuid;
        retained_count bigint; retained_bytes bigint;
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered attachment command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='DELETE' THEN RAISE EXCEPTION 'Retain opaque attachment deletion metadata' USING ERRCODE='23514'; END IF;
        SELECT * INTO selected_section FROM assessments_assessmentsection WHERE id=NEW.section_id;
        IF selected_section.kind IS DISTINCT FROM 'SENSITIVE' THEN
          RAISE EXCEPTION 'Attachment requires sensitive section' USING ERRCODE='23514';
        END IF;
        engagement_uuid:=selected_section.engagement_id;
        IF TG_OP='UPDATE' THEN
          IF ROW(NEW.id,NEW.section_id,NEW.content_revision,NEW.object_key,NEW.object_generation,NEW.media_type,NEW.created_at)
              IS DISTINCT FROM ROW(OLD.id,OLD.section_id,OLD.content_revision,OLD.object_key,OLD.object_generation,OLD.media_type,OLD.created_at)
              OR NEW.access_epoch<OLD.access_epoch THEN
            RAISE EXCEPTION 'Attachment identity is immutable' USING ERRCODE='23514';
          END IF;
          IF OLD.state='DELETED' AND (to_jsonb(NEW)-'updated_at') IS DISTINCT FROM (to_jsonb(OLD)-'updated_at') THEN
            RAISE EXCEPTION 'Deleted attachment is terminal' USING ERRCODE='23514';
          END IF;
          IF NEW.state<>'DELETED' AND ROW(NEW.plaintext_bytes,NEW.reserved_bytes,NEW.encryption_kid,NEW.nonce,NEW.ciphertext_sha256,NEW.upload_digest)
              IS DISTINCT FROM ROW(OLD.plaintext_bytes,OLD.reserved_bytes,OLD.encryption_kid,OLD.nonce,OLD.ciphertext_sha256,OLD.upload_digest) THEN
            RAISE EXCEPTION 'Processed attachment budget and ciphertext identity are immutable' USING ERRCODE='23514';
          END IF;
          IF OLD.deleted_at IS NOT NULL AND NEW.deleted_at IS DISTINCT FROM OLD.deleted_at THEN
            RAISE EXCEPTION 'Effective deletion cannot be erased or postponed' USING ERRCODE='23514';
          END IF;
        END IF;
        IF NEW.object_key !~ ('^[A-Za-z0-9_-]{1,80}/'||engagement_uuid::text||'/'||NEW.id::text||'$') THEN
          RAISE EXCEPTION 'Attachment namespace association invalid' USING ERRCODE='23514';
        END IF;
        IF NEW.state<>'DELETED' THEN
          SELECT count(*),coalesce(sum(a.reserved_bytes),0) INTO retained_count,retained_bytes
            FROM assessments_attachment a JOIN assessments_assessmentsection s ON s.id=a.section_id
            WHERE s.engagement_id=engagement_uuid AND a.state<>'DELETED' AND a.id<>NEW.id;
          IF retained_count+1>10 OR retained_bytes+NEW.reserved_bytes>52428800 THEN
            RAISE EXCEPTION 'Retained attachment quota exceeded' USING ERRCODE='23514';
          END IF;
        END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER attachment_integrity BEFORE INSERT OR UPDATE OR DELETE ON assessments_attachment
        FOR EACH ROW EXECUTE FUNCTION fcp_attachment_guard();
      DO $$ BEGIN
        IF EXISTS(SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
          REVOKE DELETE,TRUNCATE ON assessments_attachment FROM fcp_app;
        END IF;
      END $$;
    """,reverse_sql=migrations.RunSQL.noop)]

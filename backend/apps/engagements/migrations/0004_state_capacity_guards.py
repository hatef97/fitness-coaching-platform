from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("engagements", "0003_engagement"), ("coaching", "0003_package_identity_guard")]
    operations = [migrations.RunSQL("""
      CREATE FUNCTION fcp_offering_capacity_guard() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered offering command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='INSERT' AND NEW.occupied_count<>0 THEN
          RAISE EXCEPTION 'Initial occupancy must be zero' USING ERRCODE='23514';
        END IF;
        IF TG_OP='UPDATE' AND (NEW.id IS DISTINCT FROM OLD.id OR NEW.coach_profile_id IS DISTINCT FROM OLD.coach_profile_id
            OR (NEW.occupied_count IS DISTINCT FROM OLD.occupied_count AND pg_trigger_depth()<>2)) THEN
          RAISE EXCEPTION 'Offering identity/counter cannot be assigned' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER offering_capacity_guard BEFORE INSERT OR UPDATE ON coaching_coachoffering
        FOR EACH ROW EXECUTE FUNCTION fcp_offering_capacity_guard();

      CREATE FUNCTION fcp_engagement_guard() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
      DECLARE delta integer; cutoff timestamptz; observed timestamptz;
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered engagement command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Engagement history is retained' USING ERRCODE='23514';
        END IF;
        PERFORM 1 FROM public.coaching_coachoffering WHERE id=NEW.offering_id FOR UPDATE;
        observed := clock_timestamp();
        IF NEW.response_due_at IS DISTINCT FROM NEW.requested_at+interval '72 hours'
           OR NEW.payment_due_at IS DISTINCT FROM NEW.accepted_at+interval '48 hours'
           OR NEW.ends_at IS DISTINCT FROM NEW.activated_at+NEW.duration_days*interval '24 hours'
           OR (NEW.accepted_at IS NOT NULL AND NEW.accepted_at<NEW.requested_at)
           OR (NEW.activated_at IS NOT NULL AND (NEW.accepted_at IS NULL OR NEW.activated_at<NEW.accepted_at))
           OR (NEW.state IN ('REQUESTED','REJECTED','RESPONSE_EXPIRED') AND NEW.accepted_at IS NOT NULL)
           OR (NEW.state IN ('ACCEPTED','PAYMENT_EXPIRED','ACTIVE','UNFULFILLED') AND NEW.accepted_at IS NULL)
           OR (NEW.state IN ('ACTIVE','UNFULFILLED') AND NEW.activated_at IS NULL)
           OR (NEW.state NOT IN ('ACTIVE','UNFULFILLED','CANCELLED') AND NEW.activated_at IS NOT NULL)
           OR (NEW.closed_at IS NOT NULL AND (NEW.closed_at<NEW.requested_at OR NEW.closed_at>observed)) THEN
          RAISE EXCEPTION 'Inconsistent engagement time' USING ERRCODE='23514';
        END IF;
        IF TG_OP='INSERT' THEN
          IF NEW.state<>'REQUESTED' OR NEW.version<>0 OR NEW.access_epoch<>0
             OR NEW.requested_at>observed OR NEW.response_due_at<=observed THEN
            RAISE EXCEPTION 'Engagement starts as current request' USING ERRCODE='23514';
          END IF;
        ELSE
          IF ROW(NEW.id,NEW.athlete_profile_id,NEW.offering_id,NEW.package_id,NEW.service_type,
              NEW.commercial_snapshot,NEW.price_irr,NEW.duration_days,NEW.revision_count,NEW.requested_at,NEW.response_due_at,NEW.created_at)
             IS DISTINCT FROM ROW(OLD.id,OLD.athlete_profile_id,OLD.offering_id,OLD.package_id,OLD.service_type,
              OLD.commercial_snapshot,OLD.price_irr,OLD.duration_days,OLD.revision_count,OLD.requested_at,OLD.response_due_at,OLD.created_at)
             OR (OLD.accepted_at IS NOT NULL AND ROW(NEW.accepted_at,NEW.payment_due_at) IS DISTINCT FROM ROW(OLD.accepted_at,OLD.payment_due_at))
             OR (OLD.activated_at IS NOT NULL AND ROW(NEW.activated_at,NEW.ends_at) IS DISTINCT FROM ROW(OLD.activated_at,OLD.ends_at))
             OR (OLD.closed_at IS NOT NULL AND ROW(NEW.state,NEW.closed_at,NEW.closure_reason) IS DISTINCT FROM ROW(OLD.state,OLD.closed_at,OLD.closure_reason))
             OR NEW.access_epoch<OLD.access_epoch OR NEW.version<OLD.version THEN
            RAISE EXCEPTION 'Immutable engagement history' USING ERRCODE='23514';
          END IF;
          IF NEW.state<>OLD.state THEN
            IF NOT ((OLD.state='REQUESTED' AND NEW.state IN ('ACCEPTED','REJECTED','RESPONSE_EXPIRED','CANCELLED'))
                 OR (OLD.state='ACCEPTED' AND NEW.state IN ('ACTIVE','PAYMENT_EXPIRED','CANCELLED'))
                 OR (OLD.state='ACTIVE' AND NEW.state IN ('CANCELLED','UNFULFILLED')))
                 OR NEW.version<>OLD.version+1 THEN
              RAISE EXCEPTION 'Invalid engagement transition' USING ERRCODE='23514';
            END IF;
            cutoff := CASE OLD.state WHEN 'REQUESTED' THEN OLD.response_due_at
                WHEN 'ACCEPTED' THEN OLD.payment_due_at WHEN 'ACTIVE' THEN OLD.ends_at END;
            IF NEW.state IN ('RESPONSE_EXPIRED','PAYMENT_EXPIRED','UNFULFILLED') THEN
              IF observed<cutoff OR NEW.closed_at IS DISTINCT FROM cutoff OR
                 NEW.closure_reason IS DISTINCT FROM (CASE NEW.state WHEN 'RESPONSE_EXPIRED' THEN 'RESPONSE_DEADLINE'
                   WHEN 'PAYMENT_EXPIRED' THEN 'PAYMENT_DEADLINE' ELSE 'TERM_UNFULFILLED' END) THEN
                RAISE EXCEPTION 'Invalid expiration' USING ERRCODE='23514';
              END IF;
            ELSIF observed>=cutoff THEN
              RAISE EXCEPTION 'Deadline reached; materialize expiration' USING ERRCODE='23514';
            END IF;
            IF (NEW.state='ACCEPTED' AND (NEW.accepted_at IS NULL OR NEW.accepted_at>=cutoff OR NEW.accepted_at>observed))
               OR (NEW.state='ACTIVE' AND (NEW.activated_at IS NULL OR NEW.activated_at>=cutoff OR NEW.activated_at>observed))
               OR (NEW.state='REJECTED' AND NEW.closure_reason<>'COACH_REJECTION')
               OR (NEW.state='CANCELLED' AND NEW.closure_reason NOT IN ('ATHLETE_WITHDRAWAL','PARTY_CANCELLATION',
                   'ESSENTIAL_CONSENT_WITHDRAWN','ATHLETE_INACTIVE','COACH_INACTIVE','COACH_ELIGIBILITY_REVOKED','UNDERAGE_DISCOVERED')) THEN
              RAISE EXCEPTION 'Invalid transition outcome' USING ERRCODE='23514';
            END IF;
            IF NEW.closed_at IS NOT NULL THEN NEW.access_epoch := OLD.access_epoch+1; END IF;
          ELSIF ROW(NEW.accepted_at,NEW.payment_due_at,NEW.activated_at,NEW.ends_at,NEW.closed_at,NEW.closure_reason)
             IS DISTINCT FROM ROW(OLD.accepted_at,OLD.payment_due_at,OLD.activated_at,OLD.ends_at,OLD.closed_at,OLD.closure_reason) THEN
            RAISE EXCEPTION 'Transition required for lifecycle times' USING ERRCODE='23514';
          END IF;
          delta := (CASE WHEN NEW.state IN ('ACCEPTED','ACTIVE') THEN 1 ELSE 0 END)
                 -(CASE WHEN OLD.state IN ('ACCEPTED','ACTIVE') THEN 1 ELSE 0 END);
          IF delta<>0 THEN
            UPDATE public.coaching_coachoffering SET occupied_count=occupied_count+delta WHERE id=NEW.offering_id;
          END IF;
        END IF;
        NEW.updated_at := observed;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_engagement_guard() FROM PUBLIC;
      CREATE TRIGGER engagement_guard BEFORE INSERT OR UPDATE OR DELETE ON engagements_engagement
        FOR EACH ROW EXECUTE FUNCTION fcp_engagement_guard();

      CREATE FUNCTION fcp_engagement_package_guard() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF NOT EXISTS (SELECT FROM public.coaching_servicepackage p JOIN public.coaching_coachoffering o ON o.id=p.offering_id
          WHERE p.id=NEW.package_id AND p.offering_id=NEW.offering_id AND p.service_type=NEW.service_type
            AND p.price_irr=NEW.price_irr AND p.duration_days=NEW.duration_days AND p.revision_count=NEW.revision_count
            AND NEW.commercial_snapshot=jsonb_build_object('title',p.title,'description',p.description,
                'collaboration_conditions',o.collaboration_conditions,'package_revision',p.revision)) THEN
          RAISE EXCEPTION 'Selected commercial association mismatch' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      CREATE CONSTRAINT TRIGGER engagement_package_guard AFTER INSERT ON engagements_engagement
        DEFERRABLE INITIALLY IMMEDIATE FOR EACH ROW EXECUTE FUNCTION fcp_engagement_package_guard();
      DO $$ BEGIN
        IF EXISTS (SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
          REVOKE UPDATE ON coaching_coachoffering FROM fcp_app;
          GRANT UPDATE(introduction,specialties,collaboration_conditions,eligibility,provenance_code,
            provisioned_by,provisioned_at,capacity_limit,revision,updated_at) ON coaching_coachoffering TO fcp_app;
          REVOKE DELETE,TRUNCATE ON engagements_engagement FROM fcp_app;
        END IF;
      END $$;
    """, reverse_sql=migrations.RunSQL.noop)]

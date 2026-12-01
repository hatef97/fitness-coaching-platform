from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('assessments','0002_content_and_consent_guards'),('security_audit','0005_capacity_audit_metadata')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_close_unpaid_eligibility(target_user uuid,cause text) RETURNS void
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
      DECLARE e record; state_value text; reason_value text; closed_value timestamptz; observed timestamptz;
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered eligibility change' USING ERRCODE='40001';
        END IF;
        PERFORM 1 FROM public.coaching_coachoffering WHERE id IN (
          SELECT x.offering_id FROM public.engagements_engagement x
          JOIN public.accounts_athleteprofile a ON a.id=x.athlete_profile_id
          JOIN public.coaching_coachoffering o ON o.id=x.offering_id
          JOIN public.accounts_coachprofile c ON c.id=o.coach_profile_id
          WHERE (a.user_id=target_user OR c.user_id=target_user) AND x.state IN ('REQUESTED','ACCEPTED','ACTIVE'))
          ORDER BY id FOR UPDATE;
        FOR e IN SELECT x.* FROM public.engagements_engagement x
          JOIN public.accounts_athleteprofile a ON a.id=x.athlete_profile_id
          JOIN public.coaching_coachoffering o ON o.id=x.offering_id
          JOIN public.accounts_coachprofile c ON c.id=o.coach_profile_id
          WHERE (a.user_id=target_user OR c.user_id=target_user) AND x.state IN ('REQUESTED','ACCEPTED','ACTIVE')
          ORDER BY x.id FOR UPDATE OF x LOOP
          IF e.state='ACTIVE' THEN
            RAISE EXCEPTION 'Paid closure requires P2-012 financial handler' USING ERRCODE='23514';
          END IF;
          observed:=clock_timestamp(); state_value:='CANCELLED'; reason_value:=cause; closed_value:=observed;
          IF e.state='REQUESTED' AND observed>=e.response_due_at THEN
            state_value:='RESPONSE_EXPIRED';reason_value:='RESPONSE_DEADLINE';closed_value:=e.response_due_at;
          ELSIF e.state='ACCEPTED' AND observed>=e.payment_due_at THEN
            state_value:='PAYMENT_EXPIRED';reason_value:='PAYMENT_DEADLINE';closed_value:=e.payment_due_at;
          END IF;
          UPDATE public.engagements_engagement SET state=state_value,closure_reason=reason_value,closed_at=closed_value,
            version=version+1 WHERE id=e.id;
          UPDATE public.assessments_consentgrant SET revoked_at=closed_value,revocation_reason=reason_value
            WHERE section_id IN (SELECT id FROM public.assessments_assessmentsection WHERE engagement_id=e.id) AND revoked_at IS NULL;
          UPDATE public.assessments_assessmentsection SET access_epoch=access_epoch+1,
            purge_due_at=LEAST(COALESCE(purge_due_at,closed_value+interval '720 hours'),closed_value+interval '720 hours') WHERE engagement_id=e.id;
          INSERT INTO public.engagements_workitem(id,kind,dedupe_key,resource_type,resource_id,scope,state,due_at,attempts,last_error_code,created_at,updated_at)
            VALUES(gen_random_uuid(),'EXPIRE_RETENTION','retention:'||e.id,'engagement',e.id,'{}','PENDING',closed_value+interval '720 hours',0,'',observed,observed)
            ON CONFLICT(dedupe_key) DO NOTHING;
          INSERT INTO public.security_audit_event(id,action,outcome,occurred_at,operator_id,unverified_operator_claim,
            correlation_id,reason,resource_kind,resource_reference,metadata)
            VALUES(gen_random_uuid(),'P2_ENGAGEMENT_CLOSED','SUCCESS',observed,'','',gen_random_uuid(),'Phase2 business outcome',
              'engagement',e.id,jsonb_build_object('state',state_value,'reason_code',reason_value,'revision',e.version+1));
        END LOOP;
      END $$;
      REVOKE ALL ON FUNCTION fcp_close_unpaid_eligibility(uuid,text) FROM PUBLIC;
      CREATE FUNCTION fcp_unpaid_eligibility_trigger() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
      DECLARE target_user uuid; cause text;
      BEGIN
        IF TG_TABLE_NAME='accounts_user' THEN
          IF OLD.is_active AND NOT NEW.is_active THEN
            target_user:=NEW.id; cause:=CASE NEW.account_category WHEN 'COACH' THEN 'COACH_INACTIVE' ELSE 'ATHLETE_INACTIVE' END;
          END IF;
        ELSIF TG_TABLE_NAME='coaching_coachoffering' THEN
          IF OLD.eligibility='DEMO_ELIGIBLE' AND NEW.eligibility<>'DEMO_ELIGIBLE' THEN
            SELECT user_id INTO target_user FROM public.accounts_coachprofile WHERE id=NEW.coach_profile_id;
            cause:='COACH_ELIGIBILITY_REVOKED';
          END IF;
        ELSIF TG_TABLE_NAME='accounts_athleteprofile' THEN
          IF to_jsonb(NEW)->>'participation_status'='UNDERAGE_DECLARED'
            AND to_jsonb(OLD)->>'participation_status' IS DISTINCT FROM 'UNDERAGE_DECLARED' THEN
            target_user:=NEW.user_id; cause:='UNDERAGE_DISCOVERED';
          END IF;
        END IF;
        IF target_user IS NOT NULL THEN PERFORM public.fcp_close_unpaid_eligibility(target_user,cause); END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_unpaid_eligibility_trigger() FROM PUBLIC;
      CREATE TRIGGER phase2_unpaid_user_eligibility AFTER UPDATE ON accounts_user FOR EACH ROW EXECUTE FUNCTION fcp_unpaid_eligibility_trigger();
      CREATE TRIGGER phase2_unpaid_coach_eligibility AFTER UPDATE ON coaching_coachoffering FOR EACH ROW EXECUTE FUNCTION fcp_unpaid_eligibility_trigger();
      CREATE TRIGGER phase2_unpaid_age_eligibility AFTER UPDATE ON accounts_athleteprofile FOR EACH ROW EXECUTE FUNCTION fcp_unpaid_eligibility_trigger();
    """,reverse_sql=migrations.RunSQL.noop)]

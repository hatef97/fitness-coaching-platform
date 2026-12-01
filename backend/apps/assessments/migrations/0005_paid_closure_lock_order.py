from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('assessments','0004_paid_eligibility_closure')]
    # Forward review correction: retain all outcomes and acquire assessment/grant
    # locks before any invoice/refund row, including multi-engagement closures.
    operations=[migrations.RunSQL("""
      CREATE OR REPLACE FUNCTION fcp_close_unpaid_eligibility(target_user uuid,cause text) RETURNS void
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
        PERFORM 1 FROM public.engagements_engagement x
          JOIN public.accounts_athleteprofile a ON a.id=x.athlete_profile_id
          JOIN public.coaching_coachoffering o ON o.id=x.offering_id
          JOIN public.accounts_coachprofile c ON c.id=o.coach_profile_id
          WHERE (a.user_id=target_user OR c.user_id=target_user) AND x.state IN ('REQUESTED','ACCEPTED','ACTIVE')
          ORDER BY x.id FOR UPDATE OF x;
        PERFORM 1 FROM public.assessments_assessmentsection s WHERE s.engagement_id IN (
SELECT x.id FROM public.engagements_engagement x
          JOIN public.accounts_athleteprofile a ON a.id=x.athlete_profile_id
          JOIN public.coaching_coachoffering o ON o.id=x.offering_id
          JOIN public.accounts_coachprofile c ON c.id=o.coach_profile_id
          WHERE (a.user_id=target_user OR c.user_id=target_user) AND x.state IN ('REQUESTED','ACCEPTED','ACTIVE')
) ORDER BY s.id FOR UPDATE;
        PERFORM 1 FROM public.assessments_consentgrant g WHERE g.revoked_at IS NULL AND g.section_id IN (
          SELECT s.id FROM public.assessments_assessmentsection s WHERE s.engagement_id IN (
SELECT x.id FROM public.engagements_engagement x
          JOIN public.accounts_athleteprofile a ON a.id=x.athlete_profile_id
          JOIN public.coaching_coachoffering o ON o.id=x.offering_id
          JOIN public.accounts_coachprofile c ON c.id=o.coach_profile_id
          WHERE (a.user_id=target_user OR c.user_id=target_user) AND x.state IN ('REQUESTED','ACCEPTED','ACTIVE')
)) ORDER BY g.id FOR UPDATE;
        FOR e IN SELECT x.* FROM public.engagements_engagement x
          JOIN public.accounts_athleteprofile a ON a.id=x.athlete_profile_id
          JOIN public.coaching_coachoffering o ON o.id=x.offering_id
          JOIN public.accounts_coachprofile c ON c.id=o.coach_profile_id
          WHERE (a.user_id=target_user OR c.user_id=target_user) AND x.state IN ('REQUESTED','ACCEPTED','ACTIVE')
          ORDER BY x.id FOR UPDATE OF x LOOP
          observed:=clock_timestamp(); state_value:='CANCELLED'; reason_value:=cause; closed_value:=observed;
          IF e.state='REQUESTED' AND observed>=e.response_due_at THEN
            state_value:='RESPONSE_EXPIRED';reason_value:='RESPONSE_DEADLINE';closed_value:=e.response_due_at;
          ELSIF e.state='ACCEPTED' AND observed>=e.payment_due_at THEN
            state_value:='PAYMENT_EXPIRED';reason_value:='PAYMENT_DEADLINE';closed_value:=e.payment_due_at;
          ELSIF e.state='ACTIVE' AND observed>=e.ends_at THEN
            state_value:='UNFULFILLED';reason_value:='TERM_UNFULFILLED';closed_value:=e.ends_at;
          END IF;
          UPDATE public.engagements_engagement SET state=state_value,closure_reason=reason_value,closed_at=closed_value,
            version=version+1 WHERE id=e.id;
          PERFORM public.fcp_close_financial_obligations(e.id);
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
    """,reverse_sql=migrations.RunSQL.noop)]

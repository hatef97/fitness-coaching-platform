from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('finance','0009_refund_obligation_integrity')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_close_financial_obligations(target_engagement uuid) RETURNS void
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
      DECLARE charge record; debt_id uuid; observed timestamptz;
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered financial closure' USING ERRCODE='40001';
        END IF;
        IF NOT EXISTS(SELECT FROM public.engagements_engagement e WHERE e.id=target_engagement
            AND e.state NOT IN ('REQUESTED','ACCEPTED','ACTIVE')) THEN
          RAISE EXCEPTION 'Financial closure requires terminal cooperation' USING ERRCODE='23514';
        END IF;
        PERFORM 1 FROM public.finance_invoice i WHERE i.engagement_id=target_engagement ORDER BY i.id FOR UPDATE;
        FOR charge IN SELECT c.* FROM public.finance_providerevent c JOIN public.finance_invoice i ON i.id=c.invoice_id
            WHERE i.engagement_id=target_engagement AND c.event_kind='CHARGE_CONFIRMED'
              AND EXISTS(SELECT FROM public.finance_ledgerposting p WHERE p.source_charge_event_id=c.id AND p.kind='CAPTURE_HOLD')
            ORDER BY c.id LOOP
          PERFORM public.fcp_post_transfer('HOLD_TO_REFUND_DUE',charge.id,NULL,target_engagement);
          observed:=clock_timestamp();
          INSERT INTO public.finance_refundobligation(id,charge_event_id,invoice_id,amount_irr,provider_request_key,
            state,confirmed_event_id,last_error_code,created_at,updated_at)
            VALUES(gen_random_uuid(),charge.id,charge.invoice_id,charge.amount_irr,'refund:'||charge.id::text,
              'PENDING',NULL,'',observed,observed) ON CONFLICT(charge_event_id) DO NOTHING;
          SELECT id INTO debt_id FROM public.finance_refundobligation WHERE charge_event_id=charge.id;
          INSERT INTO public.engagements_workitem(id,kind,dedupe_key,resource_type,resource_id,scope,state,due_at,
              attempts,last_error_code,created_at,updated_at)
            VALUES(gen_random_uuid(),'REFUND','refund:'||charge.id::text,'refund',debt_id,'{}','PENDING',observed,0,'',observed,observed)
            ON CONFLICT(dedupe_key) DO NOTHING;
        END LOOP;
      END $$;
      REVOKE ALL ON FUNCTION fcp_close_financial_obligations(uuid) FROM PUBLIC;
      DO $$ BEGIN IF EXISTS(SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
        GRANT EXECUTE ON FUNCTION fcp_close_financial_obligations(uuid) TO fcp_app;
      END IF; END $$;
    """,reverse_sql=migrations.RunSQL.noop)]

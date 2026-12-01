from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('finance','0008_refundobligation')]
    operations=[migrations.RunSQL("""
      -- Preserve any verified financial history that predates this increment.
      INSERT INTO finance_refundobligation(id,charge_event_id,invoice_id,amount_irr,
        provider_request_key,state,confirmed_event_id,last_error_code,created_at,updated_at)
      SELECT gen_random_uuid(),c.id,c.invoice_id,c.amount_irr,'refund:'||c.id::text,
        CASE WHEN r.id IS NULL THEN 'PENDING' ELSE 'CONFIRMED' END,r.id,'',clock_timestamp(),clock_timestamp()
      FROM finance_providerevent c LEFT JOIN finance_providerevent r
        ON r.charge_event_id=c.id AND r.event_kind='REFUND_CONFIRMED'
      WHERE c.event_kind='CHARGE_CONFIRMED' AND EXISTS(SELECT FROM finance_ledgerposting p
        WHERE p.source_charge_event_id=c.id AND p.kind IN ('CAPTURE_REFUND_DUE','HOLD_TO_REFUND_DUE'));

      CREATE FUNCTION fcp_refund_obligation_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      DECLARE charge public.finance_providerevent%ROWTYPE;
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered refund command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Refund history is retained' USING ERRCODE='23514';
        END IF;
        SELECT * INTO charge FROM public.finance_providerevent WHERE id=NEW.charge_event_id;
        IF NOT FOUND OR charge.event_kind<>'CHARGE_CONFIRMED'
           OR NEW.invoice_id IS DISTINCT FROM charge.invoice_id OR NEW.amount_irr IS DISTINCT FROM charge.amount_irr
           OR NEW.provider_request_key IS DISTINCT FROM 'refund:'||charge.id::text
           OR NEW.last_error_code NOT IN ('','REFUND_VERIFICATION_UNAVAILABLE','PROVIDER_REFUND_FAILED','OUTCOME_UNCONFIRMED')
           OR NOT EXISTS(SELECT FROM public.finance_ledgerposting p WHERE p.source_charge_event_id=charge.id
             AND p.kind IN ('CAPTURE_REFUND_DUE','HOLD_TO_REFUND_DUE')) THEN
          RAISE EXCEPTION 'Full obligation must match actual refundable charge' USING ERRCODE='23514';
        END IF;
        IF TG_OP='UPDATE' AND (ROW(NEW.id,NEW.charge_event_id,NEW.invoice_id,NEW.amount_irr,NEW.provider_request_key,NEW.created_at)
            IS DISTINCT FROM ROW(OLD.id,OLD.charge_event_id,OLD.invoice_id,OLD.amount_irr,OLD.provider_request_key,OLD.created_at)
            OR (OLD.state='CONFIRMED' AND (NEW.state<>'CONFIRMED' OR NEW.confirmed_event_id IS DISTINCT FROM OLD.confirmed_event_id))) THEN
          RAISE EXCEPTION 'Immutable refund identity or confirmation' USING ERRCODE='23514';
        END IF;
        IF NEW.state='CONFIRMED' AND NOT EXISTS(SELECT FROM public.finance_providerevent r
            JOIN public.finance_ledgerposting p ON p.provider_event_id=r.id AND p.kind='REFUND_CONFIRMED'
            WHERE r.id=NEW.confirmed_event_id AND r.charge_event_id=charge.id AND r.invoice_id=NEW.invoice_id
              AND r.event_kind='REFUND_CONFIRMED' AND r.amount_irr=NEW.amount_irr) THEN
          RAISE EXCEPTION 'Refund confirmation requires actual verified return' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_refund_obligation_guard() FROM PUBLIC;
      CREATE TRIGGER refund_obligation_guard BEFORE INSERT OR UPDATE OR DELETE ON finance_refundobligation
        FOR EACH ROW EXECUTE FUNCTION fcp_refund_obligation_guard();

      CREATE FUNCTION fcp_refund_obligation_complete() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      DECLARE charge_id uuid; debt public.finance_refundobligation%ROWTYPE; returned_id uuid;
      BEGIN
        IF TG_TABLE_NAME='finance_ledgerposting' THEN
          IF NEW.kind NOT IN ('CAPTURE_REFUND_DUE','HOLD_TO_REFUND_DUE','REFUND_CONFIRMED') THEN RETURN NULL; END IF;
          charge_id:=NEW.source_charge_event_id;
        ELSE charge_id:=NEW.charge_event_id; END IF;
        SELECT * INTO debt FROM public.finance_refundobligation WHERE charge_event_id=charge_id;
        IF NOT FOUND THEN RAISE EXCEPTION 'Refundable money requires durable obligation' USING ERRCODE='23514'; END IF;
        SELECT provider_event_id INTO returned_id FROM public.finance_ledgerposting
          WHERE source_charge_event_id=charge_id AND kind='REFUND_CONFIRMED';
        IF returned_id IS NOT NULL AND (debt.state<>'CONFIRMED' OR debt.confirmed_event_id IS DISTINCT FROM returned_id) THEN
          RAISE EXCEPTION 'Returned money must confirm matching obligation' USING ERRCODE='23514';
        END IF;
        RETURN NULL;
      END $$;
      REVOKE ALL ON FUNCTION fcp_refund_obligation_complete() FROM PUBLIC;
      CREATE CONSTRAINT TRIGGER ledger_refund_obligation AFTER INSERT ON finance_ledgerposting
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_refund_obligation_complete();
      CREATE CONSTRAINT TRIGGER refund_obligation_complete AFTER INSERT OR UPDATE ON finance_refundobligation
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_refund_obligation_complete();
      DO $$ BEGIN IF EXISTS(SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
        REVOKE DELETE,TRUNCATE ON finance_refundobligation FROM fcp_app;
      END IF; END $$;
    """,reverse_sql=migrations.RunSQL.noop)]

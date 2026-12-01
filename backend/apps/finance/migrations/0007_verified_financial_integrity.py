from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('finance','0006_paymentattempt_providerevent_ledgerposting_and_more')]
    operations=[migrations.RunSQL("""
      CREATE FUNCTION fcp_attempt_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered financial command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Payment history is retained' USING ERRCODE='23514';
        ELSIF TG_OP='INSERT' THEN
          IF NEW.provider_request_key IS DISTINCT FROM 'charge:'||NEW.id::text
             OR NEW.status<>'CREATED' OR NEW.provider_charge_id IS NOT NULL THEN
            RAISE EXCEPTION 'Attempt starts with its stable merchant identity' USING ERRCODE='23514';
          END IF;
        ELSE
          IF ROW(NEW.id,NEW.invoice_id,NEW.request_key,NEW.provider_request_key,NEW.created_at)
             IS DISTINCT FROM ROW(OLD.id,OLD.invoice_id,OLD.request_key,OLD.provider_request_key,OLD.created_at)
             OR (OLD.provider_charge_id IS NOT NULL AND NEW.provider_charge_id IS DISTINCT FROM OLD.provider_charge_id)
             OR (OLD.status IN ('FAILED','CANCELLED','CONFIRMED') AND NEW.status<>OLD.status)
             OR (OLD.status='PENDING' AND NEW.status='CREATED') THEN
            RAISE EXCEPTION 'Immutable attempt identity or terminal outcome' USING ERRCODE='23514';
          END IF;
          IF NEW.provider_charge_id IS NOT NULL AND NOT EXISTS(
            SELECT FROM public.finance_mocktransaction m WHERE m.id=NEW.provider_charge_id AND m.kind='CHARGE'
              AND m.invoice_reference=NEW.invoice_id AND m.merchant_request_key=NEW.provider_request_key) THEN
            RAISE EXCEPTION 'Attempt provider identity mismatch' USING ERRCODE='23514';
          END IF;
          IF NEW.status IN ('FAILED','CANCELLED') AND NOT EXISTS(
            SELECT FROM public.finance_mocktransaction m WHERE m.id=NEW.provider_charge_id AND m.status=NEW.status) THEN
            RAISE EXCEPTION 'Definitive failure requires its actual provider fact' USING ERRCODE='23514';
          END IF;
          IF NEW.status='CONFIRMED' AND NOT EXISTS(SELECT FROM public.finance_providerevent e
              WHERE e.attempt_id=NEW.id AND e.provider_transaction_id=NEW.provider_charge_id AND e.event_kind='CHARGE_CONFIRMED') THEN
            RAISE EXCEPTION 'Confirmed attempt requires verified event' USING ERRCODE='23514';
          END IF;
        END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_attempt_guard() FROM PUBLIC;
      CREATE TRIGGER attempt_guard BEFORE INSERT OR UPDATE OR DELETE ON finance_paymentattempt
        FOR EACH ROW EXECUTE FUNCTION fcp_attempt_guard();

      CREATE FUNCTION fcp_financial_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN RAISE EXCEPTION 'Financial facts are append only' USING ERRCODE='23514'; END $$;
      REVOKE ALL ON FUNCTION fcp_financial_immutable() FROM PUBLIC;
      CREATE TRIGGER provider_event_immutable BEFORE UPDATE OR DELETE ON finance_providerevent
        FOR EACH ROW EXECUTE FUNCTION fcp_financial_immutable();
      CREATE TRIGGER ledger_posting_immutable BEFORE UPDATE OR DELETE ON finance_ledgerposting
        FOR EACH ROW EXECUTE FUNCTION fcp_financial_immutable();

      CREATE FUNCTION fcp_provider_event_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      DECLARE fact public.finance_mocktransaction%ROWTYPE; original public.finance_providerevent%ROWTYPE; expected bigint;
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered financial command' USING ERRCODE='40001';
        END IF;
        SELECT * INTO fact FROM public.finance_mocktransaction WHERE id=NEW.provider_transaction_id;
        IF NOT FOUND OR fact.status<>'SUCCESS' OR fact.invoice_reference IS DISTINCT FROM NEW.invoice_id
           OR fact.amount_irr IS DISTINCT FROM NEW.amount_irr OR fact.currency IS DISTINCT FROM NEW.currency
           OR fact.confirmed_at IS DISTINCT FROM NEW.provider_confirmed_at THEN
          RAISE EXCEPTION 'Event must match actual confirmed Mock fact' USING ERRCODE='23514';
        END IF;
        IF NEW.event_kind='CHARGE_CONFIRMED' THEN
          SELECT amount_irr INTO expected FROM public.finance_invoice WHERE id=NEW.invoice_id;
          IF fact.kind<>'CHARGE' OR NEW.disposition IS DISTINCT FROM
              (CASE WHEN fact.amount_irr=expected THEN 'NORMAL' ELSE 'REFUND_ONLY' END)
             OR (NEW.attempt_id IS NOT NULL AND NOT EXISTS(SELECT FROM public.finance_paymentattempt a
                WHERE a.id=NEW.attempt_id AND a.invoice_id=NEW.invoice_id AND a.provider_request_key=fact.merchant_request_key
                  AND (a.provider_charge_id IS NULL OR a.provider_charge_id=fact.id)))
             OR (NEW.attempt_id IS NULL AND EXISTS(SELECT FROM public.finance_paymentattempt a
                WHERE a.provider_request_key=fact.merchant_request_key)) THEN
            RAISE EXCEPTION 'Charge merchant association or disposition mismatch' USING ERRCODE='23514';
          END IF;
        ELSE
          SELECT * INTO original FROM public.finance_providerevent WHERE id=NEW.charge_event_id;
          IF NOT FOUND OR fact.kind<>'REFUND' OR original.event_kind<>'CHARGE_CONFIRMED'
             OR fact.parent_charge_id IS DISTINCT FROM original.provider_transaction_id
             OR original.invoice_id IS DISTINCT FROM NEW.invoice_id OR original.amount_irr IS DISTINCT FROM NEW.amount_irr
             OR (NEW.attempt_id IS NOT NULL AND NEW.attempt_id IS DISTINCT FROM original.attempt_id) THEN
            RAISE EXCEPTION 'Refund must match its original confirmed charge' USING ERRCODE='23514';
          END IF;
        END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_provider_event_guard() FROM PUBLIC;
      CREATE TRIGGER provider_event_guard BEFORE INSERT ON finance_providerevent
        FOR EACH ROW EXECUTE FUNCTION fcp_provider_event_guard();

      CREATE OR REPLACE FUNCTION fcp_invoice_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered invoice command' USING ERRCODE='40001';
        END IF;
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Invoice history is retained' USING ERRCODE='23514';
        ELSIF TG_OP='INSERT' THEN
          IF NEW.primary_charge_event_id IS NOT NULL OR NOT EXISTS(SELECT FROM public.engagements_engagement
              WHERE id=NEW.engagement_id AND state='ACCEPTED' AND price_irr=NEW.amount_irr) THEN
            RAISE EXCEPTION 'Invoice must match accepted contract' USING ERRCODE='23514';
          END IF;
        ELSE
          IF (to_jsonb(NEW)-'primary_charge_event_id') IS DISTINCT FROM (to_jsonb(OLD)-'primary_charge_event_id')
             OR OLD.primary_charge_event_id IS NOT NULL OR NEW.primary_charge_event_id IS NULL
             OR NOT EXISTS(SELECT FROM public.finance_providerevent e JOIN public.finance_paymentattempt a ON a.id=e.attempt_id
                JOIN public.engagements_engagement g ON g.id=NEW.engagement_id
                WHERE e.id=NEW.primary_charge_event_id AND e.invoice_id=NEW.id AND e.event_kind='CHARGE_CONFIRMED'
                  AND e.disposition='NORMAL' AND e.amount_irr=NEW.amount_irr AND e.currency='IRR' AND a.status='CONFIRMED'
                  AND g.state='ACCEPTED' AND clock_timestamp()<g.payment_due_at)
             OR EXISTS(SELECT FROM public.finance_ledgerposting WHERE source_charge_event_id=NEW.primary_charge_event_id
                AND kind='CAPTURE_REFUND_DUE') THEN
            RAISE EXCEPTION 'Only one eligible verified primary binding is allowed' USING ERRCODE='23514';
          END IF;
        END IF;
        RETURN NEW;
      END $$;

      CREATE FUNCTION fcp_ledger_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      DECLARE charge public.finance_providerevent%ROWTYPE; cause public.finance_providerevent%ROWTYPE;
        inv public.finance_invoice%ROWTYPE; eng public.engagements_engagement%ROWTYPE;
        held numeric; due numeric; returned numeric; captured numeric; key_value text;
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered ledger command' USING ERRCODE='40001';
        END IF;
        SELECT * INTO charge FROM public.finance_providerevent WHERE id=NEW.source_charge_event_id;
        IF NOT FOUND OR charge.event_kind<>'CHARGE_CONFIRMED' OR NEW.invoice_id IS DISTINCT FROM charge.invoice_id
            OR NEW.amount_irr IS DISTINCT FROM charge.amount_irr THEN
          RAISE EXCEPTION 'Posting must match its full confirmed charge' USING ERRCODE='23514';
        END IF;
        SELECT * INTO inv FROM public.finance_invoice WHERE id=charge.invoice_id;
        SELECT * INTO eng FROM public.engagements_engagement WHERE id=inv.engagement_id;
        IF NEW.kind IN ('CAPTURE_HOLD','CAPTURE_REFUND_DUE') THEN
          key_value:='capture:'||charge.id::text;
          IF NEW.provider_event_id IS DISTINCT FROM charge.id OR NEW.closure_reference IS NOT NULL THEN
            RAISE EXCEPTION 'Capture requires its actual charge event' USING ERRCODE='23514';
          END IF;
          IF NEW.kind='CAPTURE_HOLD' AND (inv.primary_charge_event_id IS DISTINCT FROM charge.id OR charge.disposition<>'NORMAL'
              OR NOT ((eng.state='ACCEPTED' AND clock_timestamp()<eng.payment_due_at)
                OR (eng.state='ACTIVE' AND clock_timestamp()<eng.ends_at))) THEN
            RAISE EXCEPTION 'Escrow hold requires current eligible primary' USING ERRCODE='23514';
          END IF;
          IF NEW.kind='CAPTURE_REFUND_DUE' AND inv.primary_charge_event_id=charge.id THEN
            RAISE EXCEPTION 'Primary funds must be moved from their existing hold' USING ERRCODE='23514';
          END IF;
        ELSIF NEW.kind='HOLD_TO_REFUND_DUE' THEN
          key_value:='move:'||charge.id::text;
          IF NEW.provider_event_id IS NOT NULL OR NEW.closure_reference IS DISTINCT FROM eng.id
              OR eng.state IN ('REQUESTED','ACCEPTED','ACTIVE') THEN
            RAISE EXCEPTION 'Hold reclassification requires the actual closed engagement' USING ERRCODE='23514';
          END IF;
        ELSIF NEW.kind='REFUND_CONFIRMED' THEN
          SELECT * INTO cause FROM public.finance_providerevent WHERE id=NEW.provider_event_id;
          key_value:='refund:'||NEW.provider_event_id::text;
          IF NOT FOUND OR cause.event_kind<>'REFUND_CONFIRMED' OR cause.charge_event_id IS DISTINCT FROM charge.id
              OR cause.invoice_id IS DISTINCT FROM NEW.invoice_id OR cause.amount_irr IS DISTINCT FROM NEW.amount_irr
              OR NEW.closure_reference IS NOT NULL THEN
            RAISE EXCEPTION 'Returned money requires its actual full refund event' USING ERRCODE='23514';
          END IF;
        ELSE RAISE EXCEPTION 'Unsupported transfer' USING ERRCODE='23514';
        END IF;
        IF NEW.business_key IS DISTINCT FROM key_value THEN
          RAISE EXCEPTION 'Posting identity must be derived from its actual cause' USING ERRCODE='23514';
        END IF;
        SELECT COALESCE(SUM(CASE WHEN to_bucket='ESCROW_HELD' THEN amount_irr WHEN from_bucket='ESCROW_HELD' THEN -amount_irr ELSE 0 END),0),
          COALESCE(SUM(CASE WHEN to_bucket='REFUND_DUE' THEN amount_irr WHEN from_bucket='REFUND_DUE' THEN -amount_irr ELSE 0 END),0),
          COALESCE(SUM(CASE WHEN to_bucket='PROVIDER_RETURNED' THEN amount_irr ELSE 0 END),0),
          COALESCE(SUM(CASE WHEN from_bucket='PROVIDER_CLEARING' THEN amount_irr ELSE 0 END),0)
          INTO held,due,returned,captured FROM public.finance_ledgerposting WHERE source_charge_event_id=charge.id;
        held:=held+(CASE WHEN NEW.to_bucket='ESCROW_HELD' THEN NEW.amount_irr WHEN NEW.from_bucket='ESCROW_HELD' THEN -NEW.amount_irr ELSE 0 END);
        due:=due+(CASE WHEN NEW.to_bucket='REFUND_DUE' THEN NEW.amount_irr WHEN NEW.from_bucket='REFUND_DUE' THEN -NEW.amount_irr ELSE 0 END);
        returned:=returned+(CASE WHEN NEW.to_bucket='PROVIDER_RETURNED' THEN NEW.amount_irr ELSE 0 END);
        captured:=captured+(CASE WHEN NEW.from_bucket='PROVIDER_CLEARING' THEN NEW.amount_irr ELSE 0 END);
        IF held<0 OR due<0 OR returned<0 OR captured>charge.amount_irr OR captured<>held+due+returned THEN
          RAISE EXCEPTION 'Transfer violates conserved nonnegative charge balance' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      REVOKE ALL ON FUNCTION fcp_ledger_guard() FROM PUBLIC;
      CREATE TRIGGER ledger_guard BEFORE INSERT ON finance_ledgerposting FOR EACH ROW EXECUTE FUNCTION fcp_ledger_guard();

      CREATE FUNCTION fcp_post_transfer(post_kind text,charge_id uuid,event_id uuid DEFAULT NULL,closure_id uuid DEFAULT NULL)
        RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
      DECLARE charge public.finance_providerevent%ROWTYPE; prior public.finance_ledgerposting%ROWTYPE;
        key_value text; from_value text; to_value text; result_id uuid;
      BEGIN
        IF NOT pg_try_advisory_xact_lock(21472,2) THEN
          RAISE EXCEPTION 'Retry ordered ledger command' USING ERRCODE='40001';
        END IF;
        SELECT * INTO charge FROM public.finance_providerevent WHERE id=charge_id;
        IF NOT FOUND THEN RAISE EXCEPTION 'Unknown charge' USING ERRCODE='23514'; END IF;
        IF post_kind='CAPTURE_HOLD' THEN
          key_value:='capture:'||charge_id::text;from_value:='PROVIDER_CLEARING';to_value:='ESCROW_HELD';
        ELSIF post_kind='CAPTURE_REFUND_DUE' THEN
          key_value:='capture:'||charge_id::text;from_value:='PROVIDER_CLEARING';to_value:='REFUND_DUE';
        ELSIF post_kind='HOLD_TO_REFUND_DUE' THEN
          key_value:='move:'||charge_id::text;from_value:='ESCROW_HELD';to_value:='REFUND_DUE';
        ELSIF post_kind='REFUND_CONFIRMED' THEN
          key_value:='refund:'||event_id::text;from_value:='REFUND_DUE';to_value:='PROVIDER_RETURNED';
        ELSE RAISE EXCEPTION 'Unsupported transfer' USING ERRCODE='23514'; END IF;
        SELECT * INTO prior FROM public.finance_ledgerposting WHERE business_key=key_value;
        IF FOUND THEN
          IF ROW(prior.kind,prior.source_charge_event_id,prior.provider_event_id,prior.closure_reference)
             IS DISTINCT FROM ROW(post_kind,charge_id,event_id,closure_id) THEN
            RAISE EXCEPTION 'Posting key reused with different cause' USING ERRCODE='23514';
          END IF;
          RETURN prior.id;
        END IF;
        result_id:=gen_random_uuid();
        INSERT INTO public.finance_ledgerposting(id,invoice_id,source_charge_event_id,provider_event_id,business_key,kind,
            from_bucket,to_bucket,amount_irr,occurred_at,closure_reference)
          VALUES(result_id,charge.invoice_id,charge_id,event_id,key_value,post_kind,from_value,to_value,charge.amount_irr,clock_timestamp(),closure_id);
        RETURN result_id;
      END $$;
      REVOKE ALL ON FUNCTION fcp_post_transfer(text,uuid,uuid,uuid) FROM PUBLIC;

      CREATE FUNCTION fcp_event_posting_complete() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      BEGIN
        IF NOT EXISTS(SELECT FROM public.finance_ledgerposting p WHERE p.provider_event_id=NEW.id
            AND ((NEW.event_kind='CHARGE_CONFIRMED' AND p.kind IN ('CAPTURE_HOLD','CAPTURE_REFUND_DUE'))
              OR (NEW.event_kind='REFUND_CONFIRMED' AND p.kind='REFUND_CONFIRMED'))) THEN
          RAISE EXCEPTION 'Verified event requires its balanced posting in the same transaction' USING ERRCODE='23514';
        END IF;
        RETURN NULL;
      END $$;
      REVOKE ALL ON FUNCTION fcp_event_posting_complete() FROM PUBLIC;
      CREATE CONSTRAINT TRIGGER event_posting_complete AFTER INSERT ON finance_providerevent
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_event_posting_complete();

      CREATE FUNCTION fcp_engagement_financial_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
      DECLARE held numeric; current_state text; expected bigint;
      BEGIN
        SELECT state INTO current_state FROM public.engagements_engagement WHERE id=NEW.id;
        IF current_state='ACTIVE' THEN
          SELECT i.amount_irr INTO expected FROM public.finance_invoice i
            JOIN public.finance_providerevent e ON e.id=i.primary_charge_event_id
            WHERE i.engagement_id=NEW.id AND e.invoice_id=i.id AND e.event_kind='CHARGE_CONFIRMED'
              AND e.disposition='NORMAL' AND e.amount_irr=i.amount_irr AND e.currency='IRR';
          IF NOT FOUND THEN
            RAISE EXCEPTION 'Active cooperation requires its matching verified primary charge' USING ERRCODE='23514';
          END IF;
          SELECT COALESCE(SUM(CASE WHEN p.to_bucket='ESCROW_HELD' THEN p.amount_irr WHEN p.from_bucket='ESCROW_HELD' THEN -p.amount_irr ELSE 0 END),0)
            INTO held FROM public.finance_ledgerposting p JOIN public.finance_invoice i ON i.id=p.invoice_id WHERE i.engagement_id=NEW.id;
          IF held<>expected THEN RAISE EXCEPTION 'Active cooperation requires the full held amount' USING ERRCODE='23514'; END IF;
        ELSIF current_state NOT IN ('REQUESTED','ACCEPTED','ACTIVE') THEN
          SELECT COALESCE(SUM(CASE WHEN p.to_bucket='ESCROW_HELD' THEN p.amount_irr WHEN p.from_bucket='ESCROW_HELD' THEN -p.amount_irr ELSE 0 END),0)
            INTO held FROM public.finance_ledgerposting p JOIN public.finance_invoice i ON i.id=p.invoice_id WHERE i.engagement_id=NEW.id;
          IF held<>0 THEN RAISE EXCEPTION 'Closed cooperation must reclassify held funds' USING ERRCODE='23514'; END IF;
        END IF;
        RETURN NULL;
      END $$;
      REVOKE ALL ON FUNCTION fcp_engagement_financial_guard() FROM PUBLIC;
      CREATE CONSTRAINT TRIGGER engagement_financial_guard AFTER UPDATE ON engagements_engagement
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_engagement_financial_guard();
      DO $$ BEGIN
        IF EXISTS(SELECT FROM pg_roles WHERE rolname='fcp_app') THEN
          REVOKE UPDATE,DELETE,TRUNCATE ON finance_providerevent,finance_ledgerposting FROM fcp_app;
          REVOKE INSERT ON finance_ledgerposting FROM fcp_app;
          REVOKE DELETE,TRUNCATE ON finance_paymentattempt FROM fcp_app;
          GRANT UPDATE(primary_charge_event_id) ON finance_invoice TO fcp_app;
          GRANT EXECUTE ON FUNCTION fcp_post_transfer(text,uuid,uuid,uuid) TO fcp_app;
        END IF;
      END $$;
    """,reverse_sql=migrations.RunSQL.noop)]

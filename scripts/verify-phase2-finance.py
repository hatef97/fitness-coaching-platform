"""Real runtime-role financial SQL verification on the marked synthetic target.

No existing row is changed. Negative statements must fail with42501; the
positive SQL fixture exists only in one explicitly rolled-back transaction.
This is a DB-permission seam, not a public approval/payment/demo workflow.
"""
import json
import os
from pathlib import Path
import sys
from datetime import timedelta
from uuid import uuid4

import psycopg
from phase2_test_target import EXPECTED,require_target


def main():
    require_target('/run/phase2-target.json')
    password=Path('/run/secrets/database_password').read_text().strip()
    denied=0
    with psycopg.connect(host='postgres_test',dbname=EXPECTED['database'],user='fcp_app',password=password,connect_timeout=5) as runtime:
        actual=runtime.execute("SELECT current_database(),current_user,shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()").fetchone()
        if actual!=(EXPECTED['database'],'fcp_app','fcp-phase2-isolated-v1'):
            raise ValueError('Runtime financial target marker mismatch')
        for table in ('finance_providerevent','finance_ledgerposting'):
            rights=runtime.execute('SELECT has_table_privilege(current_user,%s,\'UPDATE\'),has_table_privilege(current_user,%s,\'DELETE\'),has_table_privilege(current_user,%s,\'TRUNCATE\')',[table,table,table]).fetchone()
            if rights!=(False,False,False):raise RuntimeError('Unsafe immutable finance privileges')
        rights=runtime.execute("""SELECT has_table_privilege(current_user,'finance_ledgerposting','INSERT'),
          has_function_privilege(current_user,'fcp_post_transfer(text,uuid,uuid,uuid)','EXECUTE'),
          has_function_privilege(current_user,'fcp_provider_event_guard()','EXECUTE'),
          has_schema_privilege(current_user,'public','CREATE')""").fetchone()
        if rights!=(False,True,False,False):raise RuntimeError('Unsafe posting-function privilege boundary')
        runtime.rollback()
        # Fixed statements, no CASCADE. ACLs were checked before issuing them;
        # each attempt is rolled back even on unexpected success.
        statements=[
            'UPDATE finance_providerevent SET amount_irr=amount_irr WHERE false',
            'DELETE FROM finance_providerevent WHERE false',
            'TRUNCATE ONLY finance_providerevent',
            'UPDATE finance_ledgerposting SET amount_irr=amount_irr WHERE false',
            'DELETE FROM finance_ledgerposting WHERE false',
            'TRUNCATE ONLY finance_ledgerposting',
            'INSERT INTO finance_ledgerposting DEFAULT VALUES',
            'DELETE FROM finance_refundobligation WHERE false',
            'TRUNCATE ONLY finance_refundobligation',
        ]
        for statement in statements:
            try:
                runtime.execute("SET LOCAL lock_timeout='3000ms'")
                runtime.execute(statement)
            except psycopg.errors.InsufficientPrivilege:
                denied+=1
            else:raise RuntimeError('Forbidden runtime financial mutation was permitted')
            finally:runtime.rollback()

    os.environ.update(DJANGO_SETTINGS_MODULE='config.settings.local',FCP_ENVIRONMENT='test',
        DATABASE_HOST='postgres_test',DATABASE_NAME=EXPECTED['database'],DATABASE_USER='fcp_app',
        DATABASE_PASSWORD_FILE='/run/secrets/database_password',DJANGO_SECRET_KEY_FILE='/run/secrets/django_secret',
        DJANGO_ALLOWED_HOSTS='localhost',DJANGO_CSRF_TRUSTED_ORIGINS='http://localhost:8089',FCP_TRUSTED_PROXY_IPS='127.0.0.1')
    sys.path.insert(0,'/app')
    import django
    django.setup()
    from django.db import connection,transaction,ProgrammingError,IntegrityError
    from apps.accounts.models import User
    from apps.accounts.services import create_public_account
    from apps.coaching.models import CoachOffering,ServicePackage
    from apps.engagements.models import Engagement,WorkItem
    from apps.engagements.commands import domain_transaction,database_now
    from apps.finance.models import Invoice,MockTransaction,PaymentAttempt,ProviderEvent,LedgerPosting,RefundObligation
    from apps.finance.services import post_transfer,financial_summary
    with connection.cursor() as cursor:
        cursor.execute('SELECT current_database(),current_user')
        if cursor.fetchone()!=(EXPECTED['database'],'fcp_app'):raise RuntimeError('ORM runtime authority mismatch')
    fixture_models=(User,CoachOffering,ServicePackage,Engagement,Invoice,MockTransaction,PaymentAttempt,ProviderEvent,LedgerPosting,RefundObligation,WorkItem)
    before={model._meta.label:model.objects.count() for model in fixture_models}
    orm_denied=0
    marker=uuid4().hex
    with domain_transaction():
        # Controlled, uncommitted SQL fixtures only. No coach qualification,
        # medical consent or public payment/activation capability is asserted.
        coach=create_public_account('finance-coach-'+marker+'@example.test','COACH')
        athlete=create_public_account('finance-athlete-'+marker+'@example.test','ATHLETE')
        offering=CoachOffering.objects.create(coach_profile=coach.coach_profile,capacity_limit=1)
        package=ServicePackage.objects.create(offering=offering,title='Synthetic SQL fixture',description='Synthetic terms',
            service_type='TRAINING',duration_days=30,price_irr=1000000)
        now=database_now()
        engagement=Engagement.objects.create(athlete_profile=athlete.athlete_profile,offering=offering,package=package,
            service_type='TRAINING',commercial_snapshot={'title':package.title,'description':package.description,
                'collaboration_conditions':'','package_revision':0},price_irr=1000000,duration_days=30,revision_count=0,
            requested_at=now,response_due_at=now+timedelta(hours=72))
        engagement.state='ACCEPTED';engagement.accepted_at=now;engagement.payment_due_at=now+timedelta(hours=48);engagement.version=1
        engagement.save(update_fields=['state','accepted_at','payment_due_at','version'])
        invoice=Invoice.objects.create(engagement=engagement,amount_irr=1000000)
        attempt_id=uuid4()
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
        attempt.mock_scenario='SUCCESS'
        attempt.save(update_fields=['mock_scenario'])
        try:
            with transaction.atomic():PaymentAttempt.objects.filter(pk=attempt.pk).update(mock_scenario='FAILURE')
        except IntegrityError as error:
            if getattr(error.__cause__,'sqlstate',None)!='23514':raise RuntimeError('Unexpected Mock choice denial') from None
        else:raise RuntimeError('One-time Mock scenario could be rebound by runtime role')
        # Direct fixture creation intentionally does not invoke the adapter
        # inside this transaction. Its independent commit seam is tested separately.
        fact=MockTransaction.objects.create(kind='CHARGE',merchant_request_key=attempt.provider_request_key,
            invoice_reference=invoice.pk,amount_irr=1000000,status='SUCCESS',scenario='SUCCESS',confirmed_at=database_now())
        event=ProviderEvent.objects.create(provider_transaction_id=fact.pk,event_kind='CHARGE_CONFIRMED',invoice=invoice,
            attempt=attempt,amount_irr=1000000,provider_confirmed_at=fact.confirmed_at)
        attempt.status='CONFIRMED';attempt.provider_charge_id=fact.pk
        attempt.save(update_fields=['status','provider_charge_id'])
        invoice.primary_charge_event=event;invoice.save(update_fields=['primary_charge_event'])
        posting_id=post_transfer(kind='CAPTURE_HOLD',charge_event_id=event.pk,provider_event_id=event.pk)
        if financial_summary(engagement)['held_irr']!='1000000' or not LedgerPosting.objects.filter(pk=posting_id).exists():
            raise RuntimeError('Runtime narrow posting did not create the expected hold')
        for model,resource in ((ProviderEvent,event.pk),(LedgerPosting,posting_id)):
            try:
                with transaction.atomic():model.objects.filter(pk=resource).update(amount_irr=2000000)
            except ProgrammingError as error:
                if getattr(error.__cause__,'sqlstate',None)!='42501':raise RuntimeError('Unexpected ORM denial') from None
                orm_denied+=1
            else:raise RuntimeError('Immutable finance ORM update was permitted')
        try:
            with transaction.atomic(),connection.cursor() as cursor:
                cursor.execute('SELECT public.fcp_close_financial_obligations(%s)',[engagement.pk])
        except IntegrityError as error:
            if getattr(error.__cause__,'sqlstate',None)!='23514':raise RuntimeError('Unexpected closure denial') from None
        else:raise RuntimeError('Open cooperation financial closure was permitted')
        engagement.state='CANCELLED';engagement.closure_reason='PARTY_CANCELLATION'
        engagement.closed_at=database_now();engagement.version=2
        engagement.save(update_fields=['state','closure_reason','closed_at','version'])
        with connection.cursor() as cursor:
            cursor.execute('SELECT public.fcp_close_financial_obligations(%s)',[engagement.pk])
        debt=RefundObligation.objects.get(charge_event=event)
        if debt.state!='PENDING' or debt.amount_irr!=1000000:
            raise RuntimeError('Runtime closure did not preserve full durable debt')
        try:
            with transaction.atomic():RefundObligation.objects.filter(pk=debt.pk).update(amount_irr=500000)
        except IntegrityError as error:
            if getattr(error.__cause__,'sqlstate',None)!='23514':raise RuntimeError('Unexpected obligation denial') from None
        else:raise RuntimeError('Refund amount mutation was permitted')
        refund_fact=MockTransaction.objects.create(kind='REFUND',merchant_request_key=debt.provider_request_key,
            parent_charge=fact,invoice_reference=invoice.pk,amount_irr=1000000,status='SUCCESS',scenario='SUCCESS',confirmed_at=database_now())
        refund_event=ProviderEvent.objects.create(provider_transaction_id=refund_fact.pk,event_kind='REFUND_CONFIRMED',
            invoice=invoice,charge_event=event,amount_irr=1000000,provider_confirmed_at=refund_fact.confirmed_at)
        post_transfer(kind='REFUND_CONFIRMED',charge_event_id=event.pk,provider_event_id=refund_event.pk)
        debt.refresh_from_db()
        if debt.state!='CONFIRMED' or debt.confirmed_event_id!=refund_event.pk or financial_summary(engagement)['refunded_irr']!='1000000':
            raise RuntimeError('Runtime actual return did not confirm full obligation')
        with connection.cursor() as cursor:cursor.execute('SET CONSTRAINTS ALL IMMEDIATE')
        transaction.set_rollback(True)
    if before!={model._meta.label:model.objects.count() for model in fixture_models}:
        raise RuntimeError('Rolled-back SQL fixtures changed persisted row counts')
    return {'runtime_role':'fcp_app','marked_target':EXPECTED['database'],'sql_mutations_denied':denied,
        'orm_updates_denied':orm_denied,'narrow_posting_actual_success':True,'deferred_constraints_checked':True,
        'refund_obligation_identity_denied':True,'refund_obligation_actual_full_return':True,
        'closure_helper_open_guard_denied':True,'closure_helper_runtime_success':True,
        'runtime_mock_scenario_rebinding_denied':True,
        'all_fixture_rows_rolled_back':True,'scope':'Runtime financial SQL/ORM permissions; not public payment or operational backup acceptance'}


if __name__=='__main__':
    try:print(json.dumps(main(),sort_keys=True))
    except Exception as error:
        print(json.dumps({'verification':'failed','error_class':type(error).__name__}))
        sys.exit(1)

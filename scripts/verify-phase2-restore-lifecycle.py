"""Golden lifecycle component cases in a NEW unready restore DB.

Uses real PostgreSQL guards/finance; the signed source views are explicit test
fixtures, not a claim of a live original-source export or real elapsed days.
"""
import copy,hashlib,hmac,json,os,sys
from datetime import timedelta
from pathlib import Path
from uuid import uuid4
sys.path.insert(0,'/app')
import django
django.setup()
from django.db import connection,transaction
from apps.assessments.backups import canonical_json
from apps.assessments.privacy import current_privacy_metadata
from apps.assessments.privacy_manifests import manifest_key,privacy_records,privacy_revision
from apps.assessments.restore_replay import apply_current_privacy,require_restore_target
from apps.accounts.services import create_public_account
from apps.admin_security.operators import VerifiedOperator
from apps.coaching.models import CoachOffering,ServicePackage
from apps.coaching.services import provision_demo_coach
from apps.engagements.services import submit_request
from apps.engagements.commands import database_now
from apps.engagements.models import Engagement
from apps.public_auth.sessions import create_session
from apps.finance.models import Invoice,MockTransaction,ProviderEvent,LedgerPosting,RefundObligation
from apps.assessments.backup_capture import database_fingerprint


def check(condition):
    if not condition:raise ValueError('LIFECYCLE_RESTORE_ASSERTION')


def guards():
    with connection.cursor() as cursor:
        cursor.execute("SELECT tgname,tgenabled FROM pg_trigger WHERE tgname IN ('engagement_guard','offering_capacity_guard') ORDER BY tgname")
        return cursor.fetchall()


def run_case(kind):
    coach=create_public_account(uuid4().hex+'@example.test','COACH');coach.display_name='Synthetic lifecycle Coach';coach.save(update_fields=['display_name'])
    offering=CoachOffering.objects.create(coach_profile=coach.coach_profile,capacity_limit=5,specialties=['TRAINING'])
    provision_demo_coach(user_id=coach.pk,operator=VerifiedOperator('controlled-lifecycle-fixture','provision_demo_coach'),request_key=uuid4())
    package=ServicePackage.objects.create(offering=offering,title='Synthetic day package',description='Synthetic terms',service_type='TRAINING',duration_days=30 if kind.startswith('source_active') else 1,price_irr=1000000,revision_count=0,is_available=True)
    athlete=create_public_account(uuid4().hex+'@example.test','ATHLETE');athlete.display_name='Synthetic lifecycle athlete';athlete.save(update_fields=['display_name'])
    session=create_session(athlete)
    submitted=submit_request(user=athlete,session_id=session.session.pk,request_key=uuid4(),data={
        'package_id':package.pk,'package_revision':package.revision,'offering_revision':CoachOffering.objects.get(pk=offering.pk).revision,
        'initial_assessment':{'age_years':25,'height_cm':'175','weight_kg':'72','goal':'Synthetic lifecycle fixture',
            'training_level':'BEGINNER','experience_text':'Synthetic beginner','training_location':'Synthetic home','equipment':['mat'],'available_days':[0]},
        'consent':{'confirmed':True,'notice_version':1,'scope':'INITIAL'}})
    engagement=Engagement.objects.get(pk=submitted['id']);now=database_now();requested=now-timedelta(days=4)
    # Fixture setup alone backdates this newly-created snapshot. The actual
    # replay below starts with BOTH ordinary guards enabled again.
    with transaction.atomic(),connection.cursor() as cursor:
        cursor.execute('ALTER TABLE engagements_engagement DISABLE TRIGGER engagement_guard')
        cursor.execute('ALTER TABLE coaching_coachoffering DISABLE TRIGGER offering_capacity_guard')
        cursor.execute('UPDATE engagements_engagement SET requested_at=%s,response_due_at=%s WHERE id=%s',[requested,requested+timedelta(hours=72),engagement.pk])
        if kind in ('accepted_late_cancellation','source_active_from_accepted'):
            cursor.execute("UPDATE engagements_engagement SET state='ACCEPTED',accepted_at=%s,payment_due_at=%s WHERE id=%s",[now-timedelta(days=3),now-timedelta(days=1),engagement.pk])
            Invoice.objects.create(engagement=engagement,amount_irr=1000000)
            cursor.execute('UPDATE coaching_coachoffering SET occupied_count=1 WHERE id=%s',[offering.pk])
        cursor.execute('SET CONSTRAINTS ALL IMMEDIATE')
        cursor.execute('ALTER TABLE engagements_engagement ENABLE TRIGGER engagement_guard')
        cursor.execute('ALTER TABLE coaching_coachoffering ENABLE TRIGGER offering_capacity_guard')
    state=current_privacy_metadata();source=next(row for row in state['engagements'] if row['id']==str(engagement.pk))
    closed=now-timedelta(days=2 if 'late_cancellation' in kind else 1)
    terminal='PAYMENT_EXPIRED' if kind=='requested_payment_expired' else 'UNFULFILLED' if kind=='requested_unfulfilled' else 'CANCELLED'
    reason='PAYMENT_DEADLINE' if terminal=='PAYMENT_EXPIRED' else 'TERM_UNFULFILLED' if terminal=='UNFULFILLED' else 'ATHLETE_WITHDRAWAL' if kind=='requested_late_cancellation' else 'PARTY_CANCELLATION'
    source.update(state=terminal,closed_at=closed.isoformat(timespec='microseconds'),closure_reason=reason)
    if terminal=='PAYMENT_EXPIRED':source['payment_due_at']=source['closed_at']
    if terminal=='UNFULFILLED':source['ends_at']=source['closed_at']
    if kind.startswith('source_active'):
        source.update(state='ACTIVE',closed_at=None,closure_reason='',payment_due_at=(now-timedelta(days=1)).isoformat(),ends_at=(now+timedelta(days=28)).isoformat())
        closed=now-timedelta(days=1)
    deletions,revocations=privacy_records(state)
    claims={'manifest_version':1,'source_environment_id':'fcp-p2-test','target_environment_id':os.environ['FCP_RESTORE_TARGET_ID'],
        'checkpoint_id':os.environ['FCP_RESTORE_CHECKPOINT_ID'],'checkpoint_digest':os.environ['FCP_RESTORE_CHECKPOINT_DIGEST'],
        'generated_at':state['captured_at'],'privacy_revision':privacy_revision(state,deletions,revocations),
        'deletions':deletions,'private_access_revocations':revocations,'state':state}
    document={'key_id':'privacy-manifest-v1','claims':claims,'hmac_sha256':hmac.new(manifest_key(),canonical_json(claims),hashlib.sha256).hexdigest()}
    if kind=='failure_after_mutation':
        # External PostgreSQL boundary fault AFTER closure/counter mutation,
        # before the helper re-enables guards. No internal behavior is mocked.
        name='restore_component_failure_'+uuid4().hex
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE FUNCTION {name}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic restore fault' USING ERRCODE='23514'; END $$")
            cursor.execute(f"CREATE TRIGGER {name} BEFORE INSERT ON security_audit_event FOR EACH ROW WHEN (NEW.action='P2_RESTORE_PRIVACY_CLOSED') EXECUTE FUNCTION {name}()")
        before_hash=database_fingerprint();rejected=False;injected=False
        try:
            try:apply_current_privacy(document,current_state=state)
            except Exception as error:
                rejected=True;cause=getattr(error,'__cause__',None);diagnostic=getattr(cause,'diag',None)
                injected=(getattr(cause,'sqlstate',None)=='23514' and getattr(diagnostic,'message_primary',None)=='Synthetic restore fault' and name in (getattr(diagnostic,'context','') or ''))
            check(rejected and injected and database_fingerprint()==before_hash)
            check(guards()==[('engagement_guard','O'),('offering_capacity_guard','O')])
            check(not Path('/restore/readiness.json').exists())
        finally:
            with connection.cursor() as cursor:
                cursor.execute(f'DROP TRIGGER {name} ON security_audit_event')
                cursor.execute(f'DROP FUNCTION {name}()')
        return {'case':kind,'fault_rejected':True,'injected_fault_observed':True,'all_rows_unchanged':True,'both_guards_enabled':True,'readiness_absent':True}
    before=(MockTransaction.objects.count(),ProviderEvent.objects.count(),LedgerPosting.objects.count(),RefundObligation.objects.count())
    engagement.refresh_from_db();old_epoch=engagement.access_epoch
    result=apply_current_privacy(document,current_state=state)
    engagement.refresh_from_db();offering.refresh_from_db()
    check(engagement.closed_at==closed and engagement.state not in ('REQUESTED','ACCEPTED','ACTIVE'))
    check(engagement.access_epoch==old_epoch+1)
    check(engagement.activated_at is None)
    if kind.startswith('requested_'):check(engagement.accepted_at is None)
    check(offering.occupied_count==0)
    check(all(row.purge_due_at==closed+timedelta(days=30) for row in engagement.assessment_sections.all()))
    check(before==(MockTransaction.objects.count(),ProviderEvent.objects.count(),LedgerPosting.objects.count(),RefundObligation.objects.count()))
    repeated=apply_current_privacy(document,current_state=state);check(repeated['closures_replayed']==0)
    check(guards()==[('engagement_guard','O'),('offering_capacity_guard','O')])
    # Normal guard must STILL reject an attempt to reopen the terminal row.
    denied=False
    try:
        with transaction.atomic():Engagement.objects.filter(pk=engagement.pk).update(state='REQUESTED',closed_at=None,closure_reason='')
    except Exception:denied=True
    check(denied)
    return {'case':kind,'terminal_state':engagement.state,'terminal_reason':engagement.closure_reason,'source_still_active':kind.startswith('source_active'),'no_fabricated_activation':True,'capacity_released':True,'owner_retention_exact':True,'provider_and_ledger_unchanged':True,'retry_closures':repeated['closures_replayed'],'normal_guard_reopen_denied':True}


def main():
    target=require_restore_target();check(not Path('/restore/readiness.json').exists())
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_user,shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()")
        role,marker=cursor.fetchone();check(role=='fcp_migrator' and marker=='fcp-phase2-restore-v1:'+target+':'+os.environ['FCP_RESTORE_CHECKPOINT_DIGEST'])
    results=[]
    for case in ['requested_payment_expired','requested_unfulfilled','requested_late_cancellation','accepted_late_cancellation','source_active_from_requested','source_active_from_accepted','failure_after_mutation']:
        try:results.append(run_case(case))
        except Exception as error:results.append({'case':case,'result':'FAIL','error_type':type(error).__name__,
            'sqlstate':getattr(getattr(error,'__cause__',None),'sqlstate',None)})
    return {'cases':results,'all_passed':all(row.get('result')!='FAIL' for row in results),'ordinary_guards_after':guards(),'synthetic_rows_retained_only_in_owned_component_target':True}


if __name__=='__main__':
    result=main();print(json.dumps(result));raise SystemExit(0 if result['all_passed'] else 1)

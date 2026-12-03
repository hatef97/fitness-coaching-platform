"""Offline clone maintenance only; never a runtime lifecycle permission."""
from datetime import datetime
import os
from pathlib import Path
from django.conf import settings
from django.db import connection,transaction
from apps.engagements.services import close_engagement
from apps.engagements.commands import database_now
from apps.engagements.models import TERMINAL_STATES,ClosureReason
from apps.security_audit.services import record_business_event
from .backups import BackupUnavailable


def snapshot_terminal(engagement,outcome):
    # Acceptance/activation after the checkpoint were discarded with Mock
    # activity. Do not manufacture their dates or an unfunded activation.
    state=outcome['terminal_state']
    if (state=='PAYMENT_EXPIRED' and engagement.accepted_at is None) or (state=='UNFULFILLED' and engagement.activated_at is None):
        return 'CANCELLED'
    return state


def checkpoint_expiry_matches(engagement):
    expiry={'RESPONSE_EXPIRED':('response_due_at','RESPONSE_DEADLINE'),
        'PAYMENT_EXPIRED':('payment_due_at','PAYMENT_DEADLINE'),'UNFULFILLED':('ends_at','TERM_UNFULFILLED')}.get(engagement.state)
    return expiry is not None and (engagement.closed_at,engagement.closure_reason)==(getattr(engagement,expiry[0]),expiry[1])


def close_snapshot(engagement,outcome):
    """Recover a privacy closure using its true source time, not restore time.

    The two replay-incompatible guards are suspended ONLY inside this offline
    clone owner's savepoint. All constraints, history and financial guards stay
    active; the original guards are enabled unchanged before commit/readiness.
    Failed savepoints roll back DDL as well as data. No permanent exception,
    migration, SQL function replacement or new runtime permission is introduced.
    """
    target=os.environ['FCP_RESTORE_TARGET_ID']
    database='fcp_p2_restore_'+target.removeprefix('fcp-p2-restore-')
    if (settings.SETTINGS_MODULE!='config.settings.phase2_restore_operator' or connection.settings_dict['NAME']!=database or
            Path(os.environ['FCP_RESTORE_READINESS_FILE']).exists() or not connection.in_atomic_block):raise BackupUnavailable()
    point=datetime.fromisoformat(outcome['effective_at'])
    if (outcome['terminal_state'] not in TERMINAL_STATES or outcome['reason_code'] not in ClosureReason.values or
            point.utcoffset() is None or not engagement.requested_at<=point<=database_now() or
            any(value is not None and value>point for value in (engagement.accepted_at,engagement.activated_at))):raise BackupUnavailable()
    with transaction.atomic(),connection.cursor() as cursor:
        cursor.execute("SELECT current_user,shobj_description(oid,'pg_database'),(SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid()) FROM pg_database WHERE datname=current_database()")
        role,marker,others=cursor.fetchone()
        if role!='fcp_migrator' or marker!='fcp-phase2-restore-v1:'+target+':'+os.environ['FCP_RESTORE_CHECKPOINT_DIGEST'] or others:raise BackupUnavailable()
        cursor.execute("SELECT tgname,tgenabled FROM pg_trigger WHERE tgname IN ('engagement_guard','offering_capacity_guard') ORDER BY tgname")
        if cursor.fetchall()!=[('engagement_guard','O'),('offering_capacity_guard','O')]:raise BackupUnavailable()
        cursor.execute('SET CONSTRAINTS ALL IMMEDIATE')
        cursor.execute('ALTER TABLE engagements_engagement DISABLE TRIGGER engagement_guard')
        cursor.execute('ALTER TABLE coaching_coachoffering DISABLE TRIGGER offering_capacity_guard')
        # Canonical financial closure writes its obligation after the terminal
        # row. Preserve that deferred invariant until all effects are present.
        cursor.execute('SET CONSTRAINTS ALL DEFERRED')
        state=snapshot_terminal(engagement,outcome)
        close_engagement(engagement,state=state,reason=outcome['reason_code'],closed_at=point)
        cursor.execute('UPDATE engagements_engagement SET access_epoch=access_epoch+1,updated_at=clock_timestamp() WHERE id=%s',[engagement.pk])
        engagement.refresh_from_db(fields=['access_epoch','updated_at'])
        # The disabled engagement trigger normally owns this derived counter.
        # Reconcile only this already-locked offering, before re-enabling it.
        cursor.execute("UPDATE coaching_coachoffering o SET occupied_count=(SELECT count(*) FROM engagements_engagement e WHERE e.offering_id=o.id AND e.state IN ('ACCEPTED','ACTIVE')) WHERE o.id=%s",[engagement.offering_id])
        record_business_event('RESTORE_PRIVACY_CLOSED',resource_kind='engagement',resource_id=engagement.pk,
            metadata={'state':outcome['terminal_state'],'reason_code':outcome['reason_code'],'revision':engagement.version})
        cursor.execute('SET CONSTRAINTS ALL IMMEDIATE')
        cursor.execute('ALTER TABLE engagements_engagement ENABLE TRIGGER engagement_guard')
        cursor.execute('ALTER TABLE coaching_coachoffering ENABLE TRIGGER offering_capacity_guard')

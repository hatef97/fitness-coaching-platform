"""Current privacy replay into a NEW offline synthetic checkpoint clone only."""
from datetime import datetime
import os

from django.conf import settings
from django.contrib.sessions.models import Session
from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import User,AthleteProfile
from apps.coaching.models import CoachOffering
from apps.engagements.commands import domain_transaction,database_now
from apps.engagements.models import Engagement,WorkItem,OPEN_STATES
from apps.engagements.services import expire_engagement_due
from apps.engagements.work import enqueue_work
from apps.public_auth.models import PublicSession,OTPChallenge
from .backups import BackupUnavailable
from .deletion import mark_deleted,retire_assessment_receipts
from .encryption import configured_cipher,ContentContext
from .models import AssessmentSection,ConsentGrant,Attachment
from .privacy_manifests import verify_current_manifest
from .schemas import assessment_schema
from .restore_closure import close_snapshot,snapshot_terminal,checkpoint_expiry_matches


def require_restore_target():
    target=os.environ.get('FCP_RESTORE_TARGET_ID','')
    suffix=target.removeprefix('fcp-p2-restore-')
    if (len(suffix)!=32 or any(c not in '0123456789abcdef' for c in suffix) or
            target!='fcp-p2-restore-'+suffix or
            settings.DATABASES['default']['NAME']!='fcp_p2_restore_'+suffix or
            os.environ.get('FCP_STORAGE_BUCKET')!=target or
            os.environ.get('FCP_DATA_ENVIRONMENT_ID')!='fcp-p2-test'):
        raise BackupUnavailable()
    return target


def source_maps(state):
    return {name:{row['id']:row for row in state[name]} for name in
        ('participants','athletes','offerings','engagements','sections','consents','attachments')}


@sensitive_variables()
def redact_field(section,deletion,*,cipher,source_consents,current):
    """Erase old versions; never erase independently re-entered new content."""
    field=deletion['scope']['field_code'];effective=datetime.fromisoformat(deletion['effective_deletion_at'])
    payloads={};needs_redaction=False
    for slot,revision in (('draft_payload',section.draft_revision),('shared_payload',section.shared_revision)):
        envelope=getattr(section,slot)
        if envelope is None:continue
        payload=cipher.decrypt_json(envelope,schema=assessment_schema(section.kind,section.engagement.service_type,partial=True),
            context=ContentContext(section.engagement_id,section.pk,section.kind,revision))
        payloads[slot]=payload
        if field not in payload:continue
        is_new=(slot=='draft_payload' and revision>=deletion['scope']['revision']) or (slot=='shared_payload' and any(
            grant['section_id']==str(section.pk) and grant['shared_revision']==revision and
            datetime.fromisoformat(grant['granted_at'])>effective for grant in source_consents))
        if not is_new:needs_redaction=True
    if needs_redaction:
        payload=payloads.get('draft_payload',payloads.get('shared_payload',{}))
        payload={key:value for key,value in payload.items() if key!=field}
        section.draft_revision=max(section.draft_revision+1,current['draft_revision'],deletion['scope']['revision'])
        section.draft_payload=cipher.encrypt_json(payload,schema=assessment_schema(section.kind,section.engagement.service_type,partial=True),
            context=ContentContext(section.engagement_id,section.pk,section.kind,section.draft_revision))
        section.shared_payload=None
    return needs_redaction


@sensitive_variables()
def apply_current_privacy(document,*,current_state):
    """No HTTP authority or external IO. Host supplies a direct live witness.

    The host must hold source maintenance, and the target must remain offline.
    The complete matched Mock checkpoint is retained; new canonical closure
    only creates the proper refund obligation against that checkpoint's funds.
    No newer provider receipt/ledger event is imported or invented.
    """
    target=require_restore_target()
    claims=verify_current_manifest(document,source_environment='fcp-p2-test',target_environment=target,
        checkpoint_id=os.environ['FCP_RESTORE_CHECKPOINT_ID'],checkpoint_digest=os.environ['FCP_RESTORE_CHECKPOINT_DIGEST'],
        current_state=current_state)
    state=claims['state'];maps=source_maps(state);cipher=configured_cipher()
    closed={row['engagement_id']:row for row in claims['private_access_revocations'] if row['cause']=='ENGAGEMENT_CLOSURE' and row['resource_type']=='engagement'}
    full={};fields={}
    for deletion in claims['deletions']:
        if deletion['resource_type']!='assessment_section':continue
        key=deletion['resource_id']
        if 'field_code' in deletion['scope']:fields.setdefault(key,[]).append(deletion)
        elif key not in full or deletion['effective_deletion_at']<full[key]['effective_deletion_at']:full[key]=deletion
    actor_ids=list(User.objects.values_list('pk',flat=True));purge_files=[];closure_count=0
    with domain_transaction(related_user_ids=actor_ids):
        offerings=list(CoachOffering.objects.select_for_update().order_by('pk'))
        engagements=list(Engagement.objects.select_for_update().order_by('pk'))
        sections=list(AssessmentSection.objects.select_for_update().select_related('engagement').order_by('pk'))
        grants=list(ConsentGrant.objects.select_for_update().order_by('pk'))
        files=list(Attachment.objects.select_for_update().order_by('pk'))
        for kind,rows in [('participants',User.objects.all()),('athletes',AthleteProfile.objects.all()),('offerings',offerings),
                ('engagements',engagements),('sections',sections),('consents',grants),('attachments',files)]:
            if any(str(row.pk) not in maps[kind] for row in rows):raise BackupUnavailable()
        for grant in grants:
            current=maps['consents'][str(grant.pk)]
            if current['revoked_at']:
                # Canonical closure may already have applied this same denial.
                grant.refresh_from_db()
                if grant.revoked_at is None:
                    grant.revoked_at=datetime.fromisoformat(current['revoked_at']);grant.revocation_reason=current['revocation_reason']
                    grant.save(update_fields=['revoked_at','revocation_reason'])
            elif grant.revoked_at is not None:
                engagement_id=maps['sections'][str(grant.section_id)]['engagement_id']
                outcome=closed.get(engagement_id)
                if outcome:
                    if (grant.revoked_at!=datetime.fromisoformat(outcome['effective_at']) or grant.revocation_reason!=outcome['reason_code']):raise BackupUnavailable()
                else:
                    parent=next(row for row in engagements if str(row.pk)==engagement_id)
                    if (not checkpoint_expiry_matches(parent) or grant.revoked_at!=parent.closed_at or
                            grant.revocation_reason!=parent.closure_reason):raise BackupUnavailable()
        for engagement in engagements:
            current=maps['engagements'][str(engagement.pk)]
            outcome=closed.get(str(engagement.pk))
            if outcome and engagement.state in OPEN_STATES:
                close_snapshot(engagement,outcome);closure_count+=1
            elif not outcome and engagement.state in OPEN_STATES:
                # A later source activation/payment was deliberately discarded.
                # Materialize this checkpoint's own elapsed deadline normally.
                expire_engagement_due(engagement,database_now())
                if engagement.state not in OPEN_STATES:closure_count+=1
            elif engagement.state not in OPEN_STATES:
                if outcome:
                    if (engagement.state,engagement.closure_reason,engagement.closed_at)!=(snapshot_terminal(engagement,outcome),outcome['reason_code'],datetime.fromisoformat(outcome['effective_at'])):
                        raise BackupUnavailable()
                elif current['state'] in OPEN_STATES:
                    if not checkpoint_expiry_matches(engagement):raise BackupUnavailable()
        # Retain the source file's exact immutable deletion marker before a
        # parent section deletion could assign its own (different) cutoff.
        for file in files:
            current=maps['attachments'][str(file.pk)]
            if current['deleted_at'] and file.deleted_at is None and file.state!='DELETED':
                file.state='DELETE_PENDING';file.deleted_at=datetime.fromisoformat(current['deleted_at'])
                file.save(update_fields=['state','deleted_at'])
        for section in sections:
            section.refresh_from_db();current=maps['sections'][str(section.pk)]
            if str(section.pk) in full:
                mark_deleted(section,effective_at=datetime.fromisoformat(full[str(section.pk)]['effective_deletion_at']))
                continue
            if section.deletion_effective_at is not None:continue
            for deletion in fields.get(str(section.pk),[]):
                if redact_field(section,deletion,cipher=cipher,source_consents=state['consents'],current=current):
                    scope={**deletion['scope'],'effective_deletion_at':deletion['effective_deletion_at'],'time_basis':deletion['time_basis']}
                    work=enqueue_work(kind='DELETE_SCOPE',dedupe_key=f"restore-field:{claims['checkpoint_id']}:{section.pk}:{deletion['scope']['field_code']}:{deletion['scope']['access_epoch']}",
                        resource_type='assessment_section',resource_id=section.pk,scope=scope,due_at=database_now())
                    work.state='DONE';work.completed_at=database_now();work.save(update_fields=['state','completed_at'])
                    retire_assessment_receipts(section)
            # Missing newer content is never replaced with a superseded body.
            if section.shared_revision<current['shared_revision']:section.shared_payload=None
            if section.draft_revision<current['draft_revision']:section.draft_payload=None
            section.shared_revision=max(section.shared_revision,current['shared_revision'])
            section.draft_revision=max(section.draft_revision,current['draft_revision'])
            section.access_epoch=max(section.access_epoch,current['access_epoch'])+1
            section.updated_at=database_now()
            section.save(update_fields=['shared_payload','draft_payload','shared_revision','draft_revision','access_epoch','updated_at'])
        for file in files:
            file.refresh_from_db();current=maps['attachments'][str(file.pk)]
            if (file.object_key!=current['object_key'] or str(file.object_generation)!=current['object_generation'] or
                    file.content_revision!=current['content_revision']):raise BackupUnavailable()
            if current['deleted_at'] or file.deleted_at:
                if file.state!='DELETED':
                    file.state='DELETE_PENDING';file.deleted_at=file.deleted_at or datetime.fromisoformat(current['deleted_at'])
                    file.access_epoch=max(file.access_epoch,current['access_epoch'])+1;file.updated_at=database_now()
                    file.save(update_fields=['state','deleted_at','access_epoch','updated_at'])
                    existing=WorkItem.objects.filter(dedupe_key='file:'+str(file.pk)).first()
                    if existing is None:
                        enqueue_work(kind='DELETE_SCOPE',dedupe_key='file:'+str(file.pk),resource_type='attachment',resource_id=file.pk,
                            scope={'section_id':str(file.section_id),'file_id':str(file.pk),'effective_deletion_at':file.deleted_at.isoformat(),'time_basis':'EXACT'},due_at=database_now())
                    elif existing.kind!='DELETE_SCOPE' or existing.resource_type!='attachment' or existing.resource_id!=file.pk:raise BackupUnavailable()
                purge_files.append(str(file.pk))
            else:
                section=AssessmentSection.objects.get(pk=file.section_id)
                if file.state=='SHARED' and (current['state']!='SHARED' or current['shared_revision']!=file.shared_revision or section.shared_payload is None):
                    file.state='READY';file.shared_revision=None
                file.access_epoch=max(file.access_epoch,current['access_epoch'])+1;file.updated_at=database_now()
                file.save(update_fields=['state','shared_revision','access_epoch','updated_at'])
        # Preserve current participation denials without restoring later product
        # activity. Canonical closures above already retain their effective time.
        for user in User.objects.order_by('pk'):
            current=maps['participants'][str(user.pk)]
            if user.is_active!=current['is_active']:
                user.is_active=current['is_active'];user.save(update_fields=['is_active'])
        for athlete in AthleteProfile.objects.order_by('pk'):
            current=maps['athletes'][str(athlete.pk)]
            athlete.participation_status=current['participation_status'];athlete.participation_epoch=max(athlete.participation_epoch,current['participation_epoch'])
            athlete.save(update_fields=['participation_status','participation_epoch'])
        for offering in offerings:
            current=maps['offerings'][str(offering.pk)]
            if offering.eligibility!=current['eligibility']:
                offering.eligibility=current['eligibility'];offering.save(update_fields=['eligibility'])
        # Original-source credentials/sessions never become valid clone proofs.
        PublicSession.objects.filter(revoked_at__isnull=True).update(revoked_at=database_now())
        OTPChallenge.objects.filter(consumed_at__isnull=True).update(consumed_at=database_now())
        Session.objects.all().delete()
        WorkItem.objects.filter(state='RUNNING').update(state='RETRY',due_at=database_now(),last_error_code='RESTORE_INTERRUPTED')
    return {'privacy_revision':claims['privacy_revision'],'closures_replayed':closure_count,'purge_files':purge_files,
        'matched_checkpoint_mock_state_retained':True,'post_checkpoint_synthetic_activity_discarded':True}

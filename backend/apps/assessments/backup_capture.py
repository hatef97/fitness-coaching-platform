"""Quiescent local checkpoint observations; no dump, publication or success claim."""
from datetime import datetime
import hashlib
from django.db import connection
from django.views.decorators.debug import sensitive_variables

from apps.engagements.models import Engagement
from .backups import BackupUnavailable,canonical_json
from .encryption import configured_cipher,ContentContext,ContentEncryptionError
from .models import AssessmentSection,Attachment
from .object_store import configured_maintenance_store,PrivateStorageUnavailable
from .privacy import current_privacy_metadata
from .privacy_manifests import privacy_records,privacy_revision
from .recovery import require_environment
from .schemas import assessment_schema


@sensitive_variables()
def database_fingerprint():
    """Hash all visible application/Mock/framework rows; never export their text.

    The host must first stop its named writers and inspect source connections.
    Before/after equality detects drift; it is not production snapshot isolation.
    """
    digest=hashlib.sha256()
    with connection.cursor() as cursor:
        tables=sorted(connection.introspection.table_names(cursor))
        for table in tables:
            digest.update(canonical_json(table))
            quoted=connection.ops.quote_name(table)
            cursor.execute(f'SELECT to_jsonb(t)::text FROM {quoted} t ORDER BY to_jsonb(t)::text')
            while rows:=cursor.fetchmany(100):
                for row in rows:digest.update(canonical_json(row[0]))
    return digest.hexdigest()


@sensitive_variables()
def field_excluded(section,scope,effective,consents):
    field=scope['field_code'];cipher=configured_cipher()
    for slot,revision in (('draft_payload',section.draft_revision),('shared_payload',section.shared_revision)):
        envelope=getattr(section,slot)
        if envelope is None:continue
        payload=cipher.decrypt_json(envelope,schema=assessment_schema(section.kind,section.engagement.service_type,partial=True),
            context=ContentContext(section.engagement_id,section.pk,section.kind,revision))
        if field not in payload:continue
        if slot=='draft_payload' and revision>=scope['revision']:continue
        # A subsequently re-entered/shared field is new explicitly consented
        # content, not a retained copy of the erased version.
        if slot=='shared_payload' and any(row['section_id']==str(section.pk) and row['shared_revision']==revision and
                datetime.fromisoformat(row['granted_at'])>effective for row in consents):continue
        return False
    return True


@sensitive_variables()
def capture_checkpoint_state(*,environment):
    """Called only by the stopped-writer operator workflow, never an HTTP view."""
    try:
        require_environment(environment)
        before=database_fingerprint()
        state=current_privacy_metadata();deletions,revocations=privacy_records(state)
        sections={str(row.pk):row for row in AssessmentSection.objects.select_related('engagement').all()}
        files={row.object_key:row for row in Attachment.objects.all()}
        if any(row.io_state!='SETTLED' for row in files.values()):raise BackupUnavailable()
        engagements={str(value) for value in Engagement.objects.values_list('pk',flat=True)}
        engagements.update(row['resource_id'] for row in deletions if row['resource_type']=='engagement')
        store=configured_maintenance_store();objects={};physical_keys=set()
        known_orphans={store.object_key(row['resource_id'],row['scope']['file_id']) for row in deletions if row['resource_type']=='engagement'}
        for engagement_id in sorted(engagements):
            parts,truncated=store.incomplete_keys(engagement_id,limit=500)
            if parts or truncated:raise BackupUnavailable()
            keys=set(store.list_keys(engagement_id,include_versions=True))
            physical_keys.update(keys)
            for key in sorted(keys):
                if key not in files and key not in known_orphans:raise BackupUnavailable()
                body=store.get(key)
                if body is not None:
                    if key in files and files[key].ciphertext_sha256 and hashlib.sha256(body).hexdigest()!=files[key].ciphertext_sha256:
                        raise BackupUnavailable()
                    objects[key]=body
        for key,row in files.items():
            if row.state in ('READY','SHARED','SUPERSEDED') and key not in objects:raise BackupUnavailable()
        coverage=[]
        for deletion in deletions:
            scope=deletion['scope'];effective=datetime.fromisoformat(deletion['effective_deletion_at'])
            if deletion['resource_type']=='assessment_section':
                section=sections[deletion['resource_id']]
                if 'field_code' in scope:
                    db_excluded=field_excluded(section,scope,effective,state['consents'])
                    # Optional fields have no derived file representation.
                    objects_excluded=True
                else:
                    db_excluded=section.draft_payload is None and section.shared_payload is None
                    objects_excluded=not any(row.object_key in physical_keys for row in files.values() if row.section_id==section.pk)
            else:
                key=store.object_key(deletion['resource_id'],scope['file_id']) if deletion['resource_type']=='engagement' else next(
                    row.object_key for row in files.values() if str(row.pk)==deletion['resource_id'])
                # File metadata has no recoverable private-file body.
                db_excluded=True;objects_excluded=key not in physical_keys
            coverage.append({**deletion,'effective_deletion_at':effective,'db_excluded':db_excluded,'objects_excluded':objects_excluded})
        after=database_fingerprint()
        if before!=after:raise BackupUnavailable()
        return {'state':state,'privacy_revision':privacy_revision(state,deletions,revocations),'objects':objects,
            'deletions':coverage,'database_fingerprint':before,'object_fingerprint':hashlib.sha256(canonical_json({
                key:hashlib.sha256(value).hexdigest() for key,value in sorted(objects.items())})).hexdigest()}
    except (ValueError,KeyError,TypeError,StopIteration,ContentEncryptionError,PrivateStorageUnavailable):raise BackupUnavailable() from None

"""Small authenticated operator export; signature alone is not currentness."""
import base64
from datetime import datetime,timedelta
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
from uuid import UUID
from types import SimpleNamespace
from django.views.decorators.debug import sensitive_variables

from .backups import BackupUnavailable
from .encryption import load_local_keys,ContentEncryptionError
from apps.engagements.policy import RETENTION_DAYS,OPEN_STATES,effective_lifecycle


def canonical(value):
    return json.dumps(value,ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(',',':')).encode('ascii')


@sensitive_variables()
def manifest_key():
    try:
        path=Path(os.environ['FCP_PRIVACY_MANIFEST_KEY_FILE']).resolve()
        excluded=[Path(os.environ[name]).resolve() for name in ('FCP_ASSESSMENT_KEY_FILE','FCP_BACKUP_KEY_FILE')]
        if os.environ.get('ADMIN_MFA_KEY_FILE'):excluded.append(Path(os.environ['ADMIN_MFA_KEY_FILE']).resolve())
        if path in excluded:raise ValueError()
        value=path.read_text(encoding='ascii').strip()
        if not re.fullmatch(r'[A-Za-z0-9_-]{43}',value):raise ValueError()
        key=base64.b64decode(value+'=',altchars=b'-_',validate=True)
        if len(key)!=32 or key in load_local_keys():raise ValueError()
        return key
    except (KeyError,ValueError,OSError,ContentEncryptionError):raise BackupUnavailable() from None


def identity(checkpoint_id,checkpoint_digest,source,target):
    if str(UUID(checkpoint_id))!=checkpoint_id or not re.fullmatch(r'[a-f0-9]{64}',checkpoint_digest):raise ValueError()
    if any(not isinstance(env,str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',env) for env in (source,target)):raise ValueError()


def deletion_records(state,closed,observed):
    records=[]
    for work in state['deletion_work']:
        scope=dict(work['scope'])
        effective=scope.pop('effective_deletion_at');basis=scope.pop('time_basis')
        point=datetime.fromisoformat(effective)
        if point.utcoffset() is None or basis not in ('EXACT','CONSERVATIVE_LOWER_BOUND'):raise BackupUnavailable()
        if set(scope)-{'section_id','file_id','field_code','revision','access_epoch'}:raise BackupUnavailable()
        if work['resource_type'] not in ('assessment_section','attachment','engagement'):raise BackupUnavailable()
        records.append({'resource_type':work['resource_type'],'resource_id':work['resource_id'],
            'scope':scope,'effective_deletion_at':point.isoformat(timespec='microseconds'),'time_basis':basis})
    for section in state['sections']:
        if section['deletion_effective_at'] and not any(row['resource_type']=='assessment_section' and row['resource_id']==section['id']
                and 'field_code' not in row['scope'] for row in records):
            records.append({'resource_type':'assessment_section','resource_id':section['id'],
                'scope':{'section_id':section['id'],'access_epoch':section['access_epoch']},
                'effective_deletion_at':section['deletion_effective_at'],'time_basis':'EXACT'})
    for file in state['attachments']:
        if file['deleted_at'] and not any(row['resource_type']=='attachment' and row['resource_id']==file['id'] for row in records):
            records.append({'resource_type':'attachment','resource_id':file['id'],
                'scope':{'section_id':file['section_id'],'file_id':file['id'],'access_epoch':file['access_epoch']},
                'effective_deletion_at':file['deleted_at'],'time_basis':'EXACT'})
    for section in state['sections']:
        parent=closed.get(section['engagement_id'])
        if parent is None:continue
        cutoff=datetime.fromisoformat(parent['closed_at'])+timedelta(days=RETENTION_DAYS)
        if cutoff>observed:continue
        if not any(row['resource_type']=='assessment_section' and row['resource_id']==section['id'] and 'field_code' not in row['scope']
                and datetime.fromisoformat(row['effective_deletion_at'])<=cutoff for row in records):
            records.append({'resource_type':'assessment_section','resource_id':section['id'],
                'scope':{'section_id':section['id'],'access_epoch':section['access_epoch']},
                'effective_deletion_at':cutoff.isoformat(timespec='microseconds'),'time_basis':'EXACT'})
    return sorted(records,key=lambda row:canonical(row))


def privacy_records(state):
    """Derive revocation scopes without medical bodies or immutable value copies."""
    if type(state['version']) is not int or state['version']!=1:raise BackupUnavailable()
    observed=datetime.fromisoformat(state['captured_at'])
    if observed.utcoffset() is None:raise BackupUnavailable()
    closed={}
    for row in state['engagements']:
        values={key:(datetime.fromisoformat(row[key]) if row[key] else None) for key in ('response_due_at','payment_due_at','ends_at','closed_at')}
        terminal,point,reason=effective_lifecycle(SimpleNamespace(**values,state=row['state'],closure_reason=row['closure_reason']),observed)
        if terminal not in OPEN_STATES:
            if point is None:raise BackupUnavailable()
            closed[row['id']]={**row,'state':terminal,'closed_at':point.isoformat(timespec='microseconds'),'closure_reason':reason}
    deletions=deletion_records(state,closed,observed)
    sections={row['id']:row for row in state['sections']}
    athletes={row['id']:row for row in state['athletes']}
    offerings={row['id']:row for row in state['offerings']}
    revoked=[]
    for row in closed.values():
        revoked.append({'cause':'ENGAGEMENT_CLOSURE','engagement_id':row['id'],'resource_type':'engagement','resource_id':row['id'],
            'effective_at':row['closed_at'],'revision':row['version'],'terminal_state':row['state'],'reason_code':row['closure_reason']})
        if row['closure_reason'] in ('ATHLETE_INACTIVE','COACH_INACTIVE','COACH_ELIGIBILITY_REVOKED','UNDERAGE_DISCOVERED'):
            actor=athletes[row['athlete_profile_id']]['user_id'] if row['closure_reason'] in ('ATHLETE_INACTIVE','UNDERAGE_DISCOVERED') else offerings[row['offering_id']]['coach_profile__user_id']
            revoked.append({'cause':'PARTICIPATION_ELIGIBILITY_LOSS','reason_code':row['closure_reason'],'actor_id':actor,
                'engagement_id':row['id'],'resource_type':'engagement','resource_id':row['id'],
                'effective_at':row['closed_at'],'revision':row['version']})
    for grant in state['consents']:
        if grant['revoked_at'] is None:continue
        section=sections[grant['section_id']];engagement_id=section['engagement_id']
        if grant['revocation_reason']=='SUPERSEDED':cause='SUPERSEDED_ASSESSMENT_VERSION'
        elif grant['revocation_reason'] in ('SENSITIVE_CONSENT_WITHDRAWN','ESSENTIAL_CONSENT_WITHDRAWN'):cause='CONSENT_WITHDRAWAL'
        elif grant['revocation_reason'] in ('ASSESSMENT_DELETED','OPTIONAL_FIELD_DELETED'):cause='EXPLICIT_DELETION'
        elif engagement_id in closed:cause='ENGAGEMENT_CLOSURE'
        else:raise BackupUnavailable()
        revoked.append({'cause':cause,'engagement_id':engagement_id,'resource_type':'consent','resource_id':grant['id'],
            'section_id':grant['section_id'],'recipient_offering_id':grant['recipient_offering_id'],
            'revision':grant['shared_revision'],'access_epoch':section['access_epoch'],'effective_at':grant['revoked_at']})
    attachments={row['id']:row for row in state['attachments']}
    for deletion in deletions:
        resource_type=deletion['resource_type'];resource_id=deletion['resource_id']
        if resource_type=='assessment_section':engagement_id=sections[resource_id]['engagement_id']
        elif resource_type=='attachment':engagement_id=sections[attachments[resource_id]['section_id']]['engagement_id']
        else:
            engagement_id=resource_id;resource_type='attachment';resource_id=deletion['scope']['file_id']
        retention_parent=closed.get(engagement_id)
        retention_due=(datetime.fromisoformat(retention_parent['closed_at'])+timedelta(days=RETENTION_DAYS)) if retention_parent else None
        cause='RETENTION_EXPIRY' if retention_due and datetime.fromisoformat(deletion['effective_deletion_at'])==retention_due else 'EXPLICIT_DELETION'
        revoked.append({'cause':cause,'engagement_id':engagement_id,'resource_type':resource_type,'resource_id':resource_id,
            'scope':deletion['scope'],'effective_at':deletion['effective_deletion_at']})
    return deletions,sorted(revoked,key=lambda row:canonical(row))


def privacy_revision(state,deletions,revocations):
    return hashlib.sha256(canonical({'state':{k:v for k,v in state.items() if k!='captured_at'},
        'deletions':deletions,'private_access_revocations':revocations})).hexdigest()


@sensitive_variables()
def export_current_manifest(*,checkpoint_id,checkpoint_digest,target_environment):
    from .privacy import current_privacy_metadata
    try:
        state=current_privacy_metadata()
        identity(checkpoint_id,checkpoint_digest,state['environment'],target_environment)
        deletions,revocations=privacy_records(state)
        claims={'manifest_version':1,'source_environment_id':state['environment'],'target_environment_id':target_environment,
            'checkpoint_id':checkpoint_id,'checkpoint_digest':checkpoint_digest,'generated_at':state['captured_at'],
            'privacy_revision':privacy_revision(state,deletions,revocations),'deletions':deletions,
            'private_access_revocations':revocations,'state':state}
        return {'key_id':'privacy-manifest-v1','claims':claims,'hmac_sha256':hmac.new(manifest_key(),canonical(claims),hashlib.sha256).hexdigest()}
    except (KeyError,TypeError,ValueError,OverflowError):raise BackupUnavailable() from None


@sensitive_variables()
def verify_current_manifest(document,*,source_environment,target_environment,checkpoint_id,checkpoint_digest,current_state):
    """current_state MUST come from the identified live source, never old backup.

    The later operator workflow obtains this witness directly. A caller-supplied
    checkbox/file timestamp is not an independent current-state observation.
    """
    try:
        identity(checkpoint_id,checkpoint_digest,source_environment,target_environment)
        if set(document)!={'key_id','claims','hmac_sha256'} or document['key_id']!='privacy-manifest-v1':raise ValueError()
        claims=document['claims']
        if set(claims)!={'manifest_version','source_environment_id','target_environment_id','checkpoint_id','checkpoint_digest',
                'generated_at','privacy_revision','deletions','private_access_revocations','state'} or type(claims['manifest_version']) is not int or claims['manifest_version']!=1:raise ValueError()
        expected=hmac.new(manifest_key(),canonical(claims),hashlib.sha256).hexdigest()
        if not isinstance(document['hmac_sha256'],str) or not hmac.compare_digest(expected,document['hmac_sha256']):raise ValueError()
        if (claims['source_environment_id'],claims['target_environment_id'],claims['checkpoint_id'],claims['checkpoint_digest'])!=(
                source_environment,target_environment,checkpoint_id,checkpoint_digest):raise ValueError()
        if claims['generated_at']!=claims['state']['captured_at']:raise ValueError()
        generated=datetime.fromisoformat(claims['generated_at']);current=datetime.fromisoformat(current_state['captured_at'])
        if generated.utcoffset() is None or current.utcoffset() is None or generated>current:raise ValueError()
        deletions,revocations=privacy_records(claims['state'])
        if claims['deletions']!=deletions or claims['private_access_revocations']!=revocations:raise ValueError()
        if claims['privacy_revision']!=privacy_revision(claims['state'],deletions,revocations):raise ValueError()
        live_deletions,live_revocations=privacy_records(current_state)
        if current_state['environment']!=source_environment or claims['privacy_revision']!=privacy_revision(current_state,live_deletions,live_revocations):raise ValueError()
        return claims
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError):raise BackupUnavailable() from None

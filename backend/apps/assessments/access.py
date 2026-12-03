"""Authorize every new application file request, never redirect to storage.

Bounded bytes are fetched outside the transaction, then authority is rechecked
before releasing them. An authorized response may finish after later revocation;
neither already transmitted bytes nor recipient downloads can be recalled.
"""
from datetime import timedelta
import hashlib
import json
from threading import BoundedSemaphore
from urllib.parse import urlencode

from django.views.decorators.debug import sensitive_variables

from apps.accounts.services import public_account_eligible
from apps.coaching.services import public_offerings
from apps.engagements.commands import CommandError,database_now
from apps.engagements.services import effective_lifecycle
from apps.security_audit.services import record_business_event
from .files import owned_attachment,retained_owner_guard,party_ids
from .models import Attachment
from .services import assessment_reader
from .encryption import configured_cipher,ContentContext,ContentEncryptionError
from .object_store import configured_object_store,PrivateStorageUnavailable
from .file_grants import FileGrantContext,FILE_GRANT_SECONDS,issue_file_grant,verify_file_grant

_downloads=BoundedSemaphore(1)


def associated_file(user,file_id):
    file=Attachment.objects.select_related('section__engagement__athlete_profile__user',
        'section__engagement__offering__coach_profile__user').filter(pk=file_id).first()
    if file is None:raise CommandError('NOT_FOUND',404)
    engagement=file.section.engagement
    if not ((user.account_category=='ATHLETE' and engagement.athlete_profile.user_id==user.pk) or
            (user.account_category=='COACH' and engagement.offering.coach_profile.user_id==user.pk)):
        raise CommandError('NOT_FOUND',404)
    return file


def current_file(user,file_id):
    file=associated_file(user,file_id);section=file.section;engagement=section.engagement
    if section.deletion_effective_at or file.deleted_at or file.state not in ('READY','SHARED') or file.io_state!='SETTLED':
        raise CommandError('FILE_ACCESS_ENDED',403)
    if user.account_category=='ATHLETE':
        owned_attachment(user,file_id);retained_owner_guard(engagement)
    else:
        coach_engagement_guard(engagement)
        if (file.state!='SHARED' or file.shared_revision!=section.shared_revision or
                not section.consent_grants.filter(shared_revision=section.shared_revision,
                    recipient_offering_id=engagement.offering_id,revoked_at__isnull=True).exists()):
            raise CommandError('FILE_ACCESS_ENDED',403)
    return file


def coach_engagement_guard(engagement):
    if (effective_lifecycle(engagement,database_now())[0]!='ACTIVE' or
            not public_account_eligible(engagement.athlete_profile.user) or
            engagement.athlete_profile.participation_status!='ADULT_DECLARED' or
            not public_offerings().filter(pk=engagement.offering_id).exists()):
        raise CommandError('FILE_ACCESS_ENDED',403)


def coach_files(*,user,session_id,engagement_id):
    from apps.engagements.services import own_engagement
    from .files import file_projection
    if user.account_category!='COACH':raise CommandError('ROLE_FORBIDDEN',403)
    selected=own_engagement(user,engagement_id)
    with assessment_reader(user_id=user.pk,session_id=session_id,related_user_ids=party_ids(selected)) as context:
        if context.actor.account_category!='COACH':raise CommandError('ROLE_FORBIDDEN',403)
        engagement=own_engagement(context.actor,engagement_id);coach_engagement_guard(engagement)
        items=[]
        for candidate in Attachment.objects.filter(section__engagement_id=engagement_id,state='SHARED').order_by('created_at','id'):
            try:file=current_file(context.actor,candidate.pk)
            except CommandError as error:
                if error.code=='FILE_ACCESS_ENDED':continue
                raise
            items.append(file_projection(file))
        # Only authorized shared metadata; private drafts/deletion/retained quota
        # must not leak through aggregate counts or byte totals.
        return {'items':items,'quota':{'retained_count':len(items),'retained_bytes':sum(f['size_bytes'] for f in items),
            'reserved_bytes':0,'max_count':10,'max_bytes':52428800}}


def coach_file_status(*,user,session_id,file_id):
    from .files import file_projection
    selected=associated_file(user,file_id)
    with assessment_reader(user_id=user.pk,session_id=session_id,related_user_ids=party_ids(selected.section.engagement)) as context:
        file=current_file(context.actor,file_id)
        return {**file_projection(file),'deletion_status':'NOT_REQUESTED','physical_verified_at':None}


def grant_context(user,session_id,file):
    return FileGrantContext(user.pk,session_id,file.pk,file.access_epoch,
        file.section.shared_revision,file.section.access_epoch,file.section.engagement.access_epoch,
        effective_lifecycle(file.section.engagement,database_now())[0])


@sensitive_variables()
def create_file_grant(*,user,session_id,file_id):
    selected=associated_file(user,file_id)
    with assessment_reader(user_id=user.pk,session_id=session_id,related_user_ids=party_ids(selected.section.engagement)) as context:
        file=current_file(context.actor,file_id)
        ticket=issue_file_grant(grant_context(context.actor,session_id,file))
        return {'download_url':f'/api/v1/assessment-files/{file.pk}/content/?'+urlencode({'grant':ticket}),
            'expires_at':database_now()+timedelta(seconds=FILE_GRANT_SECONDS)}


@sensitive_variables()
def read_file(*,user,session_id,file_id,ticket):
    selected=associated_file(user,file_id);parties=party_ids(selected.section.engagement)
    with assessment_reader(user_id=user.pk,session_id=session_id,related_user_ids=parties) as context:
        file=current_file(context.actor,file_id)
        verify_file_grant(ticket,grant_context(context.actor,session_id,file))
    if not _downloads.acquire(blocking=False):raise CommandError('FILE_SERVICE_UNAVAILABLE',503)
    try:
        encrypted=configured_object_store().get(file.object_key)
        if encrypted is None or hashlib.sha256(encrypted).hexdigest()!=file.ciphertext_sha256:
            raise PrivateStorageUnavailable()
        try:envelope=json.loads(encrypted)
        except (ValueError,UnicodeError):raise ContentEncryptionError() from None
        if not isinstance(envelope,dict) or envelope.get('kid')!=file.encryption_kid or envelope.get('nonce')!=file.nonce:
            raise ContentEncryptionError()
        content=configured_cipher().decrypt_file(envelope,context=ContentContext(
            file.section.engagement_id,file.section_id,'SENSITIVE',file.content_revision,file.pk))
        if len(content)!=file.plaintext_bytes:raise ContentEncryptionError()
        with assessment_reader(user_id=user.pk,session_id=session_id,related_user_ids=parties) as context:
            current=current_file(context.actor,file_id)
            verify_file_grant(ticket,grant_context(context.actor,session_id,current))
            record_business_event('FILE_ACCESSED',actor=context.actor,resource_kind='attachment',resource_id=current.pk,
                metadata={'section_id':current.section_id,'file_id':current.pk,'revision':current.shared_revision or current.content_revision})
        return content,file.media_type
    finally:_downloads.release()

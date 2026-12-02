import uuid

from django.db import models
from django.db.models.functions import Now


class SectionKind(models.TextChoices):
    INITIAL = 'INITIAL'
    SENSITIVE = 'SENSITIVE'


class AssessmentSection(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    engagement = models.ForeignKey('engagements.Engagement', on_delete=models.PROTECT, related_name='assessment_sections')
    kind = models.CharField(max_length=12, choices=SectionKind.choices)
    schema_version = models.PositiveIntegerField(default=1)
    draft_payload = models.JSONField(null=True)
    shared_payload = models.JSONField(null=True)
    draft_revision = models.PositiveBigIntegerField(default=0)
    shared_revision = models.PositiveBigIntegerField(default=0)
    access_epoch = models.PositiveBigIntegerField(default=0)
    deletion_effective_at = models.DateTimeField(null=True)
    purge_due_at = models.DateTimeField(null=True)
    updated_at = models.DateTimeField(default=Now, db_default=Now())

    class Meta:
        constraints = [models.UniqueConstraint(fields=['engagement','kind'], name='assessment_one_section_kind'),
            models.CheckConstraint(condition=models.Q(kind__in=SectionKind.values), name='assessment_kind_valid'),
            models.CheckConstraint(condition=models.Q(schema_version=1), name='assessment_schema_v1'),
            models.CheckConstraint(condition=(models.Q(deletion_effective_at__isnull=True) |
                models.Q(draft_payload__isnull=True, shared_payload__isnull=True)), name='assessment_deleted_payload_absent')]
        indexes = [models.Index(fields=['purge_due_at'], condition=models.Q(purge_due_at__isnull=False), name='assessment_purge_due_idx')]


class ConsentGrant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    section = models.ForeignKey(AssessmentSection, on_delete=models.PROTECT, related_name='consent_grants')
    shared_revision = models.PositiveBigIntegerField()
    recipient_offering = models.ForeignKey('coaching.CoachOffering', on_delete=models.PROTECT, related_name='received_consents')
    purpose = models.CharField(max_length=32, choices=[('INITIAL_REVIEW_THROUGH_ACTIVE','INITIAL_REVIEW_THROUGH_ACTIVE'),('ACTIVE_COACHING','ACTIVE_COACHING')])
    notice_version = models.PositiveIntegerField(default=1)
    scope_code = models.CharField(max_length=32, default='ENGAGEMENT_CURRENT_SECTION')
    granted_at = models.DateTimeField(default=Now, db_default=Now())
    revoked_at = models.DateTimeField(null=True)
    revocation_reason = models.CharField(max_length=32, blank=True, default='')

    class Meta:
        constraints = [models.UniqueConstraint(fields=['section'], condition=models.Q(revoked_at__isnull=True), name='consent_one_current_grant'),
            models.CheckConstraint(condition=models.Q(shared_revision__gt=0, notice_version=1, scope_code='ENGAGEMENT_CURRENT_SECTION'), name='consent_version_scope_valid'),
            models.CheckConstraint(condition=(models.Q(revoked_at__isnull=True, revocation_reason='') |
                (models.Q(revoked_at__isnull=False) & ~models.Q(revocation_reason=''))), name='consent_revocation_consistent')]
        indexes = [models.Index(fields=['section','shared_revision'], name='consent_section_revision_idx'),
            models.Index(fields=['recipient_offering','granted_at','id'], name='consent_recipient_idx')]


class Attachment(models.Model):
    """One immutable ciphertext generation; retained budgets include pending IO."""
    STATES=['STAGED','READY','SHARED','SUPERSEDED','DELETE_PENDING','DELETED','FAILED']
    IO_STATES=['STAGED','UPLOADING','UNCERTAIN','SETTLED']
    MEDIA_TYPES=['image/jpeg','image/png','application/pdf']
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    section=models.ForeignKey(AssessmentSection,on_delete=models.PROTECT,related_name='attachments')
    content_revision=models.PositiveBigIntegerField()
    # Upload revision is immutable AEAD identity. A later explicitly consented
    # shared revision is separate, because drafts can be saved more than once.
    shared_revision=models.PositiveBigIntegerField(null=True)
    state=models.CharField(max_length=24,choices=[(v,v) for v in STATES],default='STAGED')
    media_type=models.CharField(max_length=32,choices=[(v,v) for v in MEDIA_TYPES])
    reserved_bytes=models.PositiveIntegerField()
    io_state=models.CharField(max_length=16,choices=[(v,v) for v in IO_STATES],default='STAGED')
    plaintext_bytes=models.PositiveIntegerField(null=True)
    object_key=models.CharField(max_length=200,unique=True)
    object_generation=models.UUIDField(default=uuid.uuid4,editable=False)
    encryption_kid=models.CharField(max_length=32,null=True)
    nonce=models.CharField(max_length=24,null=True)
    ciphertext_sha256=models.CharField(max_length=64,null=True)
    access_epoch=models.PositiveBigIntegerField(default=0)
    upload_digest=models.CharField(max_length=64,null=True)
    reservation_due_at=models.DateTimeField()
    deleted_at=models.DateTimeField(null=True)
    physical_verified_at=models.DateTimeField(null=True)
    created_at=models.DateTimeField(default=Now,db_default=Now())
    updated_at=models.DateTimeField(default=Now,db_default=Now())

    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(state__in=['STAGED','READY','SHARED','SUPERSEDED','DELETE_PENDING','DELETED','FAILED']),name='attachment_state_valid'),
            models.CheckConstraint(condition=models.Q(io_state__in=['STAGED','UPLOADING','UNCERTAIN','SETTLED']),name='attachment_io_valid'),
            models.CheckConstraint(condition=models.Q(media_type__in=['image/jpeg','image/png','application/pdf']),name='attachment_media_valid'),
            models.CheckConstraint(condition=models.Q(content_revision__gt=0),name='attachment_revision_positive'),
            models.CheckConstraint(condition=models.Q(shared_revision__isnull=True)|models.Q(shared_revision__gt=0),name='attachment_shared_revision'),
            models.CheckConstraint(condition=models.Q(reserved_bytes__lte=10485760),name='attachment_size_max'),
            models.CheckConstraint(condition=(models.Q(state='DELETED',reserved_bytes=0,plaintext_bytes__isnull=True,
                io_state='SETTLED',deleted_at__isnull=False,physical_verified_at__isnull=False,encryption_kid__isnull=True,
                nonce__isnull=True,ciphertext_sha256__isnull=True,upload_digest__isnull=True,shared_revision__isnull=True)|
                (~models.Q(state='DELETED')&models.Q(reserved_bytes__gt=0,plaintext_bytes__isnull=False,plaintext_bytes=models.F('reserved_bytes'),
                    physical_verified_at__isnull=True))),name='attachment_retained_budget'),
            models.CheckConstraint(condition=~models.Q(state='SHARED')|models.Q(shared_revision__isnull=False),name='attachment_shared_binding'),
            models.CheckConstraint(condition=~models.Q(state__in=['READY','SHARED','SUPERSEDED'])|models.Q(io_state='SETTLED',
                encryption_kid='data-v1',encryption_kid__isnull=False,nonce__isnull=False,ciphertext_sha256__isnull=False),name='attachment_ready_encrypted')]
        indexes=[models.Index(fields=['section','content_revision','state'],name='attachment_section_revision'),
            models.Index(fields=['state','reservation_due_at','id'],name='attachment_recovery_due'),
            models.Index(fields=['state','deleted_at','id'],name='attachment_delete_due')]

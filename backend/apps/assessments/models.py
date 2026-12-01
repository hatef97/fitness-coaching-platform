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

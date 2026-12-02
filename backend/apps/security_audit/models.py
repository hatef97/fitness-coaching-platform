import uuid

from django.conf import settings
from django.db import models


class Event(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    action = models.CharField(max_length=48)
    outcome = models.CharField(max_length=16)
    occurred_at = models.DateTimeField(auto_now_add=True)
    target = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL,
                               related_name="security_events")
    target_reference = models.UUIDField(null=True)
    operator_id = models.CharField(max_length=64, blank=True)
    unverified_operator_claim = models.CharField(max_length=64, blank=True)
    administrator_actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL,
                                            related_name="performed_security_events")
    correlation_id = models.UUIDField(default=uuid.uuid4)
    reason = models.CharField(max_length=240)
    actor_user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL,
        related_name="phase2_business_events")
    resource_kind = models.CharField(max_length=32, default="", blank=True)
    resource_reference = models.UUIDField(null=True)
    metadata = models.JSONField(default=dict)

    class Meta:
        indexes = [models.Index(fields=["occurred_at"], name="audit_occurred_idx"),
                   models.Index(fields=["target_reference", "occurred_at"], name="audit_target_time_idx")]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("Security events are append-only.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Security events are append-only.")


class BusinessAuditEvent(Event):
    """Admin projection identity only; shares the existing append-only table."""
    class Meta:
        proxy=True
        default_permissions=()
        verbose_name='رویداد غیرحساس فاز ۲'
        verbose_name_plural='رویدادهای غیرحساس فاز ۲'

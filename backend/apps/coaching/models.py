import uuid

from django.db import models
from django.db.models.functions import Now
from django.db.models.functions import Mod
from django.db.models.lookups import Exact


class CoachOffering(models.Model):
    class Eligibility(models.TextChoices):
        UNVERIFIED = "UNVERIFIED"
        DEMO_ELIGIBLE = "DEMO_ELIGIBLE"
        REVOKED = "REVOKED"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    coach_profile = models.OneToOneField("accounts.CoachProfile", on_delete=models.PROTECT, related_name="offering")
    introduction = models.TextField(blank=True, default="")
    specialties = models.JSONField(default=list)
    collaboration_conditions = models.TextField(blank=True, default="")
    eligibility = models.CharField(max_length=20, choices=Eligibility.choices, default=Eligibility.UNVERIFIED)
    provenance_code = models.CharField(max_length=32, blank=True, default="")
    provisioned_by = models.CharField(max_length=64, blank=True, default="")
    provisioned_at = models.DateTimeField(null=True)
    capacity_limit = models.PositiveIntegerField(default=0)
    occupied_count = models.PositiveIntegerField(default=0)
    revision = models.PositiveBigIntegerField(default=0)
    created_at = models.DateTimeField(default=Now, db_default=Now())
    updated_at = models.DateTimeField(default=Now, db_default=Now())

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(eligibility__in=["UNVERIFIED", "DEMO_ELIGIBLE", "REVOKED"]), name="offering_eligibility_valid"),
            models.CheckConstraint(condition=models.Q(occupied_count__lte=models.F("capacity_limit")), name="offering_occupancy_bounded"),
            models.CheckConstraint(condition=(~models.Q(eligibility="DEMO_ELIGIBLE") |
                (models.Q(provenance_code="DEMO_CONTROLLED", provisioned_at__isnull=False) & ~models.Q(provisioned_by=""))),
                name="offering_demo_provenance_present"),
        ]
        indexes = [models.Index(fields=["eligibility", "updated_at", "id"], name="offering_directory_idx")]


class ServicePackage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    offering = models.ForeignKey(CoachOffering, on_delete=models.PROTECT, related_name="packages")
    service_type = models.CharField(max_length=12, choices=[("TRAINING", "TRAINING"), ("NUTRITION", "NUTRITION")])
    title = models.CharField(max_length=160)
    description = models.TextField()
    duration_days = models.PositiveIntegerField()
    price_irr = models.BigIntegerField()
    revision_count = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=False)
    revision = models.PositiveBigIntegerField(default=0)
    created_at = models.DateTimeField(default=Now, db_default=Now())
    updated_at = models.DateTimeField(default=Now, db_default=Now())

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(service_type__in=["TRAINING", "NUTRITION"]), name="package_service_valid"),
            models.CheckConstraint(condition=models.Q(duration_days__gt=0), name="package_duration_positive"),
            models.CheckConstraint(condition=models.Q(price_irr__gt=0) & Exact(Mod("price_irr", 10), models.Value(0)), name="package_whole_toman_irr"),
        ]
        indexes = [models.Index(fields=["offering", "is_available", "service_type", "id"], name="package_available_idx")]

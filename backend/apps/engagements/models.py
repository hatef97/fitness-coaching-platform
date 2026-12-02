import uuid

from django.conf import settings
from django.db import models
from django.db.models.functions import Now


class CommandOperation(models.TextChoices):
    UPDATE_COACH_PROFILE = "UPDATE_COACH_PROFILE"
    PROVISION_COACH = "PROVISION_COACH"
    REVOKE_COACH = "REVOKE_COACH"
    CREATE_PACKAGE = "CREATE_PACKAGE"
    UPDATE_PACKAGE = "UPDATE_PACKAGE"
    UPDATE_CAPACITY = "UPDATE_CAPACITY"
    SUBMIT_REQUEST = "SUBMIT_REQUEST"
    ACCEPT_REQUEST = "ACCEPT_REQUEST"
    REJECT_REQUEST = "REJECT_REQUEST"
    WITHDRAW_REQUEST = "WITHDRAW_REQUEST"
    CANCEL_ENGAGEMENT = "CANCEL_ENGAGEMENT"
    EXPIRE_ENGAGEMENT = "EXPIRE_ENGAGEMENT"
    UPDATE_ASSESSMENT = "UPDATE_ASSESSMENT"
    SHARE_ASSESSMENT = "SHARE_ASSESSMENT"
    WITHDRAW_CONSENT = "WITHDRAW_CONSENT"
    DELETE_ASSESSMENT = "DELETE_ASSESSMENT"
    CREATE_PAYMENT = "CREATE_PAYMENT"
    VERIFY_PAYMENT = "VERIFY_PAYMENT"
    VERIFY_REFUND = "VERIFY_REFUND"
    CHANGE_ELIGIBILITY = "CHANGE_ELIGIBILITY"
    UPLOAD_ATTACHMENT = "UPLOAD_ATTACHMENT"
    DELETE_ATTACHMENT = "DELETE_ATTACHMENT"


class CommandReceipt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor_user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    operation = models.CharField(max_length=48, choices=CommandOperation.choices)
    request_key = models.UUIDField()
    request_hmac = models.CharField(max_length=64, null=True)
    resource_type = models.CharField(max_length=32)
    resource_id = models.UUIDField()
    status_code = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(default=Now, db_default=Now())

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["actor_user", "operation", "request_key"],
                nulls_distinct=False, name="command_actor_operation_key_unique"),
            models.CheckConstraint(condition=models.Q(operation__in=CommandOperation.values), name="command_operation_valid"),
            models.CheckConstraint(condition=models.Q(status_code__gte=200, status_code__lte=299), name="command_success_status"),
        ]
        indexes = [models.Index(fields=["resource_type", "resource_id"], name="command_resource_idx"),
                   models.Index(fields=["created_at"], name="command_created_idx")]


class WorkKind(models.TextChoices):
    EXPIRE_ENGAGEMENT = "EXPIRE_ENGAGEMENT"
    VERIFY_PAYMENT = "VERIFY_PAYMENT"
    REFUND = "REFUND"
    DELETE_SCOPE = "DELETE_SCOPE"
    EXPIRE_RETENTION = "EXPIRE_RETENTION"
    CLEAN_ORPHAN = "CLEAN_ORPHAN"
    CHECK_CONSISTENCY = "CHECK_CONSISTENCY"


class WorkState(models.TextChoices):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    RETRY = "RETRY"
    DONE = "DONE"
    BLOCKED = "BLOCKED"


class WorkItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kind = models.CharField(max_length=32, choices=WorkKind.choices)
    dedupe_key = models.CharField(max_length=160, unique=True)
    resource_type = models.CharField(max_length=32)
    resource_id = models.UUIDField()
    scope = models.JSONField(default=dict)
    state = models.CharField(max_length=16, choices=WorkState.choices, default=WorkState.PENDING)
    due_at = models.DateTimeField(default=Now, db_default=Now())
    attempts = models.PositiveIntegerField(default=0)
    last_error_code = models.CharField(max_length=48, blank=True)
    created_at = models.DateTimeField(default=Now, db_default=Now())
    updated_at = models.DateTimeField(default=Now, db_default=Now())
    completed_at = models.DateTimeField(null=True)

    class Meta:
        permissions=[('view_phase2_operational_audit','Can view Phase2 operational and non-sensitive audit status')]
        constraints = [
            models.CheckConstraint(condition=models.Q(kind__in=WorkKind.values), name="work_kind_valid"),
            models.CheckConstraint(condition=models.Q(state__in=WorkState.values), name="work_state_valid"),
            models.CheckConstraint(condition=(models.Q(state=WorkState.DONE, completed_at__isnull=False) |
                (~models.Q(state=WorkState.DONE) & models.Q(completed_at__isnull=True))), name="work_completion_consistent"),
        ]
        indexes = [models.Index(fields=["state", "due_at", "id"], name="work_pending_due_idx"),
                   models.Index(fields=["resource_type", "resource_id"], name="work_resource_idx")]


class EngagementState(models.TextChoices):
    REQUESTED = "REQUESTED"
    ACCEPTED = "ACCEPTED"
    ACTIVE = "ACTIVE"
    REJECTED = "REJECTED"
    RESPONSE_EXPIRED = "RESPONSE_EXPIRED"
    PAYMENT_EXPIRED = "PAYMENT_EXPIRED"
    CANCELLED = "CANCELLED"
    UNFULFILLED = "UNFULFILLED"


OPEN_STATES = ("REQUESTED", "ACCEPTED", "ACTIVE")
OCCUPIED_STATES = ("ACCEPTED", "ACTIVE")
TERMINAL_STATES = ("REJECTED", "RESPONSE_EXPIRED", "PAYMENT_EXPIRED", "CANCELLED", "UNFULFILLED")


class ClosureReason(models.TextChoices):
    ATHLETE_WITHDRAWAL = "ATHLETE_WITHDRAWAL"
    COACH_REJECTION = "COACH_REJECTION"
    PARTY_CANCELLATION = "PARTY_CANCELLATION"
    ESSENTIAL_CONSENT_WITHDRAWN = "ESSENTIAL_CONSENT_WITHDRAWN"
    ATHLETE_INACTIVE = "ATHLETE_INACTIVE"
    COACH_INACTIVE = "COACH_INACTIVE"
    COACH_ELIGIBILITY_REVOKED = "COACH_ELIGIBILITY_REVOKED"
    UNDERAGE_DISCOVERED = "UNDERAGE_DISCOVERED"
    RESPONSE_DEADLINE = "RESPONSE_DEADLINE"
    PAYMENT_DEADLINE = "PAYMENT_DEADLINE"
    TERM_UNFULFILLED = "TERM_UNFULFILLED"


class Engagement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    athlete_profile = models.ForeignKey("accounts.AthleteProfile", on_delete=models.PROTECT, related_name="engagements")
    offering = models.ForeignKey("coaching.CoachOffering", on_delete=models.PROTECT, related_name="engagements")
    package = models.ForeignKey("coaching.ServicePackage", on_delete=models.PROTECT, related_name="engagements")
    service_type = models.CharField(max_length=12, choices=[("TRAINING", "TRAINING"), ("NUTRITION", "NUTRITION")])
    state = models.CharField(max_length=24, choices=EngagementState.choices, default=EngagementState.REQUESTED)
    closure_reason = models.CharField(max_length=40, choices=ClosureReason.choices, blank=True, default="")
    commercial_snapshot = models.JSONField()
    price_irr = models.BigIntegerField()
    duration_days = models.PositiveIntegerField()
    revision_count = models.PositiveIntegerField()
    requested_at = models.DateTimeField()
    response_due_at = models.DateTimeField()
    accepted_at = models.DateTimeField(null=True)
    payment_due_at = models.DateTimeField(null=True)
    activated_at = models.DateTimeField(null=True)
    ends_at = models.DateTimeField(null=True)
    closed_at = models.DateTimeField(null=True)
    access_epoch = models.PositiveBigIntegerField(default=0)
    private_reason = models.JSONField(null=True)
    version = models.PositiveBigIntegerField(default=0)
    created_at = models.DateTimeField(default=Now, db_default=Now())
    updated_at = models.DateTimeField(default=Now, db_default=Now())

    class Meta:
        permissions=[('view_commercial_engagement','Can view Phase2 commercial engagement information')]
        constraints = [
            models.UniqueConstraint(fields=["athlete_profile", "offering", "service_type"],
                condition=models.Q(state__in=OPEN_STATES), name="engagement_one_open_triple"),
            models.CheckConstraint(condition=models.Q(state__in=EngagementState.values), name="engagement_state_valid"),
            models.CheckConstraint(condition=models.Q(service_type__in=["TRAINING", "NUTRITION"]), name="engagement_service_valid"),
            models.CheckConstraint(condition=models.Q(price_irr__gt=0, duration_days__gt=0), name="engagement_terms_positive"),
            models.CheckConstraint(condition=(models.Q(state__in=TERMINAL_STATES, closed_at__isnull=False, closure_reason__in=ClosureReason.values) |
                models.Q(state__in=OPEN_STATES, closed_at__isnull=True, closure_reason="")), name="engagement_closure_coherent"),
        ]
        indexes = [models.Index(fields=["offering", "state", "response_due_at", "id"], name="engagement_response_idx"),
            models.Index(fields=["state", "payment_due_at", "id"], name="engagement_payment_due_idx"),
            models.Index(fields=["state", "ends_at", "id"], name="engagement_term_due_idx"),
            models.Index(fields=["athlete_profile", "created_at", "id"], name="engagement_athlete_idx"),
            models.Index(fields=["closed_at"], condition=models.Q(state__in=TERMINAL_STATES), name="engagement_retention_idx")]

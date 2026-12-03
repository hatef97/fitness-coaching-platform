"""Finite durable jobs for one local management worker; no lease/fencing system."""
from contextlib import contextmanager
from datetime import timedelta,datetime,timezone
from uuid import UUID

from django.core import checks
from django.db import connection, transaction

from .commands import database_now
from .models import WorkItem, WorkKind, WorkState


class WorkerBusy(Exception):
    pass


def enqueue_work(*, kind, dedupe_key, resource_type, resource_id, scope=None, due_at=None):
    if kind not in WorkKind.values or not 1 <= len(dedupe_key) <= 160:
        raise ValueError("Invalid work identity")
    if resource_type not in {"environment", "engagement", "payment_attempt", "provider_charge", "refund",
            "assessment_section", "attachment", "deletion_scope"}:
        raise ValueError("Invalid work resource")
    scope = {} if scope is None else dict(scope)
    if set(scope) - {"revision", "access_epoch", "section_id", "file_id", "field_code", "effective_deletion_at", "time_basis"}:
        raise ValueError("Work scope must contain only non-sensitive identifiers")
    if 'field_code' in scope and scope['field_code'] not in {'gender','dietary_preferences','food_budget_toman',
            'injuries','medical_limitations','food_allergies'}:
        raise ValueError('Invalid optional field code')
    if 'effective_deletion_at' in scope or 'time_basis' in scope:
        try:
            stamp=scope['effective_deletion_at']
            if not isinstance(stamp,str) or len(stamp)>40:raise ValueError()
            point=datetime.fromisoformat(stamp)
            if point.utcoffset() is None:
                raise ValueError()
            if scope.get('time_basis') not in {'EXACT','CONSERVATIVE_LOWER_BOUND'}:raise ValueError()
            scope['effective_deletion_at']=point.astimezone(timezone.utc).isoformat(timespec='microseconds')
        except (KeyError,TypeError,ValueError):raise ValueError('Invalid effective deletion time') from None
    for key in {"revision", "access_epoch"} & set(scope):
        if type(scope[key]) is not int or scope[key] < 0:
            raise ValueError("Invalid work revision")
    for key in {"section_id", "file_id"} & set(scope):
        scope[key] = str(UUID(str(scope[key])))
    resource_id = UUID(str(resource_id))
    defaults = dict(kind=kind, resource_type=resource_type, resource_id=resource_id,
        scope=scope, due_at=due_at if due_at is not None else database_now())
    item, _ = WorkItem.objects.get_or_create(dedupe_key=dedupe_key, defaults=defaults)
    if any(getattr(item, key) != defaults[key] for key in ("kind", "resource_type", "resource_id", "scope")):
        raise ValueError("Work identity reused with different scope")
    return item


@contextmanager
def singleton_worker():
    if connection.in_atomic_block:
        raise RuntimeError("Worker must start outside domain transactions")
    # The dedicated connection holds only the session singleton lock. Domain
    # work uses normal short default-connection transactions, never this one.
    lock_connection = connection.copy(alias="phase2-worker-lock")
    try:
        with lock_connection.cursor() as cursor:
            cursor.execute("SELECT pg_try_advisory_lock(21472,3)")
            if not cursor.fetchone()[0]:
                raise WorkerBusy("A Phase2 worker is already running")
        WorkItem.objects.filter(state=WorkState.RUNNING).update(
            state=WorkState.RETRY, due_at=database_now(), updated_at=database_now(),
            last_error_code="INTERRUPTED")
        yield lock_connection
    finally:
        lock_connection.close()  # Session lock releases, including after failure.


def check_application(item):
    """Model configuration and stored capacity; no automatic financial repair."""
    errors = checks.run_checks(tags=[checks.Tags.models])
    if any(error.level >= checks.ERROR for error in errors):
        raise RuntimeError("Application model checks failed")
    from .maintenance import capacity_mismatch_count
    from .commands import domain_transaction
    with domain_transaction():return capacity_mismatch_count()==0


# Extend only with concrete approved owning-domain handlers as tickets ship.
# A missing handler is BLOCKED, never simulated success.
def expire_engagement(item):
    from .services import materialize_expiration
    return materialize_expiration(item.resource_id)


def refund_charge(item):
    from apps.finance.refunds import process_refund
    return process_refund(item.resource_id)


def verify_payment(item):
    if item.resource_type=='provider_charge':
        from apps.finance.reconciliation import reconcile_independent_charge
        return reconcile_independent_charge(item.resource_id)
    from apps.finance.checkout import process_payment_attempt
    return process_payment_attempt(item.resource_id)


def delete_scope(item):
    from apps.assessments.deletion import process_deletion
    return process_deletion(item)


def expire_assessment_retention(item):
    from apps.assessments.deletion import expire_retention
    return expire_retention(item)


def recover_private_file(item):
    from apps.assessments.recovery import recover_attachment
    return recover_attachment(item)


HANDLERS = {WorkKind.CHECK_CONSISTENCY: check_application,WorkKind.DELETE_SCOPE:delete_scope,
    WorkKind.CLEAN_ORPHAN:recover_private_file,
    WorkKind.EXPIRE_RETENTION:expire_assessment_retention,
    WorkKind.EXPIRE_ENGAGEMENT: expire_engagement,WorkKind.REFUND:refund_charge,
    WorkKind.VERIFY_PAYMENT:verify_payment}


def process_due_work(worker, *, max_items=50):
    if type(max_items) is not int or not 1 <= max_items <= 500:
        raise ValueError("max_items must be between 1 and 500")
    if worker.connection is None or worker.connection.closed:
        raise WorkerBusy("Worker singleton connection lost")
    with worker.cursor() as cursor:
        cursor.execute("SELECT 1")
    from apps.finance.refunds import scan_refund_work
    from apps.finance.checkout import scan_payment_work
    scan_refund_work(limit=max_items)
    scan_payment_work(limit=max_items)
    from apps.finance.reconciliation import scan_independent_charge_work
    scan_independent_charge_work(limit=max_items)
    from apps.assessments.recovery import scan_storage_work
    scan_storage_work(limit=max_items)
    from .maintenance import scan_lifecycle_work
    scan_lifecycle_work(limit=max_items)
    processed = 0
    for _ in range(max_items):
        # A lost lock connection aborts; never silently reconnect and proceed
        # without exclusive ownership. No multi-worker/fencing guarantee claimed.
        if worker.connection is None or worker.connection.closed:
            raise WorkerBusy("Worker singleton connection lost")
        with worker.cursor() as cursor:
            cursor.execute("SELECT 1")
        with transaction.atomic():
            now = database_now()
            item = WorkItem.objects.select_for_update().filter(
                state__in=[WorkState.PENDING, WorkState.RETRY], due_at__lte=now).order_by("due_at", "id").first()
            if item is None:
                break
            item.state = WorkState.RUNNING
            item.attempts += 1
            item.updated_at = now
            item.save(update_fields=["state", "attempts", "updated_at"])
        handler = HANDLERS.get(item.kind)
        state, error = WorkState.BLOCKED, "HANDLER_UNAVAILABLE"
        if handler is not None:
            try:
                confirmed = handler(item)  # No work-row transaction during IO/domain work.
                state, error = (WorkState.DONE, "") if confirmed is True else (WorkState.RETRY, "OUTCOME_UNCONFIRMED")
            except Exception:
                state, error = WorkState.RETRY, "HANDLER_FAILED"  # Never log payload/exception bodies.
        if state == WorkState.RETRY and item.attempts >= 10:
            state = WorkState.BLOCKED
        now = database_now()
        WorkItem.objects.filter(pk=item.pk, state=WorkState.RUNNING).update(state=state,
            last_error_code=error, updated_at=now,
            completed_at=now if state == WorkState.DONE else None,
            due_at=now + timedelta(seconds=min(300, 2 ** min(item.attempts, 8))))
        processed += 1
    return processed

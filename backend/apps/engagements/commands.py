"""Short PG domain transactions, ordered after the existing public session lock.

Callers authorize the resource inside apply/replay, then project current data.
Callbacks perform bounded database work only: no provider/storage IO or streams.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
import json
from uuid import UUID

from django.db import OperationalError, connection, transaction
from django.core.serializers.json import DjangoJSONEncoder
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import User
from apps.accounts.services import public_account_eligible
from apps.public_auth.models import PublicSession
from .models import CommandOperation, CommandReceipt


class CommandError(Exception):
    def __init__(self, code, status=409):
        self.code = code
        self.status = status
        super().__init__(code)


@dataclass(frozen=True)
class CommandContext:
    actor: User | None
    now: datetime


@dataclass(frozen=True)
class CommandResult:
    resource_type: str
    resource_id: UUID
    status_code: int = 200
    replayed: bool = False


def database_now():
    with connection.cursor() as cursor:
        cursor.execute("SELECT clock_timestamp()")
        return cursor.fetchone()[0]


@contextmanager
def domain_transaction(*, actor_id=None, session_id=None, related_user_ids=()):
    if connection.in_atomic_block:
        raise RuntimeError("Phase2 commands must own their outer transaction")
    if (actor_id is None) != (session_id is None):
        raise CommandError("SESSION_INVALID", 401)
    with transaction.atomic():
        session = None
        if actor_id is not None:
            session = PublicSession.objects.select_for_update().filter(pk=session_id, user_id=actor_id).first()
            if session is None:
                raise CommandError("SESSION_INVALID", 401)
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(21472, 2)")
        ids = set(related_user_ids)
        if actor_id is not None:
            ids.add(actor_id)
        users = {user.pk: user for user in User.objects.select_for_update().filter(pk__in=ids).order_by("pk")}
        now = database_now()  # Sample after all lock waits, never transaction NOW().
        actor = users.get(actor_id)
        if session is not None and (session.revoked_at is not None or session.expires_at <= now or
                actor is None or not public_account_eligible(actor)):
            raise CommandError("SESSION_INVALID", 401)
        yield CommandContext(actor, now)


@sensitive_variables()
def execute_command(*, operation, request_key, payload, apply, authorize_replay, actor_id=None,
                    session_id=None, related_user_ids=()):
    if operation not in CommandOperation.values:
        raise ValueError("Unsupported Phase2 operation")
    request_key = UUID(str(request_key))
    body = json.dumps(payload, cls=DjangoJSONEncoder, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if len(body.encode("utf-8")) > 16384:
        raise CommandError("REQUEST_TOO_LARGE", 413)
    fingerprint = salted_hmac("hamghadam.phase2.command", body, algorithm="sha256").hexdigest()
    for attempt in range(3):
        try:
            return _commit_command(operation=operation, request_key=request_key, fingerprint=fingerprint,
                apply=apply, actor_id=actor_id, session_id=session_id,
                related_user_ids=related_user_ids, authorize_replay=authorize_replay)
        except OperationalError as error:
            if getattr(error.__cause__, "sqlstate", None) not in {"40001", "40P01"}:
                raise
            if attempt == 2:
                raise CommandError("RETRYABLE_CONFLICT", 503) from None


def _commit_command(*, operation, request_key, fingerprint, apply, actor_id,
                    session_id, related_user_ids, authorize_replay):
    with domain_transaction(actor_id=actor_id, session_id=session_id, related_user_ids=related_user_ids) as context:
        receipt = CommandReceipt.objects.filter(actor_user_id=actor_id, operation=operation, request_key=request_key).first()
        if receipt is not None:
            authorize_replay(context, receipt.resource_type, receipt.resource_id)
            if receipt.request_hmac is None:
                raise CommandError("COMMAND_RETIRED", 410)
            if not constant_time_compare(receipt.request_hmac, fingerprint):
                raise CommandError("IDEMPOTENCY_KEY_REUSED")
            return CommandResult(receipt.resource_type, receipt.resource_id, receipt.status_code, replayed=True)
        result = apply(context)
        if not isinstance(result, CommandResult):
            raise TypeError("A command must return an opaque resource reference")
        CommandReceipt.objects.create(actor_user_id=actor_id, operation=operation,
            request_key=request_key, request_hmac=fingerprint, resource_type=result.resource_type,
            resource_id=result.resource_id, status_code=result.status_code)
        return result

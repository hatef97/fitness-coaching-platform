from datetime import timedelta
from uuid import uuid4

import pytest
from django.db import connection
from django.utils import timezone

from apps.accounts.services import create_public_account
from apps.public_auth.models import PublicSession
from apps.engagements.commands import CommandError, CommandResult, execute_command
from apps.engagements.models import CommandReceipt


def allow_fixture_reference(context, resource_type, resource_id):
    """Synthetic opaque references have no feature model; no private projection."""


@pytest.mark.django_db(transaction=True)
def test_committed_command_replays_opaque_reference_without_repeating_effect():
    user = create_public_account("command@example.test", "COACH")
    session = PublicSession.objects.create(user=user, refresh_digest=uuid4().hex,
        expires_at=timezone.now() + timedelta(hours=1))
    request_key = uuid4()
    resource_id = uuid4()

    def update_profile(context):
        assert context.actor.pk == user.pk
        with connection.cursor() as cursor:
            cursor.execute("SELECT clock_timestamp()")
            assert context.now <= cursor.fetchone()[0]
        context.actor.display_name = "Synthetic Coach"
        context.actor.save(update_fields=["display_name"])
        return CommandResult("coach_offering", resource_id, 201)

    args = dict(actor_id=user.pk, session_id=session.pk, operation="UPDATE_COACH_PROFILE",
        request_key=request_key, payload={"introduction": "synthetic draft"}, apply=update_profile,
        authorize_replay=allow_fixture_reference)
    result = execute_command(**args)
    assert result.resource_id == resource_id and not result.replayed
    # A replay must not overwrite a later legitimate change.
    user.display_name = "Later Synthetic Name"
    user.save(update_fields=["display_name"])
    replay = execute_command(**args)
    assert replay.resource_id == resource_id and replay.replayed
    user.refresh_from_db()
    assert user.display_name == "Later Synthetic Name"
    assert CommandReceipt.objects.count() == 1
    with pytest.raises(CommandError, match="IDEMPOTENCY_KEY_REUSED"):
        execute_command(**{**args, "payload": {"introduction": "different draft"}})


@pytest.mark.django_db(transaction=True)
def test_revoked_session_cannot_replay_prior_command():
    user = create_public_account("revoked-command@example.test", "ATHLETE")
    session = PublicSession.objects.create(user=user, refresh_digest=uuid4().hex,
        expires_at=timezone.now() + timedelta(hours=1), revoked_at=timezone.now())
    with pytest.raises(CommandError, match="SESSION_INVALID"):
        execute_command(actor_id=user.pk, session_id=session.pk,
            operation="SUBMIT_REQUEST", request_key=uuid4(), payload={},
            apply=lambda context: CommandResult("engagement", uuid4(), 201), authorize_replay=allow_fixture_reference)
    assert CommandReceipt.objects.count() == 0


@pytest.mark.django_db(transaction=True)
def test_simultaneous_same_key_commands_have_one_committed_effect():
    from concurrent.futures import ThreadPoolExecutor
    from django.db import connections
    from apps.security_audit.models import Event
    from apps.security_audit.services import record_business_event
    user = create_public_account("concurrent-command@example.test", "COACH")
    session = PublicSession.objects.create(user=user, refresh_digest=uuid4().hex,
        expires_at=timezone.now() + timedelta(hours=1))
    request_key, resource_id = uuid4(), uuid4()

    def operation():
        try:
            def apply(context):
                record_business_event("COACH_PROFILE_UPDATED", actor=context.actor,
                    resource_kind="coach_offering", resource_id=resource_id)
                return CommandResult("coach_offering", resource_id)
            return execute_command(actor_id=user.pk, session_id=session.pk,
                operation="UPDATE_COACH_PROFILE", request_key=request_key, payload={}, apply=apply,
                authorize_replay=allow_fixture_reference)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: operation(), range(2)))
    assert sum(result.replayed for result in results) == 1
    assert {result.resource_id for result in results} == {resource_id}
    assert Event.objects.filter(resource_reference=resource_id).count() == 1


@pytest.mark.django_db(transaction=True)
def test_gate_clock_is_sampled_after_actual_postgres_lock_wait():
    import time
    from concurrent.futures import ThreadPoolExecutor
    from django.db import connections, transaction
    application = "p2-clock-" + uuid4().hex

    def operation():
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT set_config('application_name', %s, false)", [application])
            observed = []
            execute_command(operation="EXPIRE_ENGAGEMENT", request_key=uuid4(), payload={},
                apply=lambda context: observed.append(context.now) or CommandResult("engagement", uuid4()),
                authorize_replay=allow_fixture_reference)
            return observed[0]
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(21472,2)")
            future = pool.submit(operation)
            end = time.monotonic() + 5
            while True:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_stat_clear_snapshot()")
                    cursor.execute("SELECT EXISTS(SELECT FROM pg_stat_activity WHERE application_name=%s AND wait_event='advisory')", [application])
                    waiting = cursor.fetchone()[0]
                if waiting:
                    break
                assert time.monotonic() < end, "The other PG connection did not wait on the gate"
                time.sleep(0.01)
            with connection.cursor() as cursor:
                cursor.execute("SELECT clock_timestamp()")
                release_boundary = cursor.fetchone()[0]
        assert future.result(timeout=5) >= release_boundary


@pytest.mark.django_db(transaction=True)
def test_retired_receipt_cannot_reexecute_or_recover_its_request_fingerprint():
    from django.db import IntegrityError, transaction
    key, resource_id = uuid4(), uuid4()
    arguments = dict(operation="EXPIRE_ENGAGEMENT", request_key=key, payload={},
        apply=lambda context: CommandResult("engagement", resource_id), authorize_replay=allow_fixture_reference)
    execute_command(**arguments)
    CommandReceipt.objects.filter(request_key=key).update(request_hmac=None)
    with pytest.raises(CommandError, match="COMMAND_RETIRED"):
        execute_command(**arguments)
    with pytest.raises(IntegrityError), transaction.atomic():
        CommandReceipt.objects.filter(request_key=key).update(request_hmac="a" * 64)


@pytest.mark.django_db(transaction=True)
def test_failed_command_rolls_back_business_change_and_receipt():
    from apps.security_audit.models import Event
    from apps.security_audit.services import record_business_event
    resource = uuid4()

    def apply(context):
        record_business_event("ENGAGEMENT_CLOSED", resource_kind="engagement", resource_id=resource)
        raise ValueError("synthetic domain failure")

    with pytest.raises(ValueError):
        execute_command(operation="EXPIRE_ENGAGEMENT", request_key=uuid4(), payload={}, apply=apply,
            authorize_replay=allow_fixture_reference)
    assert not Event.objects.filter(resource_reference=resource).exists()
    assert not CommandReceipt.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_transient_postgres_conflict_retries_the_same_command_with_fresh_transaction():
    attempts = []
    resource_id = uuid4()

    def apply(context):
        attempts.append(context.now)
        if len(attempts) == 1:
            with connection.cursor() as cursor:
                cursor.execute("DO $$ BEGIN RAISE EXCEPTION 'synthetic serialization conflict' USING ERRCODE='40001'; END $$")
        return CommandResult("engagement", resource_id)

    result = execute_command(operation="EXPIRE_ENGAGEMENT", request_key=uuid4(), payload={}, apply=apply,
        authorize_replay=allow_fixture_reference)
    assert result.resource_id == resource_id
    assert len(attempts) == 2 and attempts[1] >= attempts[0]
    assert CommandReceipt.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_replay_rechecks_current_resource_permission_before_reference_or_retired_status():
    user = create_public_account("replay-policy@example.test", "COACH")
    user.display_name = "Synthetic Coach"
    user.save(update_fields=["display_name"])
    session = PublicSession.objects.create(user=user, refresh_digest=uuid4().hex,
        expires_at=timezone.now() + timedelta(hours=1))
    resource = uuid4()

    def authorize(context, resource_type, resource_id):
        # A real current-account prerequisite, not cached receipt authority.
        if not context.actor.display_name:
            raise CommandError("PROFILE_INCOMPLETE", 403)

    args = dict(actor_id=user.pk, session_id=session.pk, operation="UPDATE_COACH_PROFILE",
        request_key=uuid4(), payload={}, apply=lambda ctx: CommandResult("coach_offering", resource),
        authorize_replay=authorize)
    execute_command(**args)
    user.display_name = ""
    user.save(update_fields=["display_name"])
    with pytest.raises(CommandError, match="PROFILE_INCOMPLETE"):
        execute_command(**args)
    CommandReceipt.objects.filter(request_key=args["request_key"]).update(request_hmac=None)
    with pytest.raises(CommandError, match="PROFILE_INCOMPLETE"):
        execute_command(**args)

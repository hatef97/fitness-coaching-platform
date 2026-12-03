from uuid import uuid4

import pytest

from apps.engagements.models import WorkItem, WorkKind, WorkState
from apps.engagements.work import WorkerBusy, enqueue_work, singleton_worker, process_due_work


@pytest.mark.django_db(transaction=True)
def test_worker_rejects_a_second_process_and_recovers_interrupted_work():
    item = enqueue_work(kind=WorkKind.CHECK_CONSISTENCY, dedupe_key="check:test",
        resource_type="environment", resource_id=uuid4())
    WorkItem.objects.filter(pk=item.pk).update(state=WorkState.RUNNING)
    with singleton_worker() as worker:
        with pytest.raises(WorkerBusy), singleton_worker():
            pytest.fail("Two workers acquired the singleton")
        assert process_due_work(worker, max_items=1) == 1
    item.refresh_from_db()
    assert item.state == WorkState.DONE and item.completed_at is not None
    with singleton_worker() as worker:
        assert process_due_work(worker, max_items=1) == 0


@pytest.mark.django_db(transaction=True)
def test_unsupported_deletion_scope_is_not_claimed_successful():
    item = enqueue_work(kind=WorkKind.DELETE_SCOPE, dedupe_key="deletion:unimplemented",
        resource_type="deletion_scope", resource_id=uuid4())
    with singleton_worker() as worker:
        assert process_due_work(worker, max_items=1) == 1
    item.refresh_from_db()
    # DELETE_SCOPE now has a concrete handler. An unsupported scope still has
    # no confirmed outcome and must stay pending, never simulated DONE.
    assert item.state == WorkState.RETRY
    assert item.completed_at is None and item.last_error_code == "OUTCOME_UNCONFIRMED"


@pytest.mark.django_db(transaction=True)
def test_command_line_worker_reports_truthful_work_count(capsys):
    from django.core.management import call_command
    enqueue_work(kind=WorkKind.CHECK_CONSISTENCY, dedupe_key="check:cli",
        resource_type="environment", resource_id=uuid4())
    call_command("run_phase2_work", once=True, max_items=1)
    assert '"processed": 1' in capsys.readouterr().out


@pytest.mark.django_db(transaction=True)
def test_handler_failure_is_durable_retry_and_interruption_resumes_without_fake_success():
    from unittest.mock import patch
    from django.core import checks
    from apps.engagements.commands import database_now
    item = enqueue_work(kind=WorkKind.CHECK_CONSISTENCY, dedupe_key="check:failure",
        resource_type="environment", resource_id=uuid4())
    with singleton_worker() as worker:
        with patch("django.core.checks.run_checks", return_value=[checks.Error("synthetic private error body")]):
            assert process_due_work(worker, max_items=1) == 1
        item.refresh_from_db()
        assert item.state == WorkState.RETRY and item.completed_at is None
        assert item.last_error_code == "HANDLER_FAILED"
        assert process_due_work(worker, max_items=1) == 0  # The retry is not due yet.
    WorkItem.objects.filter(pk=item.pk).update(due_at=database_now())
    with pytest.raises(KeyboardInterrupt), singleton_worker() as worker:
        with patch("django.core.checks.run_checks", side_effect=KeyboardInterrupt):
            process_due_work(worker, max_items=1)
    item.refresh_from_db()
    assert item.state == WorkState.RUNNING and item.completed_at is None
    with singleton_worker() as worker:
        assert process_due_work(worker, max_items=1) == 1
    item.refresh_from_db()
    assert item.state == WorkState.DONE and item.attempts == 3


@pytest.mark.django_db(transaction=True)
def test_work_identity_replay_cannot_change_scope_or_store_private_text():
    resource = uuid4()
    arguments = dict(kind=WorkKind.CHECK_CONSISTENCY, dedupe_key="check:scope",
        resource_type="environment", resource_id=resource)
    original = enqueue_work(**arguments)
    assert enqueue_work(**arguments).pk == original.pk
    with pytest.raises(ValueError, match="different scope"):
        enqueue_work(**{**arguments, "resource_id": uuid4()})
    with pytest.raises(ValueError, match="non-sensitive"):
        enqueue_work(**{**arguments, "scope": {"medical_text": "synthetic"}})

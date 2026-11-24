from datetime import timedelta
import io
import multiprocessing

import pytest
from django.core.management import call_command
from django.utils import timezone
from freezegun import freeze_time

from .test_requests import private_request_configuration, request_code
from .legacy_mail_helpers import legacy_mail_challenge
from tests.smtp_probe import SMTPProbe
from tests.private_mail_worker import run_private_worker


@pytest.mark.django_db(transaction=True)
def test_slow_real_smtp_holds_no_database_lock_and_does_not_block_http_requests(settings):
    from concurrent.futures import ThreadPoolExecutor
    from django.db import connections, close_old_connections, transaction
    from apps.public_auth.models import OTPChallenge
    from apps.public_auth.delivery import deliver_one
    with SMTPProbe(pause=True) as receiver:
        settings.EMAIL_HOST, settings.EMAIL_PORT = "127.0.0.1", receiver.port
        first = legacy_mail_challenge()
        def worker():
            close_old_connections()
            try:
                return deliver_one()
            finally:
                connections["default"].close()
        with ThreadPoolExecutor(max_workers=1) as executor:
            attempt = executor.submit(worker)
            assert receiver.received.wait(timeout=8)
            # The committed leased row can be locked by another connection
            # while the real transport is still waiting for SMTP acceptance.
            with transaction.atomic():
                challenge = OTPChallenge.objects.select_for_update(nowait=True).get(pk=first.pk)
                assert challenge.delivery_status == "LEASED"
            assert request_code().status_code == 202
            receiver.release.set()
            assert attempt.result(timeout=10) == "sent"


@pytest.mark.django_db(transaction=True)
def test_killed_worker_lease_recovers_and_can_duplicate_accepted_smtp_delivery(settings):
    from apps.public_auth.models import OTPChallenge
    from apps.public_auth.delivery import deliver_one
    with SMTPProbe(pause=True) as receiver:
        settings.EMAIL_HOST, settings.EMAIL_PORT = "127.0.0.1", receiver.port
        response = legacy_mail_challenge()
        context = multiprocessing.get_context("spawn")
        ready = context.Event()
        process = context.Process(target=run_private_worker, args=(receiver.port, ready))
        process.start()
        try:
            # Separate bounded interpreter/Django/cluster setup from SMTP. This
            # is harness readiness, not an extension of the 10s SMTP timeout.
            assert ready.wait(timeout=30), "Private worker did not finish guarded startup."
            assert receiver.received.wait(timeout=10)
        finally:
            if process.is_alive():
                process.terminate()
            process.join(timeout=5)
        assert not process.is_alive()
        challenge = OTPChallenge.objects.get(pk=response.pk)
        assert challenge.delivery_status == "LEASED"
        assert challenge.delivery_attempts == 1
        assert challenge.mail_payload_ciphertext is not None
        receiver.release.set()
        with freeze_time(challenge.lease_until + timedelta(seconds=1)):
            assert deliver_one() == "sent"
        challenge.refresh_from_db()
        assert challenge.delivery_status == "SENT"
        assert challenge.delivery_attempts == 2
        assert challenge.mail_payload_ciphertext is None
        assert receiver.accepted == 2


@pytest.mark.django_db
def test_approved_temporary_metadata_retention_cleans_only_expired_challenges():
    from apps.public_auth.models import OTPChallenge
    with freeze_time("2026-11-22 12:00:00") as clock:
        response = request_code()
        clock.tick(86401)
        current = request_code()
        call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    assert not OTPChallenge.objects.filter(pk=response.json()["challenge_id"]).exists()
    assert OTPChallenge.objects.filter(pk=current.json()["challenge_id"]).exists()


@pytest.mark.django_db
@pytest.mark.parametrize("retention", [0, 86400])
def test_configurable_retention_never_removes_active_challenges(retention, settings):
    from apps.public_auth.models import OTPChallenge
    settings.OTP_CHALLENGE_RETENTION_SECONDS = retention
    with freeze_time("2026-11-22 14:00:00") as clock:
        expired = request_code()
        clock.tick(301)
        active = request_code()
        clock.tick(1)
        call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    assert OTPChallenge.objects.filter(pk=active.json()["challenge_id"]).exists()
    assert OTPChallenge.objects.filter(pk=expired.json()["challenge_id"]).exists() is (retention == 86400)

"""Approved shared-limiter interface against real Redis; no database required."""
from concurrent.futures import ThreadPoolExecutor
import time
import uuid

import pytest

from shared.rate_limits import RateLimited, enforce_limits
from .test_requests import private_request_configuration


@pytest.mark.parametrize("window,ceiling", [(60, 1), (900, 5), (86400, 20), (900, 20), (86400, 100)])
def test_approved_window_ceilings_are_enforced_by_real_redis(window, ceiling):
    bucket = [("approved-policy", uuid.uuid4().hex, window, ceiling)]
    for _ in range(ceiling):
        enforce_limits(bucket)
    with pytest.raises(RateLimited):
        enforce_limits(bucket)


def test_real_redis_cooldown_has_one_winner_under_concurrent_calls():
    subject = uuid.uuid4().hex
    def charge(_):
        try:
            enforce_limits([("cooldown", subject, 60, 1)])
            return "allowed"
        except RateLimited:
            return "limited"
    with ThreadPoolExecutor(max_workers=20) as executor:
        outcomes = list(executor.map(charge, range(20)))
    assert outcomes.count("allowed") == 1
    assert outcomes.count("limited") == 19


def test_atomic_rejection_does_not_partially_charge_another_bucket():
    email, ip = uuid.uuid4().hex, uuid.uuid4().hex
    enforce_limits([("email", email, 60, 1)])
    with pytest.raises(RateLimited):
        enforce_limits([("email", email, 60, 1), ("ip", ip, 900, 1)])
    enforce_limits([("email", uuid.uuid4().hex, 60, 1), ("ip", ip, 900, 1)])


def test_real_rolling_window_releases_capacity_after_its_fixture_window():
    # A short fixture window exercises the same adapter/server clock, without
    # claiming a 15-minute/day wall-clock test was performed.
    bucket = [("fixture-window", uuid.uuid4().hex, 1, 1)]
    enforce_limits(bucket)
    with pytest.raises(RateLimited):
        enforce_limits(bucket)
    time.sleep(1.1)
    enforce_limits(bucket)

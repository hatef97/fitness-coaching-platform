from concurrent.futures import ThreadPoolExecutor
import time
import uuid

import pytest

from shared.rate_limits import RateLimited, enforce_limits
from .test_requests import private_request_configuration


def test_retry_covers_every_blocking_bucket_even_when_cooldown_is_first():
    subject = uuid.uuid4().hex
    buckets = [("otp-login-phone-cooldown", subject, 1, 1), ("otp-request-ip", subject, 3, 1)]
    enforce_limits(buckets)
    with pytest.raises(RateLimited) as error:
        enforce_limits(buckets)
    result = error.value
    assert result.retry_after_seconds == 3
    assert result.limit_reason == "REQUEST_QUOTA"
    assert 2.5 < (result.retry_at - result.server_time).total_seconds() <= 3
    time.sleep(1.1)
    with pytest.raises(RateLimited) as still_limited:
        enforce_limits(buckets)
    assert still_limited.value.retry_at == result.retry_at


def test_only_resend_cooldown_has_its_own_reason():
    bucket = [("otp-registration-phone-cooldown", uuid.uuid4().hex, 30, 1)]
    enforce_limits(bucket)
    with pytest.raises(RateLimited) as error:
        enforce_limits(bucket)
    assert error.value.limit_reason == "RESEND_COOLDOWN"
    assert error.value.retry_after_seconds == 30


def test_lowering_a_ceiling_waits_until_enough_existing_entries_expire():
    subject = uuid.uuid4().hex
    for _ in range(3):
        enforce_limits([("quota", subject, 3, 3)])
    with pytest.raises(RateLimited) as error:
        enforce_limits([("quota", subject, 3, 1)])
    assert error.value.retry_after_seconds == 3
    time.sleep(3.1)
    enforce_limits([("quota", subject, 3, 1)])


def test_concurrent_retry_metadata_and_capacity_are_consistent():
    subject = uuid.uuid4().hex
    def charge(_):
        try:
            enforce_limits([("otp-request-ip", subject, 3, 4)])
            return "allowed"
        except RateLimited as error:
            assert error.limit_reason == "REQUEST_QUOTA" and 1 <= error.retry_after_seconds <= 3
            return error.retry_at
    with ThreadPoolExecutor(max_workers=12) as executor:
        results = list(executor.map(charge, range(12)))
    assert results.count("allowed") == 4
    assert len(set(item for item in results if item != "allowed")) == 1

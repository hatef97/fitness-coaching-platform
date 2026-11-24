import uuid
import pytest
import redis

from config.phone_demo import DEMO_REQUEST_LIMITS
from shared.demo_otp_limits import operate_request_limits
from shared.demo_otp_limits import OperatorRefused


def test_dry_run_is_read_only_and_apply_preserves_verification_and_unrelated_redis(settings):
    # The isolated test Redis and unique namespace contain only this test's fixtures.
    prefix = "test:patch-operator:" + uuid.uuid4().hex
    client = redis.Redis.from_url(settings.REDIS_URL)
    request = prefix + ":otp-login-phone-cooldown:30:" + "a" * 64
    verify = prefix + ":otp-verify-ip:900:" + "b" * 64
    unrelated = prefix + ":administrator-sentinel"
    outside = prefix + "-other:otp-request-ip:900:" + "c" * 64
    seconds, _ = client.time()
    client.zadd(request, {"request-fixture": seconds * 1000})
    client.zadd(verify, {"verification-fixture": seconds * 1000})
    client.zadd(outside, {"outside-fixture": seconds * 1000})
    client.set(unrelated, "NONSECRET-sentinel")
    preview = operate_request_limits(client, prefix, DEMO_REQUEST_LIMITS, action="reset", apply=False)
    assert preview["matching_request_buckets"] == 1 and preview["removed_buckets"] == 0
    assert client.zcard(request) == client.zcard(verify) == client.zcard(outside) == 1
    assert client.get(unrelated) == b"NONSECRET-sentinel"
    result = operate_request_limits(client, prefix, DEMO_REQUEST_LIMITS, action="reset", apply=True,
                                    confirmation="phone-demo-otp-requests")
    assert result["removed_buckets"] == 1 and not client.exists(request)
    assert client.zcard(verify) == client.zcard(outside) == 1
    assert client.get(unrelated) == b"NONSECRET-sentinel"
    client.close()


@pytest.mark.parametrize("options", [{"action": "reset", "apply": True},
    {"action": "reset", "apply": True, "confirmation": "wrong"},
    {"action": "inspect", "apply": True, "confirmation": "phone-demo-otp-requests"}])
def test_missing_or_invalid_confirmation_never_changes_request_data(settings, options):
    prefix = "test:patch-operator:" + uuid.uuid4().hex
    with redis.Redis.from_url(settings.REDIS_URL) as client:
        key = prefix + ":otp-request-ip:900:" + "d" * 64
        client.zadd(key, {"nonsecret-fixture": 1})
        with pytest.raises(OperatorRefused):
            operate_request_limits(client, prefix, DEMO_REQUEST_LIMITS, **options)
        assert client.zcard(key) == 1


def test_corrupt_request_type_refuses_before_removing_any_valid_counter(settings):
    prefix = "test:patch-operator:" + uuid.uuid4().hex
    with redis.Redis.from_url(settings.REDIS_URL) as client:
        good = prefix + ":otp-request-ip:900:" + "e" * 64
        bad = prefix + ":otp-request-ip:86400:" + "f" * 64
        client.zadd(good, {"nonsecret-fixture": 1})
        client.set(bad, "NONSECRET-other-data")
        with pytest.raises(OperatorRefused):
            operate_request_limits(client, prefix, DEMO_REQUEST_LIMITS, action="reset", apply=True,
                                   confirmation="phone-demo-otp-requests")
        assert client.zcard(good) == 1 and client.get(bad) == b"NONSECRET-other-data"

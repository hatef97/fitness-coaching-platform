"""Redis-authoritative rolling windows. Members and subjects contain no secrets."""
import hashlib
import hmac
import uuid

import redis
from django.conf import settings

from shared.secrets import SecretUnavailable, mounted_secret


class RateLimited(Exception):
    pass


_ROLLING = """
local now = redis.call('TIME')
local ms = now[1]*1000 + math.floor(now[2]/1000)
for i,key in ipairs(KEYS) do
  local window = tonumber(ARGV[2*i])
  redis.call('ZREMRANGEBYSCORE', key, '-inf', ms-window)
  if redis.call('ZCARD', key) >= tonumber(ARGV[2*i+1]) then return 0 end
end
for i,key in ipairs(KEYS) do
  local window = tonumber(ARGV[2*i])
  redis.call('ZADD', key, ms, ARGV[1])
  redis.call('PEXPIRE', key, window)
end
return 1
"""


def enforce_limits(buckets):
    """Atomically charge all (scope, subject, window seconds, ceiling) buckets."""
    pepper = mounted_secret("LIMITER_PEPPER_FILE")
    keys, arguments = [], [uuid.uuid4().hex]
    for scope, subject, window, ceiling in buckets:
        digest = hmac.new(pepper, str(subject).encode(), hashlib.sha256).hexdigest()
        keys.append(f"{settings.FCP_LIMITER_PREFIX}:{scope}:{window}:{digest}")
        arguments.extend([window * 1000, ceiling])
    try:
        client = redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2)
        try:
            allowed = client.eval(_ROLLING, len(keys), *keys, *arguments)
        finally:
            client.close()
    except redis.RedisError:
        raise SecretUnavailable("Required security service is unavailable.") from None
    if not allowed:
        raise RateLimited

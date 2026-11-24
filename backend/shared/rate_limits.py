"""Redis-authoritative rolling windows. Members and subjects contain no secrets."""
import hashlib
import hmac
import uuid
from datetime import datetime, timezone

import redis
from django.conf import settings

from shared.secrets import SecretUnavailable, mounted_secret


class RateLimited(Exception):
    def __init__(self, server_time_ms, retry_at_ms, limit_reason):
        super().__init__("Request rate limit exceeded.")
        self.server_time = datetime.fromtimestamp(server_time_ms / 1000, timezone.utc)
        self.retry_at = datetime.fromtimestamp(retry_at_ms / 1000, timezone.utc)
        self.retry_after_seconds = max(1, (retry_at_ms - server_time_ms + 999) // 1000)
        self.limit_reason = limit_reason


_ROLLING = """
local now = redis.call('TIME')
local ms = now[1]*1000 + math.floor(now[2]/1000)
local retry_at = ms
local quota = 0
for i,key in ipairs(KEYS) do
  local window = tonumber(ARGV[3*i-1])
  local ceiling = tonumber(ARGV[3*i])
  redis.call('ZREMRANGEBYSCORE', key, '-inf', ms-window)
  local count = redis.call('ZCARD', key)
  if count >= ceiling then
    local release = redis.call('ZRANGE', key, count-ceiling, count-ceiling, 'WITHSCORES')
    retry_at = math.max(retry_at, tonumber(release[2])+window)
    if ARGV[3*i+1] ~= '1' then quota = 1 end
  end
end
if retry_at > ms then return {0,ms,retry_at,quota} end
for i,key in ipairs(KEYS) do
  local window = tonumber(ARGV[3*i-1])
  redis.call('ZADD', key, ms, ARGV[1])
  redis.call('PEXPIRE', key, window)
end
return {1,ms,ms,0}
"""


def enforce_limits(buckets):
    """Atomically charge all (scope, subject, window seconds, ceiling) buckets."""
    pepper = mounted_secret("LIMITER_PEPPER_FILE")
    keys, arguments = [], [uuid.uuid4().hex]
    for scope, subject, window, ceiling in buckets:
        digest = hmac.new(pepper, str(subject).encode(), hashlib.sha256).hexdigest()
        keys.append(f"{settings.FCP_LIMITER_PREFIX}:{scope}:{window}:{digest}")
        if not isinstance(window, int) or not isinstance(ceiling, int) or window <= 0 or ceiling <= 0:
            raise ValueError("Rate windows and ceilings must be positive whole numbers.")
        arguments.extend([window * 1000, ceiling, int(scope == "cooldown" or scope.endswith("-cooldown"))])
    try:
        client = redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2, socket_timeout=2)
        try:
            allowed, server_ms, retry_ms, quota = client.eval(_ROLLING, len(keys), *keys, *arguments)
        finally:
            client.close()
    except redis.RedisError:
        raise SecretUnavailable("Required security service is unavailable.") from None
    if not allowed:
        raise RateLimited(server_ms, retry_ms, "REQUEST_QUOTA" if quota else "RESEND_COOLDOWN")

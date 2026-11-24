"""Operator-console request-counter operations; no HTTP entry point or database writes."""
from dataclasses import asdict
from datetime import datetime, timezone
import re
from urllib.parse import urlsplit

from config.phone_demo import configure_phone_demo


class OperatorRefused(Exception):
    pass


def require_operator_target(environment, database, redis_url, prefix, phone_demo):
    if (environment.get("FCP_PHONE_DEMO_LIMITER_CONSOLE") != "1" or
            database.get("NAME") != "fcp_phone_demo" or database.get("HOST") != "postgres" or
            database.get("USER") != "fcp_app" or prefix != "fcp:demo:limits"):
        raise OperatorRefused("Only the exact isolated phone-demo operator console is permitted.")
    configured = configure_phone_demo(environment)
    parsed = urlsplit(redis_url)
    if (not configured.enabled or configured != phone_demo or parsed.scheme != "redis" or
            parsed.hostname != "redis" or parsed.port not in (None, 6379) or parsed.path not in ("", "/0") or
            parsed.username is not None or parsed.password is not None or parsed.query or parsed.fragment):
        raise OperatorRefused("Only the guarded demo and its private Redis database zero are permitted.")


_RESET = """
for _,key in ipairs(KEYS) do
  local kind = redis.call('TYPE', key).ok
  if kind ~= 'none' and kind ~= 'zset' then
    return redis.error_reply('Unsafe request counter type')
  end
end
local removed = 0
for _,key in ipairs(KEYS) do removed = removed + redis.call('UNLINK', key) end
return removed
"""


def _iso(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat(timespec="milliseconds")


def operate_request_limits(client, prefix, limits, *, action="inspect", apply=False, confirmation=None):
    """Inspect or reset only enumerated request keys. Caller must authorize the deployment first."""
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9:_-]{0,100}", prefix) or action not in {"inspect", "reset"} or
            (apply and (action != "reset" or confirmation != "phone-demo-otp-requests")) or
            (confirmation is not None and not apply)):
        raise OperatorRefused("Invalid scoped operator action or missing reset confirmation.")
    pattern = re.compile(re.escape(prefix) +
        r":(otp-(?:registration|login)-phone(?:-cooldown)?|otp-request-ip):(\d{1,5}):[0-9a-f]{64}$")
    seconds, microseconds = client.time()
    now = seconds * 1000 + microseconds // 1000
    keys, rows = [], []
    for key in client.scan_iter(match=prefix + ":otp-*", count=200):
        match = pattern.fullmatch(key.decode("ascii", errors="replace"))
        if not match:
            continue
        scope, raw_window = match.groups()
        window = int(raw_window)
        cooldown = scope.endswith("-cooldown")
        if (cooldown and not 10 <= window <= 120) or (not cooldown and window not in (900, 86400)):
            raise OperatorRefused("Unexpected request-counter window; no reset performed.")
        kind = client.type(key)
        if kind == b"none":
            continue  # Expired between SCAN and inspection; nothing remains to reset.
        if kind != b"zset":
            raise OperatorRefused("Unexpected request-counter type; no reset performed.")
        keys.append(key)
        if len(keys) > 5000:
            raise OperatorRefused("Request-counter inventory exceeds the bounded operator action.")
        ceiling = 1 if cooldown else (limits.ip_15m if window == 900 else limits.ip_day) if scope == "otp-request-ip" else (
            limits.phone_15m if window == 900 else limits.phone_day)
        active = client.zrangebyscore(key, "(" + str(now - window * 1000), "+inf", withscores=True)
        enforced = not cooldown or window == limits.cooldown
        blocked = enforced and len(active) >= ceiling
        retry = int(active[len(active)-ceiling][1]) + window * 1000 if blocked else now
        rows.append({"scope": scope, "window_seconds": window, "limit": ceiling,
                     "active_count": len(active), "remaining": max(0, ceiling-len(active)),
                     "blocked": blocked, "enforced_by_current_policy": enforced,
                     "retry_at": _iso(retry), "retry_after_seconds": max(0, (retry-now+999)//1000)})
    removed = int(client.eval(_RESET, len(keys), *keys)) if apply and keys else 0
    return {"server_time": _iso(now), "action": action, "dry_run": not apply,
            "policy": asdict(limits), "matching_request_buckets": len(keys), "removed_buckets": removed,
            "shared_ip": [row for row in rows if row["scope"] == "otp-request-ip"],
            "phone_request_bucket_count": sum(row["scope"] != "otp-request-ip" for row in rows),
            "blocked_phone_bucket_count": sum(row["scope"] != "otp-request-ip" and row["blocked"] for row in rows),
            "verification_and_unrelated_data_modified": False,
            "scope": "Only validated phone request/cooldown sorted sets; concurrent requests may consume new capacity."}

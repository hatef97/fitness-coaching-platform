# v0.1.1 candidate public OTP request/retry contract

Approved amendment: [local demo limits](../specifications/phase-1-patch-011-demo-limits.md). All routes, methods, auth/CSRF requirements and44stable mappings remain. Production phone authentication remains503pending genuine SMS. Administrator authentication/MFA limits are independent and unchanged.

Registration/login request202 adds integer `resend_after` (10..120seconds), taken from guarded server configuration. Existing `challenge_id`, generic `message`, `expires_in=300`, `demo_mode=true`, `demo_otp` retain their meanings. OTP values are transient UI-only synthetic proof, never ownership verification or persistent evidence.

Rate-limited public request/verification429 retains `code=RATE_LIMITED`, generic Persian `message`, `request_id`, and adds:

| Field/header | Meaning |
| --- | --- |
| `Retry-After` | Positive integer seconds, rounded up from Redis time. |
| `retry_after_seconds` | Same integer as the header. |
| `retry_at` | UTC ISO8601 earliest admission boundary across all currently exhausted buckets, assuming no intervening successful traffic. |
| `server_time` | Redis UTC time used for the atomic decision. Browser countdown uses the relative duration to tolerate browser clock skew. |
| `limit_reason` | `RESEND_COOLDOWN` only when every blocking bucket is a resend cooldown; otherwise `REQUEST_QUOTA`. No account eligibility, identifier or internal bucket details. |

One Redis operation prunes expired entries, examines all applicable buckets and computes the maximum required wait. Denied requests charge no bucket. Under a lowered limit with more existing entries than the ceiling, the retry boundary waits until enough entries expire, rather than selecting only the oldest entry. Concurrent requests still compete for available capacity; a timestamp is not a reservation. Key TTL does not represent the next rolling-window slot.

Demo defaults30s/10per15m/100per24h(phone/purpose),120per15m/1000per24h(sharedIP) replace only the isolated local demo request policy. Five wrong attempts/challenge and shared30verification attempts/15m remain. All window lifetimes and non-demo/Administrator security settings remain unchanged. Existing Redis namespace/pepper/entries are retained on configuration application. An operator reset is optional and is not executed against the active demo by this amendment.

The versioned OpenAPI export in this directory is generated from the rebuilt candidate. Original v0.1.0 schema/report/manifest files are historical immutable baseline evidence, not proof of this patch.

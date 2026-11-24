# v0.1.1 candidate — local university OTP limits

Approved by the owner on2026-11-24 after read-only diagnosis. This maintenance amendment follows the immutable `v0.1.0` technical checkpoint (`467868007923545883a345f237191f3b0243c91c`). It is not Phase2 and authorizes no commit/tag/push/deployment or active-demo counter reset.

## Approved behavior and boundaries

In the exact guarded local phone-demo only:30second resend cooldown;10requests/15minutes and100/rolling24hours per canonical phone/purpose;120requests/15minutes and1000/rolling24hours per trusted client IP. Configuration is server-only, bounded and fail-closed outside this profile. Preserve the original non-demo request defaults60/5/20/20/100 and Administrator limits. Production phone authentication remains unavailable pending approved real SMS ownership verification.

Keep8digit unpredictable OTPs,300second expiry, single use,5wrong challenge attempts, shared30verification attempts/15minutes, allowlisting, disclosure restrictions, generic account-state behavior, CSRF, D18/Q27-A sessions and all existing data. No database migration or challenge/session reset.

Redis server time and one atomic limiter operation determine the maximum wait across **all** exhausted buckets. Return `Retry-After`, `retry_after_seconds`, `retry_at`, `server_time` and generic `limit_reason` (`RESEND_COOLDOWN` or `REQUEST_QUOTA`); do not reveal identifiers, internal bucket names, account existence or eligibility. Rejections charge no bucket. A successful request advertises the configured `resend_after` so the browser does not invent a fixed cooldown. Persian frontend uses server-relative duration for countdown and displays the supplied absolute time locally. Missing/invalid retry metadata gets honest generic feedback, not a fabricated60second retry time.

Request settings: `FCP_PHONE_DEMO_OTP_COOLDOWN_SECONDS` (10..120), `FCP_PHONE_DEMO_OTP_PHONE_15M` (1..30), `FCP_PHONE_DEMO_OTP_PHONE_DAY` (1..300), `FCP_PHONE_DEMO_OTP_IP_15M` (1..300), `FCP_PHONE_DEMO_OTP_IP_DAY` (1..3000). Short-window ceilings must not exceed corresponding daily ceilings. Unknown OTP override names, malformed/empty/unbounded values and overrides with disabled/unsafe demo configuration fail startup. These bounds implement the approved bounded configurability; they do not change the approved defaults.

The host-only operator interface supports `inspect`, `reset --dry-run`, `reset --apply --confirm phone-demo-otp-requests`. It rejects remote Docker transports/endpoint overrides, pins a verified local socket/named pipe, and validates exact Docker project/service/network/loopback binding and application/demo/database/Redis configuration, plus an exact Redis key grammar. Reset is confined to public phone request and cooldown sorted sets in that isolated Redis namespace, preserving verification counters and all other data. No public endpoint or arbitrary Redis target. Dry-run is read-only; apply is atomic for its validated key set. Concurrent requests may immediately consume fresh capacity. Never use FLUSHALL/FLUSHDB. Active-demo reset is **not authorized** in this task.

## Acceptance and verification

Stable44pairs remain unchanged. Direct amendment: P1-FR-07/AC07 numerical demo policy and request retry contract; P1-FR-08/AC08 generic errors; P1-FR-09/AC09 and P1-NFR-08/AC38 guarded configuration/operator boundary; P1-NFR-03/AC33 accessible Persian feedback. Delivery/API/setup evidence contributions AC39..44 require patch-specific updates. All other existing security outcomes remain regression obligations, not silently re-proven by old email tests.

Use approved seams: pure configuration, real Redis limiter and concurrency, actual Django API/PostgreSQL security, host operator CLI with isolated Redis, frontend API decode/unit behavior and rendered browser countdown, real local registration/login without retaining codes. Reset tests use a dedicated disposable test Redis; never reset active demo. Independent Spec and Standards review against v0.1.0 plus this approved amendment; fix confirmed findings and rerun affected checks. Build/typecheck frontend. Historical v0.1.0 manifest/reports/evidence retain their identities and do not prove changed code; candidate evidence is separate under `docs/verification/v0.1.1/`.

## Execution state

Implemented and verified as an uncommitted v0.1.1 candidate:549PostgreSQL/security,141host,79frontendunit, production build/type,3controlled retry browser and2real both-role registration/login journeys passed. Independent SpecP2remote-context issue corrected and independently rechecked; Standards0. See P1-024, docs/verification/v0.1.1/README.md and durable checkpoint. No active-demo reset occurred. EXT-01/02 remain unresolved, professor acceptance is not recorded, and final patch checkpoint requires separate owner approval.

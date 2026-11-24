# Phase 1 actual API contract

> Approved 2026-11-24 local-demo amendment ([current instructions](../specifications/phase-1-patch-012-demo-phone-usability.md)) supersedes earlier allowlisted/sample-only phone policy: every valid Iranian mobile may receive its real challenge in the exact guarded local demo. Registration and login still require explicit OTP entry. Production auth remains unavailable; no migration or security-policy relaxation outside this local number restriction. Prior report/test evidence remains historical, with new evidence under docs/verification/v0.1.2/.

> The approved v0.1.1 candidate [OTP retry supplement](phase-1-v011-otp-retry.md) supersedes only public demo request numerical limits and adds resend/retry metadata. Original v0.1.0 contract/export provenance remains; no route or authorization change.

Current contract revision CP1-01 v1.0, implemented in the isolated phone-demo candidate (P1-021). Supersedes public email inputs from the historical P1-016/checkpoint015 guide. EXT-01/EXT-02 remain unresolved. This records implemented routes, not academic acceptance. The local generated API version0.0.0 is not an established release tag. Broader amended regressions and cumulative delivery remain P1-022/P1-023 work.

## REST operations

| Operation | Success / documented responses | Request/security |
| --- | --- | --- |
| `GET /api/v1/auth/csrf/` | 200 | No required public Bearer |
| `POST /api/v1/auth/login/request/` | 202, 400, 403, 413, 415, 429, 503 | No required public Bearer; Django CSRF required; phone; isolated demo only |
| `POST /api/v1/auth/registration/request/` | 202, 400, 403, 413, 415, 429, 503 | No required public Bearer; Django CSRF required; phone and original public role; isolated demo only |
| `POST /api/v1/auth/session/login/verify/` | 200, 400, 403, 429, 503 | No required public Bearer; Django CSRF required; purpose-bound challenge_id and8digit code; previous browser cookie when present |
| `POST /api/v1/auth/session/logout/` | 204, 400, 401, 403, 503 | No required public Bearer; Django CSRF required; valid cookie or validated Bearer; conflicting proofs403 |
| `POST /api/v1/auth/session/refresh/` | 200, 400, 401, 403, 503 | No required public Bearer; Django CSRF required; existing narrow refresh cookie only |
| `POST /api/v1/auth/session/registration/verify/` | 201, 400, 403, 429, 503 | No required public Bearer; Django CSRF required; purpose-bound challenge_id and8digit code; previous browser cookie when present |
| `GET /api/v1/dashboards/athlete/` | 200, 401, 403, 503 | Bearer access; current PostgreSQL session/User |
| `GET /api/v1/dashboards/coach/` | 200, 401, 403, 503 | Bearer access; current PostgreSQL session/User |
| `GET /api/v1/me/` | 200, 401, 503 | Bearer access; current PostgreSQL session/User |
| `PATCH /api/v1/me/profile/` | 200, 400, 401, 403, 503 | Bearer access; current PostgreSQL session/User; Django CSRF required; display_name only |

## Inputs and representations

POST requests use JSON and the exact schema fields; unknown fields fail400. Registration request: `phone`, `role` (ATHLETE/COACH). Login request: `phone`. Accept national `09xxxxxxxxx` or international `+989xxxxxxxxx`, normalize Persian/Arabic decimal digits and outer spaces, and store canonical E.164. Reject internal separators, controls, bidi characters and other formats. Public email request fields now fail400; Administrator email/password/TOTP remains independent. Both verification operations: `challenge_id` UUID and exactly8digits `code` (Persian/Arabic digits normalize). Refresh/logout: empty JSON object; no JSON refresh token or client-selected session UUID. PATCH profile: `display_name` only. GET bootstrap returns `csrfToken`; retain masked material only in memory and send `X-CSRFToken` with the current cookie for unsafe requests. Authentication rotates CSRF; reacquire it before subsequent mutations. HTTPS clients must also send the matching permitted Origin/Referer.

Request success202 has `message`, `challenge_id`, `expires_in` (300), `demo_mode=true` and nullable `demo_otp`. Only explicitly allowlisted synthetic numbers receive the actual generated challenge code transiently; all other numbers receive null, including decoys. Allowlisted account-ineligible requests retain the same generic envelope and decoy-code shape, without creating a user or disclosing eligibility. The demonstration proves code consumption, NOT phone ownership or SMS delivery. Never log, persist, screenshot or copy these codes into evidence. Registration verification201 returns `access_token`, `token_type=Bearer`, bounded `expires_in`, `account`; login verification200 returns the same shape for the existing public identity. Refresh200 returns only the access representation, with no rotated cookie or identity claims substituting for `/me/`. Logout204 has no response body and matching cookie deletion.

Own account includes `id`, nullable `email`, nullable `phone`, `identity_kind` (EMAIL/PHONE_DEMO), `verification_method` (LEGACY_EMAIL/DEMO_OTP), `phone_verified`, `role`, `profile.display_name`, `email_verified`, `profile_complete`; Coach alone includes backend-controlled `coach_verification_status`. New demo identities have null email, canonical phone, DEMO_OTP method and false phone_verified/email_verified; genuine phone-verification timestamp remains null. Dashboard returns `{account: ...}` for the complete matching role. These are real persisted values; no assessment/medical/financial fields. The profile update returns the current account representation.

## Demo availability and legacy compatibility

Phone request and verification return503 when demo configuration is disabled; production/deployed wrappers reject an enabled disclosure flag at startup. No production phone-authentication mechanism exists until a genuine SMS delivery/ownership contract is separately approved. Enabled disclosure requires the exact dedicated profile/database, private canonical synthetic allowlist, trusted gateway and loopback-only ingress. Forged forwarded loopback headers do not bypass the transport-peer check. Existing valid eligible EMAIL sessions remain accepted under the approved lifetime policy, but the new public login is phone-only. No existing environment has been cut over: unknown/real legacy users cannot lose their re-login path without a separate owner decision. New phone-demo uses separate volumes and preserves every original database.

Errors have stable `code`, Persian `message`, `request_id`, optionally `field_errors`. Invalid syntax is400; missing/invalid public session401 with Bearer challenge; CSRF/role/completion/conflicting-session authorization403; abuse429; required storage/key/control unavailability503. Wrong/expired/consumed/ineligible OTPs fail generically without account enumeration. Do not infer account existence from validation. Unknown fields and malformed JSON receive safe errors, never parser stack traces. Exact endpoint-specific status sets and field constraints remain in the generated schema.

## Session and cookie contract

D18 places only verification POSTs under `/api/v1/auth/session/`; obsolete `/api/v1/auth/registration/verify/` and `/api/v1/auth/login/verify/` do not exist. Preserve refresh Path `/api/v1/auth/session/`, HttpOnly/Strict/host-only and deployed Secure. Local `fcp_refresh` becomes `__Secure-fcp_refresh` in deployed HTTPS. Successful verification atomically replaces only a valid prior browser context; failed OTP/CSRF does not revoke it, other devices survive and stale/revoked proofs cannot resurrect.

Q27 Option A: fixed256bit refresh credential,24hour absolute session, at most300second access capped at unchanged expiry. Every authorization checks PostgreSQL/current User. Refresh has no rotation, reuse detection, sliding expiry, response cookie rewrite or session timestamp write. Logout revokes current proved authority atomically, old access/refresh deny after commit and independent sessions survive. Conflicting known cookie/Bearer sessions403 without revoking either; known ended context can be cleared idempotently. Previously authorized work may finish.

## Django Admin and schema visibility

Admin HTML routes are deliberately outside the public JWT REST schema. `/admin/login/` GET/POST establishes only a password partial session; `/admin/security/verify/` GET/POST chooses TOTP or one unused recovery code; `/admin/security/enroll/` GET/POST requires controlled grant and then TOTP confirmation; `/admin/logout/` POST uses Django CSRF. Current epochs, factor/device, category, permissions and timeout gate all privileged Admin views and `/admin/api-schema/`, `/admin/api-docs/`. Public JWTs do not authorize them; Admin cookies do not authorize public APIs. Read-only account/status views expose no password/security-secret editing.

Local nonproduction `/api/schema/` and `/api/docs/` provide generated OpenAPI and vendored Swagger assets. Production omits those public routes; the permitted MFA-gated Admin documentation remains. There are no public password/MFA reset operations. `provision_admin`, `reset_admin_password`, `reset_admin_mfa` are explicit operations-only management commands, documented in012/015setup.

## Reproduce representative calls safely

From PowerShell, `Invoke-WebRequest http://localhost:8087/api/v1/auth/csrf/ -UseBasicParsing` should return200 and a masked proof/cookie; never copy those values to evidence. `curl.exe -i http://localhost:8087/api/v1/me/` without proof returns401 and a Bearer challenge. A POST refresh without CSRF returns403; with correctly acquired CSRF but no refresh proof it returns401. The actual [12 representative HTTP probes](../verification/cp1-01/cumulative/final-api-probes.json) passed, and [current HTTP OpenAPI identity](../verification/cp1-01/cumulative/final-openapi-identity.json) records the delivered11operations. Export tags/operationIds reflect the HTTP generator; request/response/security contracts are unchanged. Current523PostgreSQL/application/security, Admin/operator recovery, phone-browser coordination/restoration/logout and localTLS regressions passed; [current evidence](../verification/cp1-01/cumulative/README.md) retains failures, exact sources and independent reproduction. Historical email results are not phone-authentication proof. A planned curl example is not a successful authenticated test. Ownerhuman018PASS is recorded; final019technicalreconciliation42passed+2academicqualifications. EXT-01/02 remain unresolved.

See current [SRSv1.1](../specifications/phase-1-srs-v1.1.md), [architecture](../architecture/phase-1-delivered-architecture.md), [phone-demo guide](../demo/phase-1-phone-professor-demonstration.md) and [verification](../verification/cp1-01/cumulative/README.md). SRSv1.0/P1-016 remain explicitly historical; the current report must be paired with its phone-candidate PDF.

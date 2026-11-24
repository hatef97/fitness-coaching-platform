# P1-004 registration request and asynchronous email

Implemented scope: Persian `/register`, CSRF-protected registration request,
role-bound pending challenge, generic eligibility handling, Redis limits, encrypted
outbox and real local SMTP. Verification/User creation and returning-user login
remain P1-006 and P1-005/P1-008. This is not full registration or Phase 1 acceptance.

## Request and persistence

`POST /api/v1/auth/registration/request/` accepts only `email` and `role`
(`ATHLETE`/`COACH`). The shared canonical ASCII policy remains authoritative.
Unknown fields are rejected. JSON is bounded to 16 KiB. Every unsafe request
requires Django CSRF proof; the safe masked-token bootstrap is documented in
the generated OpenAPI alongside the real request operation.

For valid input, Redis atomically applies a 60-second email cooldown, five requests
per email/15 minutes, twenty/email/day, twenty/IP/15 minutes and one hundred/IP/day.
Canonical client IP comes only from the existing trusted gateway boundary.
Eligibility is evaluated only after controls and code protection. Every eligible
or decoy request returns 202 with the same generic message, random challenge ID
and advertised 300-second lifetime. No eligibility/status endpoint exists.

The module generates eight cryptographically random decimal digits, including
leading zeros, with five-minute expiry. HMAC-SHA-256 binds the challenge ID,
purpose, canonical email, original category, subject and code using a separate
pepper. Only the digest and a short-lived Fernet-encrypted mail payload persist.
The eventual verifier must recheck these invariants and cannot trust client roles.
There is no verification endpoint in this ticket.

A short PostgreSQL advisory transaction lock serializes challenge replacement for
the email/purpose. Resend creates a new challenge and invalidates prior unconsumed
ones, erasing their payloads. Original roles remain unchanged on old challenges.
Existing public/Admin/inactive accounts get decoy state and are never modified or
signed in. No User or profile is created by a request or mail delivery.

## Worker and failure behavior

The same backend image runs `deliver_auth_mail` as a separate process. Each claim
uses `select_for_update(skip_locked)`, a thirty-second lease and one challenge.
The transaction commits before SMTP. Django's real SMTP backend uses a ten-second
timeout. Three total attempts use 15/60-second retries. Terminal delivery,
suppression, replacement and expiry erase code ciphertext; temporary metadata has
the approved 24-hour cleanup policy. Late workers update only their matching
current lease and cannot revive invalidated/consumed state.

SMTP acceptance and database acknowledgement cannot be atomic: a crash may cause
a duplicate email containing the same still-valid code. No exactly-once claim is
made. Replay-safe verification remains a later transaction boundary. Redis/DB/key
failures deny request issuance; the request never waits for SMTP. Failed workers
print only an outcome class, never email bodies, recipients or codes.

Web receives independent `OTP_PEPPER_FILE`, `LIMITER_PEPPER_FILE` and
`OTP_MAIL_KEY_FILE` mounts. Worker receives only its DB/Django/mail-encryption
material, not limiter/OTP peppers or operator credentials. Existing secret files
are preserved by preparation. Local Mailpit is private and loopback-gateway
accessible. Deployed settings continue to exclude local Swagger/inbox behavior;
provider configuration and deeper fault/timing/header checks are P1-005 work.

API errors contain machine code, Persian message, request ID and only supported
serializer field errors. A review found malformed JSON exposing parser exception
detail; it is now suppressed and regression-tested. No backend exception text is
intentionally serialized. Sensitive functions use Django reporter annotations.

## Frontend and documentation boundary

The form uses native labeled controls, Persian guidance, direction-isolated email,
memory-only challenge state and real server responses. Its sixty-second countdown
helps with resend; server time/Redis remain authoritative. Errors leave the form
usable. It states conditional email delivery and future email verification, never
claiming an account/session already exists. The root link opens the real form.

The approved drf-spectacular/sidecar dependencies generate OpenAPI 3.1 and local
Swagger assets. `/api/docs/` and `/api/schema/` are local/demo interfaces. The
[packaged schema](../api/phase-1-openapi.json) documents only implemented operations.
Full Swagger authentication/session contracts will expand with later tickets.
Static volumes need an explicit additive asset refresh after image rebuilds.

## Use Case contribution: request registration code

| Actor | Goal and actual boundary |
| --- | --- |
| Guest | Select Athlete/Coach, request a code, receive generic feedback and eligible local mail. No account exists yet. |
| Mail worker | Deliver/suppress protected pending messages with bounded retries and erasure; not a new business microservice. |
| Professor | Reproduce both role requests with the local inbox, inspect API/DB evidence and responsive Persian UI. |

## Activity contribution: implemented request-to-mail path

```mermaid
flowchart TD
  A[Guest opens Persian registration form] --> B[Acquire masked CSRF proof]
  B --> C[Submit email and public role]
  C --> D{Valid CSRF and JSON input?}
  D -- No --> E[Persian error; no pending identity]
  D -- Yes --> F{Shared Redis limits and keys available?}
  F -- No --> G[Generic limit or unavailable response]
  F -- Yes --> H[Generate protected code and bound pending context]
  H --> I[Lock email/purpose; evaluate eligibility; invalidate old pending context]
  I --> J[Persist eligible or decoy challenge without User]
  J --> K[Return identical generic 202 acceptance]
  J --> L[Worker claims short lease and commits]
  L --> M{Eligible and unexpired?}
  M -- No --> N[Suppress or expire; erase payload]
  M -- Yes --> O[Send real SMTP outside DB transaction]
  O --> P{SMTP outcome}
  P -- Accepted --> Q[Mark sent; erase ciphertext]
  P -- Retryable within attempt bound --> R[Schedule bounded retry]
  R --> L
  P -- Exhausted --> S[Mark failed; erase ciphertext]
```

Actual schema: one business identity, two application-owned authentication support
tables and nine framework tables. Twelve total physical tables do **not** resolve
EXT-01's academic interpretation. EXT-02's deadline also remains unresolved.

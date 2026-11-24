# Controlled Administrator provisioning and first enrollment

P1-012 is implemented and verified within scope. This extends the proven
[P1-003 Device/gate](p1-003-administrator-gate.md); it does not complete Phase1,
returning login (P1-013), recovery authentication (P1-014) or resets (P1-015).
No approved requirement IDs or acceptance mappings change.

The explicit Administration web profile routes Django-rendered login, enrollment,
factor verification and logout under `/admin/`. Ordinary profiles retain denial.
PostgreSQL-backed Django sessions retain the existing HttpOnly, SameSite=Strict,
`Path=/admin/` contract, Secure in deployed mode. Public Bearer credentials do not
authenticate Administration. Production wrapper settings retain local Swagger
denial. The five-minute password-only session grants no privileged access.

Only the operations profile mounts the read-only individual operator store. It
validates the hidden credential hash and action permission, prompts twice for the
strong Administrator password, and confirms the concrete UUID/action/reason.
Unavailable hidden terminal input fails before the getpass echo fallback reads a
secret. Web and mail-worker processes never mount the authorization store.
Host/root access remains in the approved trust boundary. No external helpdesk
identity workflow or operator application category is introduced.

Provisioning atomically creates the dedicated active staff Administrator with
Argon2 and `accounts.view_user`, the 15-minute 256-bit enrollment grant's HMAC and
the verified-operator audit event. The grant is written exclusively to a new
private output file; an existing file is never overwritten. Generic createsuperuser
and changepassword commands fail. Failed/denied attempts record a bounded outcome,
using a clearly unverified claim until operator verification actually succeeds.

Enrollment locks User → Grant → Device and checks password-session/security/MFA
versions, ownership, expiry and single use. A consumed grant creates one pending
Device with a random encrypted20-byte secret. Only its server-side pending session
can see local Segno QR/manual material before confirmation. TOTP uses django-otp,
six digits,30-second steps,±1 tolerance, no drift and locked replay/throttle state.
Confirmation and ten independent128-bit HMAC-only recovery records plus audit are
atomic. Confirmation consumes the accepted step before privilege; no password-only
or unconfirmed Device can pass the full gate. A fresh session key binds the verified
factor, and the original response alone presents recovery codes. Confirmed QR,
secrets and codes have no later redisplay endpoint. No external QR service is used.

Key/audit failures roll back confirmation and fail closed. A lost successful
initial presentation cannot be reconstructed; the later controlled P1-015 recovery
workflow is required. Starting enrollment consumes its grant; losing the pending
session similarly requires controlled recovery, without a public reissue bypass.
Private material must never enter ordinary logs, exception reports, traces,
screenshots or academic evidence. Browser fixtures suppress failure DOM snapshots
and sanitize private input errors; retained screenshots mask QR/secrets/code lists.

```mermaid
flowchart TD
  O[Authorized host operator] --> H[Hidden credential and action permission]
  H --> C[Confirm target UUID action and nonsecret reason]
  C --> T[Atomic dedicated Admin plus grant digest plus audit]
  T --> F[New private grant file]
  F --> P[Administrator password and CSRF]
  P --> G[Locked single-use grant and current epochs]
  G --> Q[Pending encrypted Device and local QR]
  Q --> V[CSRF and authenticator confirmation]
  V --> R[Atomic confirmed Device plus ten recovery digests plus audit]
  R --> S[Verified Django session and initial codes response]
  S --> A[MFA and permission gate]
  H -->|denied| D[Secret-free denial audit]
  G -->|invalid| B[No privilege]
  V -->|invalid or unavailable| B
```

Use cases contributed: authorized operator provisions dedicated Administrator;
Administrator enrolls authenticator with operator-issued grant; Administrator
privately records the initial emergency codes. Unverified actors and incomplete
factors are denied. Read-only administrative account functions belong to P1-013.

[Physical ERD](../database/phase-1-physical-erd.md),
[setup](../setup/p1-012.md) and [actual evidence](../verification/p1-012/README.md)
identify implemented structures and remaining verification. EXT-01/EXT-02 remain
unresolved;18 physical tables do not establish academic12-table compliance.

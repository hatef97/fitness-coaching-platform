# Phase 1 Activity diagrams

CP1-01v1.0/P1-023 current behavior, 2026-11-23; supersedes the historical public email activity. Decisions belong to Django/PostgreSQL unless marked browser/operator. EXT-01/EXT-02 remain unresolved; scenario evidence and academic acceptance are separate.

## Registration, login and onboarding

```mermaid
flowchart TD
  A[Browser obtains masked Django CSRF] --> Z{Enabled isolated demo and trusted loopback client?}
  Z -->|No| D[Account-independent validation, limit or unavailable response]
  Z -->|Yes| B[Submit canonical Iranian phone and original role or login purpose]
  B --> C{Syntax and common abuse controls?}
  C -->|No| D[Account-independent validation, limit or unavailable response]
  C -->|Yes| E[Store expiring PHONE_DEMO challenge digest; generic202]
  E --> F[Allowlisted synthetic number: transient actual code; otherwise null]
  F --> G[Browser submits challenge UUID and8digit OTP under session prefix]
  G --> H[Check CSRF and verification limits; lock purpose-bound challenge]
  H --> I{Code/context/current account and previous browser proof valid?}
  I -->|No| J[Commit applicable failed-attempt state; no new authority]
  I -->|Yes| K{Registration or login?}
  K -->|Registration| L[Atomic create User and required matching profile]
  K -->|Login| M[Use existing bound eligible public User]
  L --> N[Same transaction: revoke only valid previous browser session, consume challenge, create replacement]
  M --> N
  N --> O[Commit; narrow HttpOnly refresh cookie and memory-only access; rotate CSRF]
  O --> P{Valid persisted display name?}
  P -->|No| Q[Only own profile/name, bootstrap, refresh and logout]
  Q --> R[CSRF-protected owned PATCH validates and persists name]
  R --> S[Matching role dashboard]
  P -->|Yes| S
```

Uniqueness/transaction failure leaves no partial User/profile/session. Phone/channel/purpose replacement serializes through the approved advisory lock. Allowlisted ineligible contexts retain the same generic/code shape as decoys but never authenticate; other numbers never receive a code. Demo consumption does not prove phone ownership. New phone rows require no email or genuine verification timestamp. Historical EMAIL outbox rows/worker remain compatible but are separate from public phone authentication. Deployed settings reject disclosure-enabled startup, and phone auth is unavailable without an approved real SMS mechanism. No perfect constant-time claim.

## Refresh, logout and late browser responses

```mermaid
flowchart TD
  A[Reload or expired access] --> B[Browser captures authentication generation; bounded single refresh]
  B --> C[CSRF plus existing narrow cookie]
  C --> D[Lock PublicSession then current User]
  D --> E{Live unexpired public session and eligible account?}
  E -->|No| F[Deny or unavailable; no authority and no resurrection]
  E -->|Yes| G[Issue access capped at unchanged absolute expiry; no token/session rewrite]
  G --> H{Browser generation still owns response?}
  H -->|No| I[Discard late response]
  H -->|Yes| J[Memory-only access and owned identity]
  J --> K[Logout intent captures account and session binding]
  K --> L[CSRF plus validated current cookie/Bearer proofs]
  L --> M{Proofs identify conflicting known sessions?}
  M -->|Yes| N[403; revoke neither]
  M -->|No| O[Sorted session locks; revoke proved current row and commit]
  O --> P[204 and exact cookie deletion; clear memory and notify peer tabs]
  P --> Q[Later old access/refresh denied; independent sessions remain]
```

The browser's finite deadlines cover CSRF/fetch/body and applicable lock acquisition. An unavailable logout does not claim server revocation; a user can retry or explicitly clear only local state with truthful guidance. Already-authorized in-flight work may finish, but later generation checks prevent stale identity rendering. No promise of cancelling committed writes.

## Administrator enrollment, login and recovery

```mermaid
flowchart TD
  O[Operator verifies authority and target] --> A[Operations-only hidden credential and exact action permission]
  A --> B{Provision or approved reset?}
  B -->|Provision| C[Create dedicated Admin and exclusive private grant; atomic audit]
  B -->|Password reset| D[Lock User; replace validated hash; advance session epoch; atomic audit]
  B -->|MFA reset| E[Lock User; advance both epochs; invalidate old Device/codes/grants; new private grant; atomic audit]
  C --> P[Administrator password partial session]
  D --> P
  E --> P
  P --> F{Current confirmed factor available?}
  F -->|No| G[CSRF plus valid operator grant; pending local QR/secret]
  G --> H[User then Device lock; valid TOTP confirms enrollment]
  H --> I[Present10emergency codes once; persist only HMAC digests]
  F -->|Yes| J[Choose TOTP or one unused emergency code]
  J --> K[Shared limits; User then Device then applicable Code lock]
  K --> L[Atomically accept replay step or consume code plus security audit]
  I --> M[Recheck current epochs and establish verified Django session]
  L --> M
  M --> N{Current category, factor, epochs, permissions and timeout valid?}
  N -->|Yes| Q[Permitted read-only Admin and gated API docs]
  N -->|No| R[Deny privileged access]
  Q --> S[CSRF-protected Django Admin logout]
```

Any failed operator authorization/output/audit/transaction step cannot complete a reset. Private output cleanup encloses commit and removes only that invocation's new file. Password reset preserves MFA version/device/unused codes; MFA reset invalidates them and requires enrollment. A factor accepted before reset may remain consumed but its old session cannot authorize after reset. Factor consumption commits before Django session persistence: later session storage failure can spend a code while granting no privilege. No guaranteed code rollback after every failed HTTP response.

These finite diagrams omit UI validation loops and worker retry internals without changing their documented security behavior. See [architecture](phase-1-delivered-architecture.md), [API contract](../api/phase-1-contract.md) and ticket evidence for actual failure/race tests; diagrams are design/inspection artifacts, not executed tests.

![Standalone diagram](diagrams/phase-1-public-activity.svg)

![Administrator recovery activity](diagrams/phase-1-admin-activity.svg)

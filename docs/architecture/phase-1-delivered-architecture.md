# Phase 1 delivered architecture

## CP1-01 current candidate addendum

2026-11-23: approved CP1-01v1.0 supersedes the public-email flow described in the historical P1-016 sections below. The new isolated phone-demo candidate uses the same modular monolith and frontend stack. No pre-existing environment has been cut over. Full diagrams/SRS/catalog/report renewal remains P1-023 work; this addendum records the implemented boundaries without claiming cumulative acceptance.

- Public request endpoints accept canonical Iranian phone, not email. Only the explicitly enabled exact local profile/database, trusted loopback ingress and private synthetic allowlist may disclose a real transient demo code. Nonallowlisted numbers receive null; ineligible allowlisted contexts retain a generic decoy. Production phone authentication is unavailable pending separately approved real SMS ownership verification.
- PostgreSQL persists distinct PHONE_DEMO identity and demo confirmation, with null email/genuine ownership proof; preserved EMAIL identities retain their data/session rules. accounts0005/public_auth0003 are applied on the new separate volume. Original account IDs, non-null email uniqueness, profiles, Administrator credentials/factors and sessions are preserved by expansion.
- The browser renders the actual code beneath its verification form only in transient component state, with a no-ownership warning. It clears on success/expiry/resend/contact change/unmount. New codes never enter the historical SMTP outbox. The retained worker exists for historical encrypted EMAIL rows and approved temporary-state housekeeping.
- D18 paths/cookie scope, PostgreSQL session authority, nonrotating Q27-A, CSRF, role/ownership and cross-tab generation protections remain. Current scoped PostgreSQL tests exercise phone consumption/replacement/races/rollback, not simulated inbox delivery.
- Next.js/React/TypeScript/CSS Modules/local Vazirmatn now share a cohesive RTL design system and genuine account/profile/dashboard views. No later-phase coaching/payment/chat/analytics features or fabricated metrics were introduced.
- Administrator authentication stays email/password/TOTP/recovery. Its read-only account projection now shows phone and the explicit demo/nonownership method; no new identity edit or credential surface.

Docker recovery assessment is [recorded separately](../verification/cp1-01/recovery/README.md). No engine restart or architecture change was used. The2GiBVM suffered a globalOOM during the timeout incident; exact trigger remains qualified. Serialize heavy work and avoid bulk-starting old test stacks.

## Historical P1-016 description

Documentation candidate: P1-016, 2026-11-23. Application behavior is the uncommitted P1-015 checkpoint; documentation changes do not establish a Git release. The approved G1–G6 technical plan, Q27 Option A and narrow D18 amendment govern the implementation. EXT-01 and EXT-02 remain unresolved. Phase 1 delivery/academic acceptance is incomplete until the cumulative gates are reconciled.

```mermaid
flowchart LR
  B[Persian RTL browser] --> G[Caddy: sole shared origin]
  G --> N[Next.js: public pages and assets]
  G --> D[Django DRF: /api/v1 and gated /admin]
  D --> A[accounts: identity and owned profile]
  D --> P[public_auth: OTP and public sessions]
  D --> M[admin_security: password MFA and epochs]
  M --> U[security_audit: protected events]
  A --> DB[(PostgreSQL authority)]
  P --> DB
  M --> DB
  U --> DB
  P --> R[(Redis abuse counters)]
  M --> R
  W[Same backend image: bounded mail worker] --> DB
  W --> SMTP[Local Mailpit or deployed TLS SMTP]
  O[Explicit one-shot operations profile] --> M
  O --> DB
  S[Restricted operator store] --> O
```

## Boundaries and implemented surfaces

The backend is a Modular Monolith, with separate Django apps and service interfaces. Next.js handles presentation/navigation and calls relative same-origin Django APIs. It neither owns business authorization nor proxies refresh credentials through authenticated SSR. PostgreSQL stores identities, role profiles, challenges/outbox, public sessions, Admin factors/grants/codes, protected audits and Django infrastructure. Redis stores bounded abuse counters; it is not the authority for public session validity. Mail delivery is a separate bounded worker process of the same backend image, with short PostgreSQL leases and SMTP outside the claim transaction. Duplicate mail is possible after a crash; successful OTP consumption remains single-use.

The sole exposed gateway routes public pages to Next.js and `/api/`, `/admin/` and Django static assets to Django. Local/demo Mailpit routing is absent from production. Explicit trusted proxy addresses and normalized peer forwarding prevent submitted headers from changing limiter identity. No arbitrary backend port is published. Sensitive responses use `no-store`; security headers and exact allowed hosts/origins are environment configuration. Actual deployed Internet SMTP/HTTPS are not claimed by local test evidence.

Public pages are `/register`, `/sign-in` (both include OTP verification states), `/complete-profile`, `/account/profile`, `/athlete/dashboard` and `/coach/dashboard` (plus the entry page). The backend returns persisted account information; dashboards contain no later-phase coaching data. Persian RTL and local Vazirmatn are used, with LTR isolation for identifiers. Coach registration means UNVERIFIED credentials. Public email, category and verification/permission flags are read-only; only the owned display name can change.

## Public authentication and ordering

Email normalization trims and lowercases a validated ASCII address; dots and plus tags remain distinct. Request endpoints always return the same202 representation for syntactically valid eligible/decoy accounts, subject to identical limits. An eight-digit OTP expires after five minutes; at most five wrong attempts are durable. Resend uses the same operation after60seconds and invalidates earlier pending challenges of the same email/purpose. HMAC binds OTP to its challenge/context; short-lived mail material is encrypted. No pending User is created.

Registration verification locks its purpose-bound challenge and atomically consumes it, creates the matching User/profile and establishes a public session. Login binds an existing eligible public User and never creates/promotes one. D18 moves only these verification POSTs under `/api/v1/auth/session/`, allowing the existing narrow refresh cookie to accompany them. Successful verification atomically revokes only a valid prior browser session and creates its replacement; failed OTP does neither. Independent sessions remain valid; old access and refresh proofs deny after replacement. A stale cookie cannot consume an OTP to resurrect its session.

Access JWTs use the approved fixed algorithm/claims and live only in browser memory. Every protected request validates signature/claims, current PostgreSQL session, current eligible User and relevant role/ownership/completion. Access lasts at most300seconds, capped at the24-hour absolute public session expiry. The256-bit refresh credential exists only in its HttpOnly cookie and as a database digest. Q27 Option A has no rotation, reuse detection or sliding extension; refresh reads locked authoritative state and issues access without rewriting the credential/session. Logout locks proved rows, rejects conflicting proofs without revoking either, commits current-session revocation and deletes the matching cookie before successful204. Previously authorized in-flight work is not cancelled retroactively.

The browser uses generation-owned memory state, a single refresh per generation, a bounded same-origin Web Lock, finite network budgets and account/session-bound retries. Peer notifications carry no tokens or profile data. Late responses cannot repopulate an obsolete generation. Unknown authentication outcomes clear potentially stale local/peer identity; known OTP rejection preserves a valid prior identity. Browser failure is never a server revocation success claim.

## Cookies, CSRF and administration

| Cookie | Path | Local HTTP | Deployed HTTPS |
| --- | --- | --- | --- |
| Public refresh | `/api/v1/auth/session/` | `fcp_refresh`, HttpOnly, Strict, host-only | `__Secure-fcp_refresh`, same attributes plus Secure |
| Django CSRF | `/` | `fcp_csrf`, HttpOnly, Strict, host-only | same plus Secure |
| Admin session | `/admin/` | `fcp_admin_session`, HttpOnly, Strict, host-only | same plus Secure |

All unsafe public operations, including pre-login request/verification and profile PATCH, explicitly enforce Django CSRF. A safe bootstrap returns only a masked CSRF token. Successful authentication rotates CSRF; clients reacquire material. An incomplete public account may read/update its own name, bootstrap CSRF, refresh and logout; it cannot enter a dashboard. Bearer authentication does not exempt an unsafe request from CSRF.

Django Admin uses a separate password backend, Django database sessions and a custom django-otp Device adapter. Dedicated category/staff/active/permission consistency, password-session hash, MFA confirmation, session/MFA epochs and actual permission gates apply to every privileged route, including account lists and protected API documentation. Password-only partial sessions expire after300seconds; verified sessions have8-hour absolute and30-minute idle limits. Library TOTP uses20random bytes, six digits,30-second steps and one adjacent-step tolerance, with accepted-step replay state and shared limits/backoff. Secrets are Fernet-encrypted with mounted key identifiers; unavailable keys fail closed.

Controlled provisioning requires a verified explicitly authorized operator and a new private15-minute single-use grant. Only pending enrollment shows the QR/secret; successful confirmation presents ten emergency codes once, then only HMAC digests persist. Password plus one unused code is an alternative second factor under the same privileged gate. Consumption and audit commit together; a later Django session-save failure can spend a code while granting no privilege.

Operator password reset advances the session epoch and preserves MFA material. MFA reset advances both epochs, invalidates old Device/codes/grants and sessions, and issues a new private enrollment grant. Both lock User before factors, require per-action authority, hidden input, explicit target/action/reason confirmation and atomic secret-free audit. No public reset or generic unaudited password-change path exists. Web/worker processes never receive the operator authorization store. Host root, host ACLs and authorized operational identity verification remain in the trust base.

## Data and evidence

The [physical ERD](../database/phase-1-physical-erd.md) describes18 actual tables:3 business,6 application security-support,9 framework/integration. The [conceptual ERD](../database/phase-1-planned-conceptual-erd.md) is separate Planned material. No later-phase table/module is implemented. [Migrations](../database/phase-1-migrations.md), [API contract](../api/phase-1-contract.md), [Use Cases](phase-1-use-cases.md) and [Activities](phase-1-activities.md) describe the same delivered behavior. Source/module evidence and all historical failures remain under verification/p1-001 through p1-016. The final015suite passed467backend/89host/46unit tests; additional WebKit cross-site engine closure remains a diagnostic limitation, while Linux core recovery passed. Do not infer universal browser or production behavior from those finite tests.

![Standalone diagram](diagrams/phase-1-architecture.svg)

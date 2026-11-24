# Fitness Coaching Platform — Phase 1 Technical Plan

> Approved 2026-11-24 local-demo amendment ([current instructions](phase-1-patch-012-demo-phone-usability.md)) supersedes earlier allowlisted/sample-only phone policy: every valid Iranian mobile may receive its real challenge in the exact guarded local demo. Registration and login still require explicit OTP entry. Production auth remains unavailable; no migration or security-policy relaxation outside this local number restriction. Prior report/test evidence remains historical, with new evidence under docs/verification/v0.1.2/.

> Approved v0.1.1 maintenance addendum: [demo request policy, atomic Redis retry and host-only operator scope](phase-1-patch-011-demo-limits.md). Existing architecture, routes,44IDs, PostgreSQL session authority and production security limits remain. No migration, active-demo reset, commit/tag/deploy or Phase2 is authorized.

> **Delivery status2026-11-24 (normative requirements unchanged):** CP1-01technicalimplementation/reconciliation and ownerhuman018review are complete within their scopes; current acceptance is [42technicalpasses +2academicqualifications](../releases/phase-1-acceptance.json). Historical planning/pending notices below retain provenance and are superseded for implementation status. Q27-A/D18/all44IDs unchanged. EXT-01/02unresolved; no unqualifiedacademic/professoracceptance orPhase2.

> **CP1-01 APPROVED / contractv1.0,2026-11-23:** Owner authorizes the reviewed phone-demo/UI amendment subject to stricter synthetic-only disclosure and legacy cutover safeguards. [Approved addendum](phase-1-amendment-01-phone-ui-proposal.md#binding-approval-addendum--cp1-01-v10) supersedes earlier proposal notices and affected email-only/UI wording. Implementation/evidence are in progress, not acceptance.44stable pairs/D18/Q27-A/Admin security remain;018humanreview and019finalacceptance are pending.



**Status:** Technical direction approved by the owner under G1–G6, subject to the safeguards and conditional verification gates below. Ready for ticket preparation after this review handoff and required tracker setup; the current action authorizes only this plan update.  
**Revision:** 0.2, owner approvals and clarifications recorded 2026-11-21.  
**Requirements baseline:** [Phase 1 specification revision 0.2](phase-1-specification.md) and [acceptance checklist revision 0.2](phase-1-acceptance-checklist.md). Their 44 requirement IDs and acceptance mappings remain unchanged.  
**Evidence status:** No application code, migration, dependency installation, compatibility build, application test result, screenshot, deployment, or academic acceptance is produced by this planning task.


## CP1-01 approved technical contract - revision0.3

The owner approved implementation on2026-11-23. The18revised specification/checklist rows and CP1-01v1.0 addendum supersede affected email-only statements below; old sections retain design provenance, not phone evidence.

- Keep the Modular Monolith/Next.js/React/TypeScript/CSS Modules/localVazirmatn architecture and unchanged Admin email/password/TOTP/recovery. No new UI framework or SMS dependency is required.
- Canonical public identity is Iranian E.164 phone from the approved two formats/digit policy. User email becomes nullable only for phone-demo identity; unique non-null historical/Admin email remains. Phone is nullable/unique for legacy/Admin rows; context CHECKs prevent fake email/proof/Admin-phone combinations. Explicit EMAIL SQL defaults preserve old writer compatibility during expansion.
- Add phone/channel metadata to the existing OTP table. Email outbox records remain untouched. PHONE_DEMO rows have no mail payload/SMTP-leased/sent state. Never rewrite historical challenge digests or convert email ownership into phone proof.
- Visible code is a response-only capability of an explicit dedicated local demo, synthetic allowlist and trusted-proxy-safe loopback caller. Nonallowlisted inputs never receive a code; allowlisted account-ineligible challenges remain decoys with common response semantics. Use transient component state, no logging/storage/traces/screenshots of secrets.
- Exact demo mode/profile/database/loopback/allowlist constraints fail closed; deployed/production wrappers reject enabled disclosure, and authorization rejects demo identities even with otherwise valid access/refresh. No real SMS exists; deployed phone authentication remains unavailable. Real phone_verified_at staysNULL; demo_otp_confirmed_at is not ownership proof.
- Preserve OTP8digits/300s/5attempts, all request/verification limits, canonical identity locks, atomic account/profile/session creation, D18verificationpaths/previous-current-session replacement, unchanged narrow refresh cookie, CSRF/JWT/Q27-A, owned profile/name/completion/role gates and stale-response/cross-tab/logout ordering.
- Existing environments are not cut over until safe aggregate/provenance inspection passes. Real or unconfirmed affected accounts require a separate compatibility decision. Confirmed synthetic legacy data/current sessions remain under existing lifetimes; after approved cutover no new public email login is provided. No phone guessing, account merge/reassignment, data reset or rollback that drops new identity data.
- Execute020schema/compatibility,021integratedregistration/UI,022returninglogin/profile/sessionflows,023fullregression/review/docs/safecaptures, then renewed018HTML/PDF/humanreview and019all44manifest reconciliation. Oldemailpasses remain historical. PreserveEXT-01/EXT-02.


## 1. Authority, skill inspection, and decision status

The approved specification/checklist, interview approvals, [AGENTS.md](../../AGENTS.md), and [PROJECT_RULES.md](../PROJECT_RULES.md) define the requirements. The [phases PDF](../references/project-phases.pdf) controls semester scope and schedule; the [detailed specification PDF](../references/project-specification.pdf) supplies architecture, business rules and security detail. Relevant reference pages are phases pp. 1–3 and detailed specification pp. 2, 5–8. The current approvals select the documented Python alternative and add mandatory Administrator MFA/recovery to Phase 1.

The installed skill inventory was inspected, including the actual instructions for `ask-matt`, `wayfinder`, and `codebase-design`. There is **no dedicated technical-planning skill**. `wayfinder` targets large unresolved efforts through decision tickets; that process is inappropriate for this approved, bounded phase and the instruction to create no tickets. The applicable [codebase-design skill](../../.agents/skills/codebase-design/SKILL.md) supplies the module/interface/seam vocabulary used here. This document is not a `wayfinder` map, a ticket set, or an implementation scaffold.

- **Approved baseline:** Django/DRF Modular Monolith, future Channels, Next.js/React/TypeScript, PostgreSQL, shared origin, Persian RTL, public email OTP, memory-only access JWTs, HttpOnly refresh cookies, server-tracked immediate revocation, dedicated Administrators with password/TOTP/recovery safeguards, and the complete academic delivery contract.
- **Approved technical direction:** G1–G6 approve the architecture, schema, public identity/session policies, Administrator safeguards, frontend, testing and delivery design recorded in Section 15. Earlier proposal/recommendation labels below describe approved design for future implementation, except conditional version pins, named alternatives and the candidate release name. They do not indicate delivered functionality. Backup/retention periods remain configurable documented implementation policies, without speculative additional academic acceptance obligations.
- **Approved Q27 Option A:** Phase 1 uses non-rotating opaque refresh credentials for a 24-hour absolute session. Automatic refresh rotation and reuse detection are excluded. Section 7 records the trade-off and reassessment before a public production service involving sensitive later-phase data.
- **External dependencies:** The university's 12-table interpretation and conflicting academic deadline remain unresolved. No table-count waiver, fixed deadline, or academic compliance is inferred.

## 2. Recommended architecture and directory structure

### 2.1 One backend deployment, four Django apps

Use one Django project and PostgreSQL database. Keep the apps as **modules with explicit interfaces**, not microservices or independent deployment units. Do not add generic repository layers, an event bus, CQRS, a BFF, Celery, Kubernetes, or a separate authorization service for Phase 1.

| Django app / module | Owns | Interface used by callers and tests |
| --- | --- | --- |
| `accounts` | Custom User, AthleteProfile, CoachProfile; canonical email/name validation; category/profile invariants | Account creation inside a caller-owned transaction, own-profile query/update, eligibility and category checks |
| `public_auth` | Pending registrations/email OTPs, asynchronous OTP delivery state, public sessions, JWT issuance/validation, refresh/logout | Request/verify registration or login; validate current session; refresh; revoke current session |
| `admin_security` | Administrator password backend, TOTP Device integration, recovery codes, enrollment grants, privileged-session gate, operator procedures | Controlled provisioning/reset commands; password/second-factor/enrollment views; permission/MFA checks |
| `security_audit` | Secret-free security events and protected append-only audit interface | Record a validated administrative security event; restricted operator/reviewer queries |

Dependencies flow from public/admin authentication to `accounts`, shared security primitives, and the audit interface. `accounts` must not import a public-auth view or Administrator form. Audit recording must not depend on those views. HTTP serializers/views are adapters; transactional invariants live behind the corresponding module's interface. Use Django ORM directly within each module rather than hiding PostgreSQL behind a hypothetical multi-database abstraction.

A small plain-Python `shared` package holds genuinely shared canonical validators, a clock seam, secret-protection helpers and a Redis limiter adapter. The clock and mail-transport seams support controlled failure/time tests; production email still uses real SMTP. Avoid extracting one generic interface for every library call. Do not return OTPs, refresh tokens or MFA secrets through ordinary module result/debug representations.

### 2.2 Proposed repository layout — paths do not exist as implementation yet

```text
backend/
  pyproject.toml, uv.lock, manage.py
  config/
    settings/{base,local,test,production}.py
    urls.py, asgi.py
  apps/
    accounts/{models,services,api,serializers,permissions,admin}.py
    public_auth/{models,otp,sessions,delivery,api,authentication}.py
    admin_security/{models,backends,forms,views,middleware,admin_site}.py
    security_audit/{models,services}.py
    <each app>/migrations/ and tests/
  shared/{validation,clock,secrets,rate_limits}.py
  templates/admin_security/
frontend/
  package.json, package-lock.json, next.config.ts, tsconfig.json
  src/app/                         # App Router layouts and pages
  src/features/{auth,profile,dashboard}/
  src/shared/{api,validation,ui}/
  src/styles/{tokens,global}.css
  public/fonts/                   # Local font and license
tests/
  contracts/                      # Shared email/name fixtures
  e2e/                            # Shared-origin browser journeys
infra/
  compose.yaml, compose.test.yaml, Caddyfile
docs/
  references/                     # Existing PDFs, unchanged
  specifications/                 # Existing approved documents and this proposal
  architecture/, verification/, releases/phase-1/   # Future delivery artifacts
```

Use the existing installed `uv` tool to generate a hash-locked Python dependency graph after approval; do not install or generate a lock now. Use npm and a committed package lock for the frontend; no monorepo build framework is needed. Capture actual tooling versions and image digests in the delivered release manifest. The illustrated filenames are design recommendations, not files created by this action.

## 3. Conditionally approved version and dependency baseline — TP-05, TP-07, TP-09

Primary release documentation and package metadata were checked during planning on the project session date, 2026-11-21. G1 approves the technology direction; exact versions remain **conditional candidate pins**, not installed or integration-tested packages. During authorized implementation, resolve the full dependency graph, check security advisories, verify platform wheels/images, run Django checks and compatibility tests, and record exact locks/digests after verification. Specifically verify Next.js 16.4.6 / TypeScript 7.0.2 with an actual development-server build and served-page smoke check, a production build and served-page smoke check, and explicit type-checking. Retain commands and real outcomes. Do not suppress build/type errors, bypass dependency failures or silently downgrade dependencies; document and review any necessary change before adopting it. Never use `latest` or a prerelease tag in the reproducible demo.

| Area | Recommended version(s) | Rationale / compatibility and primary evidence |
| --- | --- | --- |
| Python | **3.14.10**, standard GIL build, Linux container | Patched maintenance release; Django 5.2 supports Python 3.14 from 5.2.8. Avoid moving this university project to the newest 3.15 line unnecessarily. [Python release](https://www.python.org/downloads/release/python-31410/), [Django compatibility](https://docs.djangoproject.com/en/5.2/releases/5.2/) |
| Django | **5.2.19 LTS** | Security-patched 5.2 baseline; extended support through April 2028. Prefer this stable LTS over adopting 6.x just for newer features. [Release](https://docs.djangoproject.com/en/5.2/releases/5.2.19/), [support policy](https://www.djangoproject.com/download/) |
| REST backend | **djangorestframework 3.18.3** | Supports Django 5.2; includes the 3.18.2 security fixes rather than freezing the older 3.16 reference-era release. [Release notes](https://www.django-rest-framework.org/community/release-notes/), [metadata](https://pypi.org/pypi/djangorestframework/3.18.3/json) |
| PostgreSQL / driver | **PostgreSQL 17.12**, **psycopg[binary] 3.3.9** | Supported PostgreSQL line with current maintenance fixes; no need to adopt newly released PostgreSQL 19. Pin the binary driver/wheels and recheck security updates when building the image. [PostgreSQL policy](https://www.postgresql.org/support/versioning/), [driver](https://pypi.org/project/psycopg/3.3.9/) |
| Access JWTs | **PyJWT 2.15.1** | Vetted JWT encoding/verification; custom DRF authentication adds the mandatory database session check. Do not implement JWT cryptography. SimpleJWT is an alternative, but its default access validation/refresh blacklist does not replace our per-request session check. [PyJWT](https://pypi.org/project/PyJWT/2.15.1/), [validation API](https://pyjwt.readthedocs.io/en/stable/api.html) |
| Secret protection | **cryptography 50.0.2**, **argon2-cffi 25.1.0** | Fernet for reversible OTP-delivery/TOTP secrets, Django Argon2 password hashing for Administrators; independent keys/peppers. [cryptography](https://pypi.org/project/cryptography/50.0.2/), [Fernet](https://cryptography.io/en/stable/fernet/), [Argon2](https://pypi.org/project/argon2-cffi/25.1.0/) |
| Administrator MFA / QR | **django-otp 1.7.5**, **segno 1.6.6** | Use the Device framework, middleware, OATH TOTP primitive and gated Admin integration; adapt storage/policies rather than writing TOTP cryptography. Segno generates local QR SVG, with no external QR service. [django-otp](https://pypi.org/project/django-otp/1.7.5/), [extension interface](https://django-otp-official.readthedocs.io/en/stable/extend.html), [Segno](https://pypi.org/project/segno/1.6.6/) |
| Redis / client | **Redis Open Source 8.10.3**, **redis-py 8.1.0** | Single private instance for atomic shared abuse limits, not public-session truth. Record upstream licensing with redistributed artifacts. [Release index](https://download.redis.io/releases/), [client](https://pypi.org/project/redis/8.1.0/), [upstream licenses](https://redis.io/legal/licenses/) |
| ASGI server | **uvicorn 0.54.0** | Serve the Django ASGI project; synchronous DRF/transactional ORM operations remain synchronous. Channels is deferred until real time is needed. [Release metadata](https://pypi.org/project/uvicorn/0.54.0/) |
| API documentation | **drf-spectacular 0.30.0**, **sidecar 2026.10.1** | OpenAPI 3.1 and locally served Swagger UI assets; no CDN dependency for the professor demo. [Generator](https://pypi.org/project/drf-spectacular/0.30.0/), [sidecar](https://pypi.org/project/drf-spectacular-sidecar/2026.10.1/) |
| Frontend runtime | **Node.js 24.22.3 LTS**, bundled **npm 11.19.1** | Patched LTS rather than a non-LTS/alpha runtime. [Node release](https://nodejs.org/en/blog/release/v24.22.3), [distribution metadata](https://nodejs.org/dist/index.json) |
| Frontend | **Next.js 16.4.6**, **React/react-dom 19.3.1**, **TypeScript 7.0.2** | Matching React/DOM versions meet Next's declared React peer range. Next documents TypeScript 7 CLI-based checking; do not opt into the incompatible JS compiler API path. Use the stable release, no canary or experimental cache features. [Next release](https://github.com/vercel/next.js/releases/tag/v16.4.6), [React metadata](https://registry.npmjs.org/react/19.3.1), [Next metadata](https://registry.npmjs.org/next/16.4.6), [TypeScript metadata](https://registry.npmjs.org/typescript/7.0.2), [Next TypeScript integration](https://nextjs.org/docs/app/api-reference/config/typescript) |
| Routing / local email | **Caddy 2.11.9**, **Mailpit 1.34.0** | Small shared-origin proxy with WebSocket-capable routing; local real SMTP/inbox without paid services. [Caddy release](https://github.com/caddyserver/caddy/releases/tag/v2.11.9), [Mailpit release](https://github.com/axllent/mailpit/releases/tag/v1.34.0) |
| Backend tests | **pytest 9.2.0**, **pytest-django 4.14.0**, **pytest-cov 7.1.0**, **freezegun 1.5.5** | Isolated PostgreSQL tests, transaction/concurrency tests, coverage evidence and controlled time. No arbitrary percentage gate is invented. [pytest](https://pypi.org/project/pytest/9.2.0/), [pytest-django](https://pypi.org/project/pytest-django/4.14.0/), [coverage plugin](https://pypi.org/project/pytest-cov/7.1.0/), [clock fixture](https://pypi.org/project/freezegun/1.5.5/) |
| Frontend tests | **Playwright Test 1.65.1**, **Vitest 5.1.1** | Real-browser integration plus Node-environment pure behavior tests. Let the reviewed lock resolve a supported Vite 8.x dependency; no jsdom/React Testing Library needed initially. [Playwright metadata](https://registry.npmjs.org/@playwright%2ftest/1.65.1), [Vitest metadata](https://registry.npmjs.org/vitest/5.1.1), [Vitest runtime requirements](https://vitest.dev/guide/) |
| Font / UI | **Vazirmatn 33.003** locally vendored; native controls and CSS Modules | Preserve the font's license. Avoid a component-library/RTL integration project for this small form-focused phase. [Upstream font release](https://github.com/rastikerdar/vazirmatn/releases/tag/v33.003) |

Important qualifications:

- django-otp's maintainer describes it as stable and maintained but with limited ongoing investment. Isolate it behind the Administrator MFA interface, monitor releases, and keep the proposed custom Device adapter small and thoroughly tested. A higher-level two-factor package may reduce UI work but would still need review against protected secret storage, controlled enrollment and operator recovery; it is not silently selected.
- No package combination has been installed or tested here. Metadata compatibility is not integration evidence. Build/lock verification is the first delivery slice's gate, including Python 3.14 wheels, React/DOM peers, Next/TypeScript development and production builds plus explicit type-checking, and the selected browser image matching Playwright.
- Use current Docker Compose Specification via the supported Compose plugin on Docker Desktop/WSL2 or Linux. Capture the actual host/Compose versions during setup. Pin reviewed container tags and resolved digests, including the base OS, rather than inventing digests now.
- Keep Django database work synchronous under ASGI and set `CONN_MAX_AGE=0`; omit PgBouncer/application pooling for Phase 1. Start with PostgreSQL's ordinary connection limit and a small number of app processes; measure before adding pooling. [Django ASGI guidance](https://docs.djangoproject.com/en/5.2/topics/async/)

## 4. Approved Phase 1 schema design and planned migrations — TP-04, TP-05, TP-06

### 4.1 Table classification and relationships

Recommend **nine application-owned tables: three business-domain tables and six authentication/security-support tables**. This classification is transparent engineering accounting, not an interpretation or satisfaction of the professor's 12-table requirement. Application-owned support tables are not mislabeled as automatically generated Django infrastructure. All tables below are **Planned**, not implemented.

| Table / owner | Proposed columns and relationships | Constraints, indexes and lifecycle |
| --- | --- | --- |
| `accounts_user` / accounts — business | `id UUID PK`; `email VARCHAR(254)`; `account_category VARCHAR(16)`; `display_name VARCHAR(80)` default empty; Django password hash/unusable-password field; `is_active`, `is_staff`, `is_superuser`; nullable `email_verified_at`; `admin_security_version BIGINT` and `mfa_version BIGINT`, both default 0; `created_at`, `updated_at`, nullable `last_login` | Unique canonical email; checks for allowed category, lowercased/trimmed/no-whitespace ASCII email under the proposed email policy; public category implies non-staff/non-superuser and verified email; Administrator implies staff, with superuser only if explicitly provisioned. Name may be empty during onboarding, otherwise DB character length 2–80; authoritative Unicode validation remains in the module. |
| `accounts_athleteprofile` / accounts — business | `id UUID PK`; `user_id UUID UNIQUE FK User`; `created_at` | Required for an Athlete; no biography, assessment or medical fields. Cascade with its User if a future authorized deletion procedure deletes that User. |
| `accounts_coachprofile` / accounts — business | `id UUID PK`; `user_id UUID UNIQUE FK User`; `credential_verified BOOLEAN` default false; `created_at` | Required for a Coach; status is read-only publicly and in the initial administrative UI. No credential records/review workflow in Phase 1. |
| `public_auth_otpchallenge` / public_auth — support | `id UUID PK`; `purpose REGISTRATION/LOGIN`; normalized `email`; nullable original `selected_category`; nullable `subject_user_id FK User` for login; internal `eligible`; `code_digest CHAR(64)`; nullable `mail_payload_ciphertext`; `created_at`, `expires_at`, nullable `consumed_at`, `invalidated_at`; `failed_attempts SMALLINT`; delivery status/attempt count, `next_attempt_at`, nullable `lease_until` | Purpose/category consistency checks; attempts 0–5; expiry after creation; index on email/purpose/creation and a partial due-delivery index. Stores expiring pending registration and the bounded mail outbox in the same module. No unverified User. Retain failed/expired challenge metadata for at most 24 hours; erase OTP ciphertext on send/terminal state/expiry. |
| `public_auth_publicsession` / public_auth — support | `id UUID PK` used as JWT `sid`; `user_id FK User`; `refresh_digest CHAR(64) UNIQUE`; `created_at`, `expires_at`, nullable `revoked_at` | Only public subjects allowed by the module; expiry after creation. Index user/expiry and active session lookup. No per-request last-seen write. Revocation never transitions back to active. Configurable cleanup default: remove expired/revoked rows after 30 days; missing rows always deny access. |
| `admin_security_admintotpdevice` / admin_security — support | UUID-backed custom django-otp Device; User FK; `issued_mfa_version`; `confirmed`; encrypted secret plus key identifier; `step=30`, `digits=6`, `tolerance=1`; `last_accepted_step`; creation/confirmation/use timestamps and library throttle state | One active device per Administrator for this phase; no public account may enroll. Protect secret at rest, preserve replay state transactionally. Use django-otp OATH implementation, not a hand-coded TOTP algorithm. Never redisplay a confirmed secret. |
| `admin_security_recoverycode` / admin_security — support | `id UUID PK`; `user_id FK User`; `issued_mfa_version`; `code_digest CHAR(64) UNIQUE`; `created_at`; nullable `consumed_at`, `revoked_at` | One-time consumption under lock; bind to the current MFA version. No plaintext stored after the initial response. Invalidated by MFA reset, not implicitly by an ordinary password reset. |
| `admin_security_enrollmentgrant` / admin_security — support | `id UUID PK`; `user_id FK User`; `token_digest CHAR(64) UNIQUE`; `issued_mfa_version`; `expires_at`; nullable `used_at`, `revoked_at`; verified `operator_id`; `created_at` | High-entropy, short-lived, single-use bootstrap authority. One active grant per Administrator, issued only by an authorized operator; never a public email OTP. New grant/MFA reset revokes the previous grant and pending enrollment. |
| `security_audit_event` / security_audit — support | `id UUID PK`; event/action; timestamp; outcome; nullable target User FK plus UUID target reference; verified operator ID or authenticated Administrator actor reference; correlation ID; bounded non-secret reason/metadata | Indexed by timestamp and target. Runtime interface is append-only; no public endpoint or edit/delete Admin action. Denied operator attempts distinguish an unverified claim from a verified actor. Configurable default retention 90 days, documented as an implementation policy subject to privacy/operational review. Never store credentials/code bodies. |

All time fields use timezone-aware UTC. Proposed stored category values are `ATHLETE`, `COACH`, and `ADMINISTRATOR`. Display-name completion is derived from a valid persisted name, not an independently editable completion flag. `display_name` lives on User to avoid duplicate sources of truth while each public category still has its required profile. Public Users receive an unusable password through the account-creation interface; the Administrator password backend explicitly rejects them even if inconsistent password data is injected in a test.

Framework accounting separately includes Django content types, groups/permissions and join tables, custom-User permission joins, sessions, Admin log, and migration history. Do not install DRF's token model or django-otp's plaintext-key/static-token plugins merely to obtain unused tables. The custom Device and recovery-code models above are application-owned support structures.

### 4.2 Concrete integrity strategy

1. **Email:** recommend `email` as Django's unique `USERNAME_FIELD`, with an ordinary unique database constraint plus database checks requiring the stored value to equal its lowercase/trimmed form and contain no whitespace. With the proposed ASCII-email restriction, canonical storage plus uniqueness enforces the approved case-insensitive identity rule, even if a direct write bypasses the serializer: noncanonical writes fail rather than creating a second account. No `citext` extension or redundant case-insensitive index is needed. An expression index on `Lower(email)` is an alternative if a later reviewed schema changes this invariant. [Django constraints](https://docs.djangoproject.com/en/5.2/ref/models/constraints/)
2. **Public profiles:** FK and one-to-one uniqueness enforce ownership/cardinality within each profile table. Correct profile/category pairing and exactly one matching public profile are enforced by centralized atomic creation/update interfaces and request-integrity checks. Ordinary PostgreSQL CHECK constraints cannot inspect another table; do not claim they do. No independent profile CRUD or category-changing Admin actions are exposed. If inconsistent profile/category rows are deliberately injected in a test, authorization fails closed. Deferred constraint triggers are an alternative only if stronger cross-table DB enforcement is subsequently required.
3. **Category/flags:** row-level checks enforce the three allowed categories, public flag restrictions and Administrator flag consistency. Django permission checks and the MFA/session gate remain required; a valid category or staff flag alone does not grant a privileged operation.
4. **Concurrency:** locks serialize OTP consumption, refresh/logout, and MFA/recovery consumption; the unique email constraint resolves races between different registration challenges. Catch uniqueness conflicts inside a savepoint, leave the existing User unchanged, and return the generic verification failure. Do not catch a database exception and continue in a broken transaction.
5. **Mutation surface:** own-profile serializers whitelist only `display_name`; reject attempted identity/category/verification/permission changes rather than silently accepting them. The initial Admin exposes only specifically permitted account/security views, not unrestricted default model editing that could bypass recovery or verification policies.

### 4.3 Migration order and compatibility

- Create the custom User in `accounts`' first migration and configure `AUTH_USER_MODEL` before any authentication/admin migration. Never migrate the default User and swap it later. [Django guidance](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/)
- Add only the approved Phase 1 profile/authentication/security-support structures as their vertical slices require them. Add explicit constraints and indexes through versioned Django migrations, using reviewed RunSQL only where the ORM cannot express a required database operation.
- Use Django database-backed sessions for Administrator sessions. Public sessions use their separate explicit table and must not share authorization with Admin cookies.
- Verify migration from empty PostgreSQL and from the preceding slice's populated schema. Check a repeated `migrate` is a no-op, run model/migration drift checks, inspect schema/constraints, and regenerate the physical ERD from actual schema after implementation.
- Later phases use additive migrations with safe data backfills before making new fields mandatory. Do not create engagement, payment, plan, medical-file or location tables now. Keep a separate semester conceptual ERD labeled Planned/Unresolved.
- Use separate migration-owner and runtime database credentials in deployed configuration. Protect audit rows against runtime UPDATE/DELETE; provisioning/recovery uses controlled operations, not a broadly writable public Admin model. Tests use dedicated test databases and credentials, never a development/demo/deployed database.
- Keep backup schedules and retention configurable and documented. The planning default for persistent environments is a daily custom-format PostgreSQL dump to a restricted encrypted destination with seven daily rotations; document and verify restore procedures where the release/environment requires them, and protect existing data before migrations. Match the dump client to PostgreSQL 17. Docker volumes alone are not evidence of encryption. These periods are implementation policies, not additional academic acceptance requirements; speculative operational enhancements require a genuine dependency before affecting acceptance scope. No environment or backup is produced by this plan.
- Document configurable temporary-state, expired-session and audit-retention defaults, purpose and cleanup behavior. Configurability must not weaken approved OTP expiry, single use, secret erasure or session revocation.

## 5. Public email OTP — TP-01, TP-06, TP-08

### 5.1 Approved concrete policy — G2

| Parameter | Approved Phase 1 policy |
| --- | --- |
| Supported email syntax | Phase 1 accepts validated ASCII addresses, including ASCII punycode domains, up to 254 characters. Reject Unicode email input with a Persian format message; do not silently transliterate. This Phase 1 restriction is explicitly approved under G2; Persian guidance must explain the supported input format. |
| Canonical identity | Existing approved trim + whole-address lowercase; preserve dots/plus tags. Validate using Django EmailValidator plus the approved whitespace policy. |
| Code | Eight decimal digits, generated by Python `secrets`, including leading zeros; normalize Persian/Arabic decimal input to ASCII before format validation. Never use non-cryptographic randomness. |
| Challenge lifetime | Five minutes from request creation; no successful verification at or after expiry. SMTP delay does not extend the pending registration. |
| Single use / attempts | Maximum five incorrect verification attempts per challenge; successful use, expiry, invalidation or exhaustion is terminal. |
| Resend | Same request operation with a 60-second email/purpose cooldown; a permitted new challenge invalidates earlier unconsumed challenges of that email/purpose. Never change an existing challenge's selected role. |
| Request limits | Per normalized email/purpose: five requests per rolling 15 minutes and 20 per 24 hours; per trusted client IP: 20 per 15 minutes and 100 per 24 hours. Apply before eligibility branching, including decoys. |
| Verification limits | Durable five-attempt challenge limit plus shared IP limit of 30 attempts per 15 minutes; malformed attempts also count against abuse limits. |
| Secret storage | HMAC-SHA-256 digest binding challenge ID, purpose, normalized email, original role/context and code with a separate server pepper; constant-time digest comparison. Short-lived mail payload encrypted using Fernet with a separate key. |
| Failure behavior | Wrong/expired/consumed/ineligible verification returns one generic failure. Redis/DB unavailability fails closed uniformly for the operation; never send or verify without its required controls. |

These limits are approved product/security decisions under G2 and must be verified with synthetic clients; they are not PDF-mandated numbers. No demo bypass or special always-valid OTP is permitted.

### 5.2 Request, asynchronous delivery and enumeration protection

For every syntactically valid request, first apply the same Redis abuse checks, generate a random challenge ID/code, compute the same class of digest/ciphertext, and record a challenge. Use an internal eligibility flag for cases that must never authenticate. Return the same 202 status, shape and Persian generic message regardless of account category/existence. Never expose eligibility, delivery status, role or existence through a challenge-status endpoint.

The HTTP request **does not contact SMTP**. A single bounded `deliver_auth_mail` management-command worker polls due challenge rows, uses `select_for_update(skip_locked)` to claim a short lease, commits, and then sends through Django's SMTP adapter. Suppress ineligible/decoy deliveries. The request path therefore does not wait for eligible-account-only SMTP latency. The worker is another process of the same backend image, not a new business microservice or a general job framework.

Propose a one-second polling interval, ten-second SMTP timeout, three total attempts with 15/60-second retry delays, and a lease long enough to cover that send attempt. Release database locks before SMTP. Erase ciphertext after successful/terminal delivery or expiry. A crash after SMTP acceptance may produce a duplicate email on retry: resend the same still-valid challenge/code, never claim exactly-once SMTP delivery. Successful OTP consumption remains single-use. A blocked provider cannot reveal account existence through request latency; practical timing tests still inspect the real path rather than claiming perfect constant time.

Serialize challenge replacement for an email/purpose with a short PostgreSQL transaction advisory lock, then invalidate earlier pending challenges and insert the new one. The lock key is a deterministic bounded hash; collisions only serialize unrelated work and do not merge identities. Retry/lock-timeout errors return a generic service failure, never account information.

Mailpit is the recommended local SMTP adapter target, with its UI available only in local/demo routing. Production uses configured SMTP with TLS and credentials from the secret store; no Mailpit service/route or OTP-debug JSON field exists in that profile. Worker logging must never include codes or plaintext email bodies. Cleanup removes expired challenge records within 24 hours and clears encrypted code material promptly.

### 5.3 Atomic verification

Registration verification locks its challenge row, checks purpose, eligibility, original role, expiry, terminal state, code and attempt limits, then rechecks email eligibility. Failed attempts update/commit security counters before producing the error response; do not roll back the counter by raising inside the transaction after incrementing it.

For success, create the User, required matching profile and first PublicSession in one atomic transaction; mark the challenge consumed. The email constraint is the final race guard. If another registration already won, do not authenticate or modify that User; terminate this verification generically. On any profile/session creation failure, no partial User/profile remains. The successful response returns only the access token and permitted account representation, with the refresh cookie set separately.

Login verification is a separate purpose: resolve the existing bound public User, recheck active/category/email state, consume the valid challenge and establish a public session. It never creates a missing User or accepts an Administrator. Registration verification cannot be repurposed as login.

## 6. Public sessions, browser security and concurrency — TP-02, TP-03, TP-04

### 6.1 Approved session/token settings — G3/G4

- Access JWT: **five minutes**, capped at session expiry; fixed HS256 allowlist with an independent random signing secret of at least 256 bits. Require and validate `iss`, `aud`, `sub` (User UUID), `sid` (session UUID), `iat`, `exp`, `jti`, and token type. Proposed issuer `fitness-platform`, audience `fitness-public-api`, clock leeway 30 seconds; session expiry/revocation is checked against server time without extending it through JWT leeway. Do not trust role/profile-completion claims as authorization truth. Never derive the algorithm from the token header. [PyJWT guidance](https://pyjwt.readthedocs.io/en/stable/api.html)
- Refresh credential: opaque, cryptographically random **256-bit** value; only its SHA-256 digest is stored on PublicSession. A random high-entropy credential does not need password-style slow hashing. Cookie is its only browser storage; never JSON, URL, logs or persistent JavaScript storage.
- Public session: **24-hour absolute lifetime**, no sliding renewal in Phase 1. Refresh can issue access within that lifetime but cannot extend it. Current-session logout revokes the database row immediately. Reauthentication through email OTP is required after expiry.
- PostgreSQL is the authoritative session store. Every authorized API request joins/reads current session and User state; do not cache an active-session decision in Redis or trust only an access JWT. An unverifiable session is denied; a storage outage is a 503 without protected content, not a permission bypass.
- Do not update session timestamps on every read. Different browser contexts/devices have independent rows and logout isolation. Within one browser profile, the refresh cookie represents one current public session; explicit account switching signs out first. If a new successful authentication replaces a still-valid cookie context, revoke only that previous browser session transactionally and notify peer tabs to restore their current identity; do not revoke unrelated sessions.

### 6.2 Cookies and CSRF

| Cookie | Local HTTP/demo recommendation | HTTPS-deployed recommendation |
| --- | --- | --- |
| Public refresh | `fcp_refresh`; HttpOnly; SameSite=Strict; host-only; Path=`/api/v1/auth/session/`; fixed expiry | `__Secure-fcp_refresh`; same scope, HttpOnly/SameSite; Secure=true |
| Django CSRF | `fcp_csrf`; HttpOnly; SameSite=Strict; host-only; Path=/ | Same plus Secure=true |
| Administrator session | `fcp_admin_session`; HttpOnly; SameSite=Strict; Path=/admin/; host-only | Same plus Secure=true |

Use Django's CSRF mechanism, not a custom double-submit algorithm. `GET /api/v1/auth/csrf/` calls Django's token interface and returns the masked token in JSON while setting the CSRF cookie. Keep that masked token only in frontend memory and send `X-CSRFToken` for unsafe requests. Protect **all Phase 1 unsafe public API operations**, including pre-login OTP request/verification, profile PATCH, refresh and logout, using an explicit Django CSRF wrapper on the DRF view; default DRF Bearer authentication alone does not guarantee CSRF enforcement. Admin uses normal Django CSRF protection. [Django CSRF](https://docs.djangoproject.com/en/5.2/ref/csrf/)

This safe CSRF-bootstrap GET is the narrow P1-FR-15 exception for incomplete profiles. It returns no account/business data, does not complete a profile or change permissions, and does not create a blanket authentication-route exemption. Permit own profile read/name update, refresh, logout and this bootstrap operation; deny ordinary dashboards until completion. Keep the explicit allowlist in the backend permission policy, not only in Next.js routing.

Rotate Django's CSRF secret after successful public OTP authentication as well as Django password login. Before the next unsafe operation, Next.js obtains fresh masked CSRF material through the safe bootstrap interface. A stale CSRF token produces the documented 403 without executing the mutation; refresh/logout may retry once after reacquisition when their reviewed idempotency rules permit it. Do not blindly replay other failed mutations or carry a request across a changed in-memory identity/generation.

No CORS allow-all configuration or cross-origin credential support is needed: use relative URLs through the shared origin. Set allowed hosts and the exact trusted HTTPS origin per environment. Protect forwarded-header trust at the proxy and do not publish backend ports externally. Handle CSRF rotation after Administrator login by obtaining a fresh masked token; do not loop refresh or blindly retry state-changing operations after arbitrary failures.

Use `Cache-Control: no-store, private` for authentication, current account, dashboard and session responses; do not cache them at Caddy, Next data cache, a service worker or a CDN. Set appropriate security headers and deployed HSTS; retain escaped output and no raw HTML rendering. Deployed settings must reject DEBUG, insecure cookies, development inbox/debug exposure and placeholder secrets. Local HTTP exceptions are explicit and cannot leak into that configuration.

### 6.3 Refresh/logout ordering and in-flight operations

Refresh and logout both lock the same PublicSession row. Refresh checks current active state/expiry and never clears `revoked_at` or recreates a missing row. Logout marks it revoked and commits before responding. If refresh wins first and logout follows, any returned access JWT is still rejected after logout; if logout wins, refresh fails. Under the approved non-rotating policy, refresh does not reset the refresh cookie, avoiding a late refresh response replacing a cleared cookie.

Protected profile mutations lock/revalidate the session before locking/updating the account data in the same transaction. A write that wins that order can commit before logout; one that follows revocation fails. Read-only requests already authorized before logout may finish; logout does not retroactively cancel them. Document this as the approved explicit in-flight policy. New authorization after the revocation commit is always denied.

The frontend uses a per-tab single refresh promise, retries an access-expired request at most once after refresh, and uses an in-memory authentication-generation counter so a late refresh/login response cannot restore state after logout. BroadcastChannel sends only identity-changed/signed-out notifications, never tokens or secret values. Peer tabs clear memory and restore through the cookie when appropriate. Independent browser contexts remain independent sessions. No localStorage token or persistent cross-tab token cache is introduced.

### 6.4 Failure handling

Return stable machine codes with Persian messages: `ACCESS_TOKEN_EXPIRED` permits one protected refresh attempt, followed by sign-in only if restoration fails; `SESSION_INVALID` ends the authentication state without a refresh loop; `PROFILE_INCOMPLETE` redirects to completion without discarding the valid session; `ROLE_FORBIDDEN` does not escalate role; a storage/service failure shows a retryable unavailable state and exposes no new protected content. Logout only claims successful server revocation after server confirmation; clear local sensitive state without pretending a failed request completed server-side. Use UTC and bounded timeouts, not browser clocks, for authorization.

## 7. Q27 Option A — explicitly approved for Phase 1 under G4

**Selected: Option A.** Use a non-rotating, opaque, cryptographically random 256-bit refresh credential for the approved **24-hour absolute session**, without sliding extension. Store the credential exclusively in its HttpOnly cookie and only a protected digest server-side. PostgreSQL session/subject checks, immediate current-session logout revocation, session isolation, CSRF protection, refresh/logout locking and concurrency tests remain mandatory.

| Option / status | Policy and trade-off |
| --- | --- |
| **A — Approved and selected for Phase 1** | Non-rotating opaque refresh credential. Simultaneous tabs and retry/lost-response behavior remain small and predictable. A copied credential can be reused until expiry or revocation; this policy does **not** detect theft or reuse. |
| **B — Unapproved; excluded from Phase 1** | Rotation with reuse-triggered revocation was the original Q27 proposal. It would require reviewed token history, retry/idempotency semantics and cross-tab coordination. It remains an alternative for later reassessment only. |

Do not implement automatic refresh rotation, reuse detection, token-generation history, speculative grace windows or reuse alarms in Phase 1. Do not claim that this custom scheme automatically conforms to OAuth public-client refresh-token requirements. Document the security trade-off in technical/security documentation and the professor report without claiming protection it does not provide.

**Reassessment gate:** Reassess this policy before launching a public production service involving sensitive later-phase data. Any later change needs explicit approval and review of schema, API, browser concurrency and test impacts; this future reassessment does not add rotation to current Phase 1 scope.

## 8. Administrator password, MFA, recovery and auditing — TP-05

### 8.1 Password and privileged-session gate

Use a restricted Django password backend that accepts only normalized-email Administrator accounts, `is_active`, the correct category/staff consistency and appropriate Django permissions. Public accounts have unusable passwords and are rejected by that backend regardless. Use Django's Argon2 password hasher and standard validators, proposed minimum **14 characters**, with no forced periodic changes or arbitrary composition rule. Provisioning prompts for passwords using hidden interactive input twice; never command-line password flags.

Recommend Administrator session limits of **30 minutes idle / eight hours absolute**, password-plus-second-factor verification for each new session, and no remembered-device bypass. A partial password-authenticated session expires after **five minutes** and can access only MFA/enrollment/logout screens as specifically permitted; it grants no Django Admin privileges. Use django-otp middleware after Django authentication and an OTP-gated AdminSite, plus category/permission checks on every privileged request. No alternative default AdminSite or raw MFA-device model edit route may remain reachable. [Authentication/verification interfaces](https://django-otp-official.readthedocs.io/en/stable/auth.html)

Store `admin_security_version` in the verified session and check it against User on each privileged request. Password/MFA reset increments that database value, invalidating all old Administrator sessions without scanning and decoding every Django session row. A separate `mfa_version` binds devices, recovery codes and enrollment grants and advances only on MFA reset. Thus password reset does not accidentally invalidate an otherwise valid second factor or its unused recovery codes. Django's password-session hash check also applies. This is separate from current-session-only public logout.

Propose password attempt limits of five per normalized account per 15 minutes and 20 per IP per 15 minutes, applied for existing and missing identities alike. Second factor: five failed attempts per partial session/device per five minutes, plus the IP ceiling. Use the shared atomic Redis limiter and library device throttling; do not assume Django's password backend adds brute-force protection by itself. [Django backend behavior](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/)

### 8.2 TOTP, enrollment and emergency codes

Use a small custom django-otp Device adapter with a Fernet-encrypted secret and the library's OATH TOTP verification. This deliberately avoids a plaintext secret column while keeping cryptography in an established library. Proposed parameters: **20 random secret bytes, six digits, 30-second step, tolerance of one adjacent step, no automatic drift learning**. Store the last accepted timestep and reject its reuse across sessions. Lock User and Device during verification/reset in a consistent order. [Device extension point](https://django-otp-official.readthedocs.io/en/stable/extend.html), [upstream implementation reference](https://django-otp-official.readthedocs.io/en/stable/_modules/django_otp/plugins/otp_totp/models.html)

Provisioning creates a dedicated Administrator and a **256-bit, single-use enrollment grant expiring after 15 minutes**. The controlled enrollment view requires password, valid operator-issued grant, matching MFA version, an unrevoked partial session, and CSRF proof. It displays a locally generated QR secret only during pending enrollment and confirms a valid authenticator code before granting privileged access. A bare password cannot create a grant or bypass this procedure. Enrollment/reset generates and stores only the necessary protected state.

On successful confirmed enrollment, generate **ten independent recovery codes with 128 bits of randomness each**, display once in that initial response, and store only HMAC-SHA-256 digests using a separate recovery pepper. Do not use plaintext static-token storage. A lost initial presentation requires controlled recovery/reissue rather than a redisplay endpoint. Normal emergency login requires password plus one unused code; atomic consumption and current MFA version prevent reuse. Integrate that successful second factor with the same verified-session gate, recording that the recovery factor was used rather than pretending an authenticator code was supplied.

No public API may enroll/reset Administrator MFA, show confirmed secrets, or regenerate recovery codes. Use the approved Persian Administration locale with Django's built-in support, English technical identifiers and LTR code fields under TP-09/G6.

**Early integration feasibility gate — G5:** Prioritize a focused integration test in VS-00 of the custom encrypted django-otp Device together with the complete MFA authorization gate, before relying on it in VS-05. Exercise protected secret persistence, successful verification, replay rejection, password-only and unenrolled partial-session denial, and direct access to privileged Admin/auxiliary routes. Keep one small integration using Django sessions and django-otp; avoid redundant authentication systems or publicly accessible recovery bypasses. This describes future verification, not an executed test or permission to expose an interim password-only Admin.

### 8.3 Operator authority and reset procedure

Recommend a restricted **operations container/profile**, available only to operators with authorized host/deployment access. It alone receives a read-only operator authorization store containing individual operator IDs, permissions and password-hashed authorization credentials. Web and mail-worker processes do not receive those operator credentials. Commands require an operator ID plus a hidden prompted authorization credential, validate it against that store, confirm target UUID/action/reason, and use a database transaction. A caller-supplied operator name alone is not proof. Host/root administrators remain in the operational trust base; no command can defend against an intentionally malicious host root.

Proposed commands are `provision_admin`, `reset_admin_password`, and `reset_admin_mfa`; exact CLI packaging is future implementation. No public self-service reset routes. Do not create another application account category for operators or place their credentials in the User table. Protect the operator store through host access controls/secret mounts; verify operator identity and request authorization through the recorded operational procedure before execution. For this university demo, the project owner can be the explicitly authorized operator using synthetic accounts; do not invent an external helpdesk/identity-document workflow.

Password reset replaces the hash, increments the session security version, and invalidates old Administrator sessions; it does not disable MFA or change the MFA version. MFA reset increments both versions, revokes/deletes old devices, recovery codes and enrollment grants, invalidates sessions, issues a new controlled grant, and leaves privilege blocked until re-enrollment/verification. Check target category and state before mutation. Audit both authorized outcomes and denied attempts without storing passwords, codes or secret values. Verified operator identity is recorded only after successful verification; denied attempts retain a clearly marked unverified claim if needed, not a false authorized-actor attribution.

Use a separate encryption key for Administrator secrets, OTP mail envelopes and JWT signing, plus separate HMAC peppers. Mount secrets outside source control; never use `NEXT_PUBLIC_*` for them. Test key loss/unavailability as fail-closed behavior. Initial QR/recovery-code presentation is not ordinary diagnostic output and must not be reproduced in logs or the professor's report.

Override or gate the ordinary `createsuperuser`/`changepassword` entry points and remove unapproved Admin password-change/reset and MFA-reset actions so they do not become an accidental unaudited recovery route. Arbitrary host-root/database maintenance remains outside the application's trust boundary, not a documented bypass. Operator procedures must distinguish authenticated recovery from normal model editing and record unsuccessful authorization without exposing secrets.

## 9. Frontend architecture and Persian RTL — TP-09, TP-10

### 9.1 State and interface integration

Use the Next.js App Router with server-rendered public/layout shells and client modules for protected account journeys. **No authenticated SSR or BFF is required in Phase 1.** Server Components must not fetch private User data using refresh credentials; browser requests call Django directly through relative same-origin URLs.

Use a small React Context/reducer for `bootstrapping`, `anonymous`, `authenticated_incomplete`, `authenticated_complete`, `signing_out` and temporary-unavailability states. Keep the access token in a private in-memory reference, never a serialized React Server Component prop or browser storage. The shared `api` module handles Bearer headers, masked CSRF material, no-store fetches, a single refresh promise, stable error mapping and the authentication-generation guard described above. No Redux/Zustand/query-cache dependency is needed for these few resources.

After reload: obtain CSRF material, attempt cookie refresh, then query current account; determine category and completion from the backend. A missing/invalid refresh leads to sign-in, not fabricated cached account information. Clear account data on logout/identity change. Broadcast only non-secret change notifications. A registration/login verification challenge ID and role selection may live in memory across client navigation; if that verification page is reloaded without its context, offer a new request subject to the same cooldown. Do not put OTPs, tokens or email addresses in query strings or persistent storage to survive reload.

Suggested pages and controls:

| Route | Real interaction | Core reusable UI |
| --- | --- | --- |
| `/register` | Email and Athlete/Coach selection; initiate registration | Persian labeled email field, role radios, submit state, generic result |
| `/register/verify` | Verify original pending registration | One LTR numeric text input, leading-zero support, remaining/resend guidance without account disclosure |
| `/sign-in` and `/sign-in/verify` | Existing public email OTP flow | Same field/error primitives, distinct server purpose |
| `/complete-profile` | Own basic data and display-name PATCH | Profile form, Unicode code-point counter, Persian field errors |
| `/athlete/dashboard` | Athlete-only complete-profile dashboard interface | Shared account shell/navigation, truthful account information, logout |
| `/coach/dashboard` | Coach-only complete-profile dashboard interface | Same shell, backend-provided unverified status, no credential submission |
| `/account/profile` | Owner-only read/update | Read-only email/category/status and editable display name |
| `/admin/...` | Django templates and approved password/MFA views | No duplicate Next.js administrative frontend |

The backend remains authoritative even when routes redirect. Incomplete profiles can load the public application shell and permitted bootstrap operations, but no normal dashboard content or business interface is authorized. The API's explicit bootstrap allowlist must not become an all-auth-routes exemption.

### 9.2 Small design system

Recommend native semantic controls plus CSS Modules, shared CSS tokens, CSS Logical Properties, and local `next/font/local` loading of Vazirmatn. Avoid Tailwind/component-suite adoption solely because the older reference names it; it is not approved. A later deliberate adoption remains possible after the small baseline is reviewed.

- Set public HTML `lang=fa` and `dir=rtl`; isolate emails/codes/URLs with LTR direction and user names with appropriate bidirectional isolation. Preserve displayed internal spaces where needed; never render a display name as HTML.
- Proposed token baseline: readable 16px body text, 1.75 line height, a small 4/8/12/16/24/32px spacing scale, restrained teal action color and neutral surfaces. Verify contrast rather than assuming the chosen color passes. Use responsive widths and visible focus/error states.
- Use one real text OTP input with numeric input mode and one-time-code autocomplete instead of eight individually managed boxes. Normalize Persian/Arabic decimal digits server-side and match client feedback. Do not use numeric input conversion that drops leading zeros.
- Profile name validation: count code points, not UTF-16 units or grapheme clusters; trim only outer whitespace, preserve normal internal spaces/ZWNJ, reject Cc controls, invalid surrogate input and Unicode Bidi_Control characters. Proposed concrete letter/digit rule is Unicode general categories L or Nd, shared across Python/TypeScript fixtures. Do not introduce NFC/NFKC normalization of stored display names or provider-specific email folding without review.
- Keyboard-accessible labels, error associations, submit feedback, focus after navigation and clear Persian messages are part of the real journeys. API field identifiers/machine error codes remain English.
- Proposed visual test sizes: 360×800 mobile, 768×1024 tablet, 1440×900 desktop. Run primary E2E on Chromium and core-flow smoke/layout checks on Firefox/WebKit. No English language switcher or marketing site is added.

## 10. Approved API contract design — TP-03, TP-10

These are approved routes/methods and representations for future implementation. They implement the existing requirements; no approved requirement/acceptance ID changes. Serve an OpenAPI 3.1 schema and local Swagger assets. Limit Phase 1 JSON request bodies to a small documented ceiling, proposed **16 KiB**, with larger bodies rejected before expensive parsing. Do not add file-upload parsers/features.

### 10.1 Common representations

- Public request acceptance: `{message, challenge_id, expires_in}` with a fixed 300-second advertised lifetime. Use the same shape/status for every syntactically valid account state; IDs are random and do not identify eligibility.
- Verified authentication: `{access_token, token_type: "Bearer", expires_in, account}` and a separate Set-Cookie refresh credential. No refresh token in JSON.
- Current account: `{id, email, role, email_verified, profile: {display_name}, profile_complete}`; add `coach_verification_status` only for a Coach, initially `UNVERIFIED`. No privilege flags, OTP/MFA state, other User records or future assessment fields.
- Error: `{code, message, field_errors?, request_id}` with Persian user-facing messages and English machine identifiers. Do not serialize exception text, database constraint names, code values or secrets.
- Distinguish 401 invalid/expired authorization, 403 policy/CSRF rejection, 400 validation/generic failed verification, 429 limits, and 503 required-dependency failure. Those failure classes must be consistent across account states where the generic-response policy applies.

Provide an API-aware Django CSRF failure adapter that returns 403 `CSRF_FAILED` in this JSON shape for API requests and an appropriate Persian HTML response for Admin forms. DRF authentication must provide the intended Bearer challenge/header so unauthenticated failures actually use the documented 401 behavior. Do not assume framework defaults already produce these contracts.

### 10.2 Public routes

| Method and route | Request / authority | Success | Defined failure and policy |
| --- | --- | --- | --- |
| GET `/api/v1/auth/csrf/` | Safe public/bootstrap request | 200 masked `csrfToken`, CSRF cookie, no-store | No account data or completion change; allowed narrow bootstrap for incomplete profiles |
| POST `/api/v1/auth/registration/request/` | `{email, role}` plus CSRF | 202 generic request acceptance | Invalid syntax/category: 400; throttled: 429; unavailable required dependency: 503. Existing/admin/ineligible email still gets the generic accepted response when not throttled |
| POST `/api/v1/auth/session/registration/verify/` | `{challenge_id, code}` plus CSRF; no role override | 201 authentication representation + refresh cookie | 400 `OTP_INVALID_OR_EXPIRED` for wrong/expired/consumed/ineligible/raced-existing registration; never sign into an existing account |
| POST `/api/v1/auth/login/request/` | `{email}` plus CSRF | 202 same generic class of acceptance | Same format/rate/unavailability rules; no Administrator or missing-account authentication |
| POST `/api/v1/auth/session/login/verify/` | `{challenge_id, code}` plus CSRF | 200 authentication representation + refresh cookie | Same generic verification failure; recheck eligibility/current category; preserve existing User/profile |
| POST `/api/v1/auth/session/refresh/` | HttpOnly cookie + CSRF | 200 `{access_token, token_type, expires_in}` | 401 `SESSION_INVALID` for invalid/expired/revoked capability; no revival. 503 if validity cannot be established |
| POST `/api/v1/auth/session/logout/` | Current refresh proof or validated current Bearer session + CSRF | 204, revoke if active, expire refresh cookie | Idempotent for an already ended identified session. Do not trust a client-supplied session UUID; reject conflicting valid session proofs rather than revoke an unrelated session |
| GET `/api/v1/me/` | Valid public Bearer session | 200 current account | 401 invalid session; allowed before profile completion; no other-user selector |
| PATCH `/api/v1/me/profile/` | `{display_name}` + Bearer + CSRF | 200 updated account | 400 invalid/unknown/read-only input; ownership from authenticated User, not payload; invalid data leaves stored name unchanged |
| GET `/api/v1/dashboards/athlete/` | Valid Athlete session and complete profile | 200 `{account}` | 403 `PROFILE_INCOMPLETE` or `ROLE_FORBIDDEN`; no invented activity/analytics |
| GET `/api/v1/dashboards/coach/` | Valid Coach session and complete profile | 200 `{account}` | Same protections, genuine Coach verification state |

Use a common permission policy and shared implementation for the two dashboard interfaces; separate routes make the role gate externally testable without duplicating business logic. No public User-list/detail-by-ID or general profile CRUD interface is needed.

### 10.3 Administration and operator interfaces

Reserve `/admin/login/`, `/admin/security/verify/`, `/admin/security/enroll/` and `/admin/logout/` for Django server-rendered flows, including CSRF-protected POSTs. Verification explicitly selects authenticator or recovery-code mode. Confirmed enrollment returns recovery codes only in the initial response; there is no later GET redisplay. No public password/MFA reset endpoint exists. Provision/reset operations use controlled management commands and audited operator verification, not the public JWT API.

Enable local/demo Swagger at `/api/docs/` and schema at `/api/schema/`; no real tokens in examples. In deployed mode disable those local routes and serve reviewed interactive documentation, if needed, at `/admin/api-docs/` and `/admin/api-schema/` behind the verified Administrator gate, where the `/admin/`-scoped session cookie is actually sent. Also package the generated schema for offline inspection. Do not let Swagger session configuration grant public API privileges from an Admin cookie. Browser public APIs authenticate only the public Bearer/session mechanism, never an implicit DRF SessionAuthentication fallback.

## 11. Shared-origin infrastructure and environments — TP-07, TP-08

### 11.1 Recommended Compose topology

| Process / service | Role and access |
| --- | --- |
| `gateway` — Caddy | Only published browser port, proposed `127.0.0.1:8080` locally; deployed 443/HTTPS when applicable. Preserve required Host, set trusted forwarded scheme, route by explicit prefix and prevent sensitive caching |
| `frontend` — Next.js | Internal 3000. Hot reload in development, production build in the professor-demo profile; no direct public API business logic |
| `backend` — Django/Uvicorn | Internal 8000. Two modest workers for demo; synchronous transactions; no directly published backend port |
| `mail-worker` — same backend image | Bounded database outbox delivery/cleanup loop; no Celery/beat/general job platform |
| `postgres` | Private 5432 and persistent named volume; database is the session/identity/security authority |
| `redis` | Private 6379; shared atomic limiter state, AOF persistence, no eviction of security buckets; no active-session cache |
| `mailpit` — local/demo only | Private SMTP 1025 and UI 8025, routed through the one local gateway; no production service/route |
| `ops` — explicitly invoked profile | Authorized provisioning/reset/migration operations with its controlled secret mounts; not a public web process |

Recommend routes in this precedence: `/api/*` and `/admin/*` to Django; `/django-static/*` from a read-only collectstatic volume; `/_dev/mail/*` to Mailpit only in local/demo with its configured webroot; all remaining frontend pages/assets to Next.js. Reserve a future socket prefix but do not implement socket traffic in Phase 1. Caddy supports WebSocket upgrades without a separate protocol adapter; forwarded headers must only be trusted from the private gateway. [Caddy routing behavior](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)

**Trusted-proxy and client-IP boundary — G3 safeguard:** Untrusted client-supplied `Forwarded`, `X-Forwarded-For`, `X-Real-IP` or equivalent headers must not determine the abuse-limit subject. At the sole browser-facing gateway, discard or overwrite inbound forwarding claims and derive the canonical client IP from the actual connection peer. Pass one controlled representation to Django; accept it only from the explicitly trusted private gateway and normalize/validate it before Redis key derivation. Keep backend ports inaccessible from the browser-facing network. Do not trust wildcard proxy ranges, arbitrary header fallbacks or an untrusted leftmost address. Any future upstream proxy needs an explicit trust-boundary review rather than automatic trust of another hop.

Integration tests must submit forged forwarding headers through the real gateway and prove that changing those values cannot change effective client-IP identity or reset/bypass Redis limits. Cover conflicting/duplicate header forms, applicable IPv4/IPv6 handling, legitimate gateway forwarding, direct-backend isolation and rejection of invalid trust configuration. Use controlled network peers for genuine distinct-client cases; a submitted header alone is not evidence of a different client IP. Retain configuration and observed limiting evidence under the existing acceptance mappings.

The static namespace contains Django-produced Admin/documentation assets and is never routed to Next.js. Redirect the local inbox prefix without its trailing slash to the configured webroot, and test the prefixed Mailpit UI, API and socket assets together.

Mailpit supports a configured webroot; preserve or strip the prefix consistently with that setting, and test both UI and API through the gateway. Keep local/demo bound to loopback, disable external image/font fetches in captured mail where configurable, and ensure no deployed route or DNS-rebinding exposure opens the inbox. Its internal storage is tooling infrastructure, not a substitute SQLite application database. [Mailpit runtime configuration](https://mailpit.axllent.org/docs/configuration/runtime-options/)

Use separate Compose project names, networks, databases, Redis volumes/prefixes and inboxes for local development, demo, and test. No test container may connect to the development/demo/deployed database. Source mounts are development-only; the demo uses built artifacts. Secrets enter through untracked mounted secret files or the deployment secret mechanism, not image layers or shared sample production credentials. Compose depends-on health checks control startup ordering; application requests still fail safely if a dependency subsequently fails.

### 11.2 Redis's limited security responsibility

Use redis-py and a short reviewed Lua adapter to atomically test/increment the relevant rolling-limit buckets; use HMAC-derived email/IP keys, expiry, and bounded structures. Apply the same email-based limiter path for missing/admin/ineligible accounts. DRF's ordinary cache throttles alone are not a brute-force guarantee and can allow concurrency fuzziness; the selected limiter must be tested with concurrent workers. [DRF limitations](https://www.django-rest-framework.org/api-guide/throttling/), [Redis atomic scripting](https://redis.io/docs/latest/interact/programmability/eval-intro/)

Propose a 128 MiB Redis security-state ceiling with `noeviction` and AOF fsync every second. On Redis errors/full capacity, fail new OTP/password/second-factor operations closed and uniformly; do not bypass abuse controls. Durable per-challenge attempts and TOTP replay state remain in PostgreSQL. Existing database-verifiable public sessions do not depend on Redis for their active/revoked decision. A Redis restart can lose its latest unflushed limiter events; document that bounded operational limitation rather than claiming perfect cross-restart counting. Do not erase live limiter state as a routine demo reset.

### 11.3 Reproducible setup and operations

Plan eventual documented commands for dependency/image build, database migration, controlled operator/bootstrap setup, starting the shared-origin stack, synthetic sample data, test execution, backup/restore and shutdown. These commands will be written and executed during implementation; none is presented as currently existing or working.

Use a clean local demo profile with synthetic Athlete, Coach and Administrator identities and the real local email/MFA flows. No hardcoded production seed secrets or universal OTP. Production-mode configuration gets a separate check for HTTPS/cookies/hosts/secrets/debug/mail routing without implying a live deployment was authorized or tested. Keep a small liveness/readiness interface for operations only if needed by the container runner; do not add technical status cards to user dashboards.

## 12. Verification and complete acceptance coverage — TP-09, TP-10

### 12.1 Approved testing seams and tools

Use the already approved seams: browser integration through the shared origin; direct API/security integration; PostgreSQL migration/constraint/concurrency tests; operator/Admin MFA integration; focused pure behavior tests; configuration/delivery verification. Browser journeys use real frontend, Django, PostgreSQL and Mailpit. Do not mock the backend for professor acceptance.

Backend: pytest + pytest-django, real isolated PostgreSQL, transaction-enabled tests with independent connections for concurrency, Freezegun or the clock seam for expiration, and recorded coverage output without a fabricated numeric target. Django APIClient security tests explicitly enable CSRF enforcement; default test-client convenience must not accidentally skip the security behavior being tested. Use the real Redis limiter for rate/concurrency checks, not an in-memory fake as acceptance evidence. [pytest-django isolation](https://pytest-django.readthedocs.io/en/latest/database.html)

Frontend: Vitest in Node for shared normalization/counting/error mapping; Playwright for real browser behavior, storage/cookies, ownership/role rejections, reload/logout and responsive RTL. Use a shared JSON fixture corpus for Python/TypeScript email/name cases, including supplementary-plane letters, ZWNJ and explicit bidi controls. Native browser input behavior and backend validation remain authoritative where relevant. No need to duplicate every browser form test as an isolated React component test.

The test runner uses a separate test-only PostgreSQL service/database role and refuses non-test database targets. Browser tests use a separate E2E stack with synthetic seeding, private test operator credentials and a dedicated Mailpit inbox. Read codes through Mailpit's test-only tooling interface, not a debug endpoint added to the application. Generate MFA test fixtures privately for automated tests; the professor follows real controlled enrollment. Security tests exercise deployed cookie/HTTPS behavior in an isolated TLS test profile with an explicitly trusted test CA, not by globally suppressing certificate validation.

Retain JUnit/JSON test summaries, commands, environment/lock/image identities, execution date and real outcomes. Authentication request bodies, Cookie/Authorization headers, TOTP seeds and recovery codes must not leak through Playwright traces, screenshots or captured logs: disable secret-bearing trace retention or sanitize it before inclusion in evidence. Manual RTL/configuration review is labeled manual, not counted as automated passing tests. [Playwright runner](https://playwright.dev/docs/test-webserver)

### 12.2 Traceability for all 44 acceptance sets

The following is a **planned coverage map**, not new acceptance criteria or executed evidence. B/A/P/O/U/C/D retain the meanings from the approved checklist. VS labels identify planning slices in section 13, not implementation tickets.

| Acceptance | Existing requirement | Planned verification focus | Seam(s) | Primary slice(s) |
| --- | --- | --- | --- | --- |
| P1-AC-01 | P1-FR-01 | Category/profile/flag invariants and forbidden mixed roles | B, A, P, O | VS-02, VS-05 |
| P1-AC-02 | P1-FR-02 | Canonical email across every entry point, aliases and malformed input | U, A, P, O | VS-01, VS-05 |
| P1-AC-03 | P1-FR-03 | Canonical database uniqueness under direct and concurrent writes | P, A, O | VS-02, VS-05 |
| P1-AC-04 | P1-FR-04 | No premature User; bound/expiring pending role; no role override | A, P, B | VS-01, VS-02 |
| P1-AC-05 | P1-FR-05 | Atomic User/profile/session and duplicate/rollback races | B, A, P | VS-02 |
| P1-AC-06 | P1-FR-06 | Existing-account registration cannot modify or authenticate it | A, P, B | VS-02, VS-03 |
| P1-AC-07 | P1-FR-07 | OTP expiry/single use, durable attempts, limiter races and forged-header bypass rejection | U, A, P, B | VS-01, VS-02, VS-03 |
| P1-AC-08 | P1-FR-08 | Generic status/body across states; practical timing/provider isolation | A, C | VS-01 |
| P1-AC-09 | P1-FR-09 | Actual Mailpit receipt and deployed debug/inbox exclusion | B, C, A | VS-01 |
| P1-AC-10 | P1-FR-10 | Existing-role sign-in, fresh context, rejection and preserved completion | B, A, P | VS-03 |
| P1-AC-11 | P1-FR-11 | Bearer memory-only access, storage inspection, expiration | B, A, C | VS-02, VS-03 |
| P1-AC-12 | P1-FR-12 | Cookie-only non-rotating Q27-A refresh, reload, absolute expiry and invalid/revoked restoration | B, A, C | VS-03, VS-04 |
| P1-AC-13 | P1-FR-13 | JWT claims plus live database session; outage fails closed | A, P, C | VS-03, VS-04 |
| P1-AC-14 | P1-FR-14 | Immediate revocation, old-token replay, independent sessions and races | B, A, P, C | VS-04 |
| P1-AC-15 | P1-FR-15 | Completion persistence and narrow bootstrap positive/negative tests | B, A, P | VS-02, VS-03 |
| P1-AC-16 | P1-FR-16 | Own backend profile and truthful role-specific read-only fields | B, A, P | VS-02 |
| P1-AC-17 | P1-FR-17 | Persisted owner-only name update and immutable protected fields | B, A, P | VS-02 |
| P1-AC-18 | P1-FR-18 | Shared Unicode boundaries, ZWNJ, bidi rejection and escaped rendering | U, A, B | VS-02 |
| P1-AC-19 | P1-FR-19 | Backend-protected dashboards without invented content | B, A | VS-02 |
| P1-AC-20 | P1-FR-20 | New Coach unverified; no public status-edit/review workflow | B, A, P, D | VS-02 |
| P1-AC-21 | P1-FR-21 | Authorized provisioning, password handling, flags and operator checks | O, A, P, C | VS-05 |
| P1-AC-22 | P1-FR-22 | Real password/session/permission gate; no public JWT or password-only Admin | B, A, O, C | VS-05 |
| P1-AC-23 | P1-FR-23 | Controlled TOTP enrollment, replay/rate tests and encrypted secret state | O, B, A, C | VS-05 |
| P1-AC-24 | P1-FR-24 | Password-plus-recovery login, one-time/concurrent consumption and secrecy | O, B, A, P, C | VS-06 |
| P1-AC-25 | P1-FR-25 | Authorized/denied resets, all Admin sessions invalid, mandatory re-enrollment | O, A, P, B | VS-06 |
| P1-AC-26 | P1-FR-26 | Correct verified-actor/target/outcome audit, no secrets or public access | O, A, C | VS-05, VS-06 |
| P1-AC-27 | P1-FR-27 | Recovery/email-change exclusions, truthful guidance, valid session behavior | B, A, O, D | VS-03, VS-07 |
| P1-AC-28 | P1-FR-28 | Admin/public separation, flags inconsistent and MFA bypass attempts | A, O, P, B | VS-04, VS-05, VS-06 |
| P1-AC-29 | P1-FR-29 | Crafted ownership/category/status mutation and completion bypass | A, P, B | VS-02, VS-05 |
| P1-AC-30 | P1-FR-30 | Ineligible/revoked/unverifiable accounts fail without fallback | A, B, P | VS-03, VS-04 |
| P1-AC-31 | P1-NFR-01 | Module responsibility review and integrated real stack | B, A, D | VS-00, VS-07 |
| P1-AC-32 | P1-NFR-02 | Shared-origin routing/assets, trusted-proxy isolation, forged-IP rejection and cache behavior | B, C, D | VS-00, VS-03, VS-07 |
| P1-AC-33 | P1-NFR-03 | Persian RTL/mixed content and three responsive sizes | B, D | Every public slice; VS-07 consolidation |
| P1-AC-34 | P1-NFR-04 | Real CSRF/cookie/trust/HTTPS configuration and rejected unsafe requests | A, B, C | VS-00, VS-03, VS-04, VS-05 |
| P1-AC-35 | P1-NFR-05 | PostgreSQL-only isolated DB targets; pure-test independence | P, C, D | VS-00, VS-07 |
| P1-AC-36 | P1-NFR-06 | Migrations/data compatibility, actual ERD and transparent counts | P, D | Every schema slice; VS-07 consolidation |
| P1-AC-37 | P1-NFR-07 | Secret handling, validation/escaping, no persistent token exposure | A, B, C, D | VS-01, VS-03, VS-05, VS-07 |
| P1-AC-38 | P1-NFR-08 | Reproducible real dependencies, local mail and bounded Redis responsibility | C, B, D | VS-00, VS-01, VS-07 |
| P1-AC-39 | P1-DEL-01 | OpenAPI/Swagger versus executed actual routes | A, D | Each interface slice; VS-07 consolidation |
| P1-AC-40 | P1-DEL-02 | SRS/diagrams/actual-planned documentation matches implementation | D, P | Each slice; VS-07 consolidation |
| P1-AC-41 | P1-DEL-03 | Executed repeatable suites and genuine release-bound evidence | B, A, P, O, U, C, D | Each slice; VS-07 consolidation |
| P1-AC-42 | P1-DEL-04 | Clean professor reproduction including inbox and MFA/recovery | B, O, D | VS-07 |
| P1-AC-43 | P1-DEL-05 | Real screenshots/results; offline self-contained report and print checks | D, B | VS-07 |
| P1-AC-44 | P1-DEL-06 | All requirements/evidence, cumulative release and explicit acceptance gate | D | VS-07 |

No acceptance result changes from **Not executed** because a coverage row exists. For timing verification, use repeated interleaved samples across account states with SMTP independently delayed/unavailable; record distributions and inspect the common request path. Do not invent a perfect-constant-time claim or substitute an arbitrary millisecond threshold for a practical enumeration review.

## 13. Small end-to-end vertical slices and critical path

These are **planning slices, not generated tickets**. Each integrates its relevant backend, frontend and tests, updates documentation/evidence, and leaves previously delivered behavior working. Operator-only work uses its meaningful command/Admin interface rather than an artificial public UI. No slice is a phase or a separately accepted release phase.

| Slice | Integrated observable outcome | Dependency / exit evidence |
| --- | --- | --- |
| VS-00 — Reproducible secure foundation | Shared-origin Persian account-entry shell; real Django CSRF/bootstrap interaction; PostgreSQL/Redis/inbox configuration; custom User first migration; test isolation; early encrypted django-otp Device/full MFA-gate feasibility; no password-only privileged access | Approved G1/G3/G5 direction. Resolve/check candidate versions; run real Next/TypeScript development and production builds, served-page smoke checks and explicit type-checking. Verify initial routing/CSRF, proxy trust and setup docs; complete forged-header Redis-limit integration with VS-01. Retain outcomes and review failures, with no silent bypass/downgrade. No infrastructure status card in the user product |
| VS-01 — Request a real verification email | Registration/login request forms, generic responses, original-role pending state, durable challenge/outbox, real Mailpit delivery and shared rate controls | VS-00. Observe inbox receipt with no User created; email-state matrix, throttling, delivery failures/expiry and normalization tests; actual OpenAPI for these operations |
| VS-02 — Register and reach an owned dashboard | Verify registration atomically, establish the public session, complete/edit name, display actual own account/status and correct dashboard for each public role | VS-01 plus the approved session/cookie policy. Browser/PostgreSQL race/ownership/Unicode/bootstrap-exception tests; physical ERD updated from real migrations |
| VS-03 — Return safely | Existing-account OTP login, memory-only Bearer API access, reload restoration, CSRF/error handling and recovery-limit guidance | VS-02 and approved Q27 Option A. Browser token/storage, expired/invalid/ineligible session, category/completion persistence tests and documented lifecycle |
| VS-04 — End and isolate sessions | Current-session logout, no resurrection, peer-tab handling, fail-closed storage errors and reviewed in-flight ordering | VS-03. Direct old-token replay and transaction race tests plus browser sign-out/restoration/isolation; no all-devices logout feature |
| VS-05 — Enter administration with two factors | Controlled operator provisioning, password then TOTP, protected enrollment, secure session gate and read-only approved Admin scope | VS-00 shared User/schema and successful early encrypted-Device/full MFA-gate feasibility verification under approved G5. Admin/public isolation, replay, flags, secret storage and provisioning audit tests. Never ship an interim password-only privileged Admin |
| VS-06 — Recover administration without bypass | Password-plus-single-use recovery codes and operator-controlled password/MFA reset with epoch/session/old-factor invalidation and audits | VS-05. Real Admin/command integration, code reuse/concurrency, unauthorized reset, re-enrollment and audit-secrecy tests; safe professor procedure |
| VS-07 — Verify and package the cumulative phase | Full regression, responsive/RTL review, migrations/ERDs, actual evidence, clean professor demo, self-contained report and release manifest/checklist | VS-04 and VS-06; all 44 acceptance sets reconciled. Academic compliance remains qualified while EXT-01 is unresolved; no invented passing evidence or automatic Git/release action |

Primary public path: **VS-00 → VS-01 → VS-02 → VS-03 → VS-04 → VS-07**. Administrator path: **VS-00 → VS-05 → VS-06 → VS-07**. Both must finish; the larger MFA/recovery integration can become the critical path and must not be left until the last demo. Prefer work-in-progress of one integrated slice for this university effort, not a backend-first batch followed by frontend and tests at the end.

Recommended single-developer execution order: **VS-00, VS-01, VS-02, VS-05, VS-03, VS-04, VS-06, VS-07**. The focused Device/full MFA-gate feasibility check runs in VS-00; VS-05 completes the Administrator journey early while preserving the dependency graph. These ordering labels do not create implementation tickets or additional delivery phases.

Before each slice: apply approved TP decisions and relevant verification gates, define concrete test cases from the existing acceptance sets, and review the smallest end-to-end outcome. During the slice: test the observable seam and update docs. At the exit: retain actual passing/failing evidence and regression results, never infer phase completion from a closed task. No additional foundational interview or speculative later-phase module is required for ticket preparation; this action still stops at the owner's review gate.

## 14. Academic delivery, evidence and risks

### 14.1 Documentation and professor demonstration

Keep the four-phase contract unchanged. Maintain SRS v1.0, relevant Use Case/Activity diagrams, planned module/interaction diagrams, actual physical ERD and separate Planned semester conceptual ERD, migrations, OpenAPI, configuration/security decisions and safe run/recovery instructions as each slice lands. Their status must distinguish approved design, planned implementation, implemented functionality and actually verified material. No diagram represents a currently implemented schema merely because this plan names a table.

The professor demonstration starts from documented prerequisites and synthetic data, opens the shared origin, registers/verifies both public roles through real email, completes/updates profiles, sees protected dashboards, exercises reload/refresh/logout, then demonstrates the separate controlled Administrator/MFA/recovery flow. Provide a safe procedure for generating demo secrets and enrolling an authenticator; do not ship a production-equivalent shared seed. Include documented backup/restore procedures and deployed-mode configuration verification where applicable, without claiming a live deployment. Backup/retention periods remain configurable implementation policies; speculative operational enhancements do not create new academic acceptance obligations without a genuine dependency.

Build the professor report only when the application/evidence exists. Recommend a deterministic Python/Django-template report renderer using locally available assets and real JUnit/JSON output, not a new report SaaS. Inline CSS, font and actual screenshot data into one Persian RTL HTML file. Include scope/features, frontend pages/backend modules, architecture/database changes, decisions, executed test/security results, run/evaluation steps, limitations and remaining work. Label any safe screenshot redactions; never replace real application screenshots with mockups.

Verify the report offline with application servers stopped and network disabled, then responsive/print inspection. Hyperlinked optional source references may remain, but core content/assets/results must not require external access. Offline report readability is separate from application prerequisites. The renderer/checklist must flag missing required test/evidence inputs rather than synthesizing passing numbers.

Propose release identifier `phase-1-0.1.0` as a naming candidate only. Bind the eventual application archive/image, locks, docs, real screenshots and test records to actual source/artifact hashes in a manifest. A Git commit/tag/push/publication requires its own explicit authorization; plan approval does not grant it. No CI host or tracker is presumed configured: make the runner reproducible locally first and reuse its jobs on a later selected CI provider.

### 14.2 Delivery risks and mitigations

| Risk | Mitigation and review gate |
| --- | --- |
| Interacting public sessions, OTP races, separate Admin sessions and mandatory MFA create substantial Phase 1 complexity | Keep the four-app design and eight integrated slices; no new microservices, generic jobs, chat, BFF or custom UI suite. Do not remove approved security/academic requirements to make the plan appear smaller |
| Approved Q27-A is confused with rotation, theft detection or OAuth compliance | Implement only non-rotating opaque refresh for Phase 1, document copied-credential reuse risk, preserve revocation/CSRF/race tests and reassess before public production involving sensitive later-phase data |
| django-otp integration/encrypted Device and partial-session gate have bypass paths | Prioritize VS-00 encrypted-Device/full MFA-gate feasibility; use established OATH/middleware and one small integration; gate every AdminSite/auxiliary route and verify password/backend/category/epoch consistency |
| Enumeration reappears through SMTP, throttling or error paths | Common request path, bounded asynchronous delivery, decoy context and account-state response/timing tests; no public delivery-status interface |
| Fail-open limits/session checks, client-IP spoofing or logout races | PostgreSQL session truth, locks, fail-closed Redis limits, explicit trusted-proxy boundary and forged-header integration tests, frontend generation guard and race tests |
| Schema/technical versions are confused with academic approval | Separate actual/planned ERDs and table classes; no 12-table assumption. Version pins are conditional on dependency/security checks, actual development/production builds, type-checking and compatibility tests, with no silent bypass or unreviewed downgrade |
| Operator secrets, OTPs or MFA material leak through commands/traces/report screenshots | Hidden prompts, restricted operations profile/store, redacted logs, no auth secrets in arguments, sanitize/disable traces, one-time secret presentation and safe screenshot selection |
| Setup drift or test data damages demo/real data | Separate Compose environments and test-only credentials; refuse wrong test targets; clean-room run/restore checks; pin actual locks/digests |
| Operational scope expands beyond academic needs | Keep backup/retention periods configurable and documented; add acceptance obligations only for a genuine dependency with review of scope impact |
| Paperwork/report deferred until the end | Update SRS, ERDs, OpenAPI, acceptance evidence and demo instructions at slice exits; final report consumes actual evidence rather than reconstructing claims |

### 14.3 External academic blockers remain unresolved

- **EXT-01 / D04:** No professor confirmation of what “12 tables” means. This nine-table proposal does not waive the requirement, reinterpret it as illustrative, or establish compliance. Before finalizing database design/claiming academic compliance, obtain authoritative clarification and review any necessary scope/plan/acceptance changes. Do not pad/merge tables to reach a number.
- **EXT-02 / D06:** Early-Bahman wording conflicts with the phase table ending on 25 Dey. The printed Phase 1 weeks 7–8/16–29 Aban 1405 are reference dates, not a newly approved delivery calendar. Do not silently rebase or promise a deadline. Technical planning can proceed; academic scheduling remains external.

## 15. Approved TP resolution map, safeguards and review handoff

### 15.1 TP-01 through TP-10 — approved technical direction

| TP item | Approved resolution in this plan | Approval and remaining verification gate |
| --- | --- | --- |
| TP-01 | Eight-digit, five-minute OTP; five attempts; specified request/verification/resend limits; PostgreSQL pending state/outbox and atomic consumption | **Approved — G2.** Verify concurrency, delivery failures, decoys and observable response behavior |
| TP-02 | Five-minute access / 24-hour absolute session; selected Q27-A non-rotating opaque refresh; single-flight, cross-tab and refresh/logout ordering | **Approved — G3/G4.** Verify isolation, expiry and races; no rotation/reuse detection |
| TP-03 | Shared-origin cookie scopes, HttpOnly refresh/CSRF/Admin cookies, Django CSRF bootstrap and unsafe-request protection, HTTPS/trust/cache controls | **Approved — G3.** Include forged-forwarding-header and rate-limit integration tests |
| TP-04 | PostgreSQL session truth, fail-closed per-request validation, session locks and explicit in-flight policy | **Approved — G1/G3.** Execute revocation, outage and concurrency tests |
| TP-05 | Encrypted django-otp Device, password/TOTP/session/recovery policies, controlled enrollment/operator recovery, version invalidation and auditing | **Approved — G5.** Prioritize VS-00 Device/full MFA-gate feasibility; keep one small secure integration |
| TP-06 | Nine application-owned tables with business/security-support classification, canonical unique identity, constraints/transactions and incremental migrations | **Approved — G1/G2/G5.** Verify actual schema/ERD; EXT-01 stays unresolved; retention defaults are configurable documented policies |
| TP-07 | Caddy/private PostgreSQL/Redis, synchronous transactional Django under ASGI, separate environments/ops and repository/lock approach | **Approved — G1/G6.** Version pins remain conditional on resolution/security/build/type/compatibility checks; backup periods are configurable policies |
| TP-08 | Local Mailpit, configured deployed SMTP and bounded database email worker without production debug exposure | **Approved — G1/G2.** Verify real local delivery and deployed-profile isolation |
| TP-09 | Persian RTL, native components/CSS Modules/local Vazirmatn, memory-only React auth state, pytest/Vitest/Playwright and Persian Admin locale | **Approved — G1/G6.** Verify real browser/security/RTL behavior and conditional tool compatibility |
| TP-10 | Defined API/error contracts, narrow bootstrap exception, documentation/evidence/demo/report/manifest pipeline and eight vertical slices | **Approved — G2/G3/G5/G6.** Preserve all 44 mappings and execute their evidence plan during implementation |

### 15.2 G1–G6 owner approval record

The owner explicitly approved all six groups subject to the safeguards below. These approvals establish the recorded technical direction; the current action authorizes **only this plan update**, followed by review. They do not establish implemented features, passing tests or academic acceptance. The specification and acceptance checklist remain unchanged, including all 44 requirement IDs and acceptance mappings.

| Group | Status | Approved direction and binding safeguards |
| --- | --- | --- |
| **G1 — Architecture and technology** | **APPROVED; version pins conditional** | Four Django apps/Modular Monolith; nine application-owned tables with separate business/security-support classification; PostgreSQL, Redis, Caddy, Mailpit, bounded database email worker, repository organization and dependency management. Nine tables do not resolve the university requirement. Verify dependencies/security/compatibility and actual Next.js/TypeScript 7 development and production builds plus type-checking; no silent error bypass or undocumented/unreviewed downgrade |
| **G2 — Public identity and OTP** | **APPROVED** | Validated ASCII email including valid punycode with Persian guidance; eight-digit OTP, five-minute expiry, five failures; documented limits/cooldowns/temporary-state policies/concurrency; Persian/Arabic decimal normalization; secure decoys/generic responses; bounded asynchronous SMTP outbox; atomic registration/account/profile creation |
| **G3 — Public sessions and browser security** | **APPROVED with forwarding-header safeguard** | Five-minute JWT, 24-hour absolute session without sliding, PostgreSQL-authoritative checks, memory-only access/HttpOnly refresh, cookie/CSRF/routing/cache/revocation and in-flight/cross-tab policies. Untrusted forwarding headers cannot spoof client IP or bypass Redis limits; verify trusted-proxy configuration and actual limiting behavior through integration tests |
| **G4 — Q27** | **OPTION A EXPLICITLY APPROVED AND SELECTED FOR PHASE 1** | Non-rotating opaque cryptographically random refresh credentials, protected server digests and cookie-only storage; preserve session checks, immediate revocation, isolation, CSRF and concurrency tests. No automatic rotation or reuse detection. Document copied-credential risk without theft/reuse-detection or automatic OAuth public-client compliance claims; reassess before a public production service involving sensitive later-phase data |
| **G5 — Administrator security** | **APPROVED** | Password/TOTP/django-otp policies, encrypted secrets, protected single-use recovery codes, session/partial restrictions, controlled provisioning/enrollment/operator recovery, security-version invalidation and secret-free auditing. Keep the integration small without redundant authentication or public recovery bypasses; prioritize early encrypted-Device/full MFA-gate integration feasibility |
| **G6 — Frontend, testing and academic delivery** | **APPROVED with operational-policy scope safeguard** | Persian RTL, local Vazirmatn, native semantic components/CSS Modules, auth state model, pytest/Vitest/Playwright, eight integrated slices and full academic/demo/report/manifest/reproducibility contract. Backup/retention periods remain configurable documented implementation policies; speculative operational enhancements must not become extra academic acceptance requirements without a genuine dependency |

### 15.3 Actual prerequisites to ticket preparation

- **Foundational requirements/technical direction:** No unresolved owner decision now blocks drafting the Phase 1 ticket breakdown. TP-01 through TP-10 have the approved direction above; Q27 is resolved as Option A. Do not restart the interview or introduce optional scope.
- **Workflow prerequisite:** No project tracker/triage configuration is present in the inspected repository. The installed [to-tickets skill](../../.agents/skills/to-tickets/SKILL.md) states: “If not, tell the user to run `/setup-matt-pocock-skills`.” That configuration remains necessary for its ticket publication workflow; installed local/GitHub tracker templates do not themselves select a project tracker. No setup or ticket creation is performed here.
- **Early implementation verification gates:** Dependency/security/build/type compatibility, trusted-proxy/limiter tests and encrypted-Device/full MFA-gate feasibility remain unexecuted. Include them in the initial slices before dependent implementation; they do not require installing dependencies or running application tests before preparing a ticket breakdown. Failures require documented review rather than silently weakening approved guarantees.
- **External academic dependencies:** EXT-01 (12-table interpretation) and EXT-02 (conflicting final deadline) remain unresolved. They prevent an unqualified academic-compliance/calendar claim, not preparation of the current approved scope's tickets. Professor clarification may require later plan/scope/acceptance review.

**Review handoff:** Stop for owner review and the next instruction. This revision generates no tickets, changes no specification/checklist or acceptance mapping, installs nothing, implements no feature and establishes no test execution, release checkpoint or academic acceptance. Commit, tag, push, publication and deployment remain separately approval-controlled.

D18 route amendment approved by owner on 2026-11-22: only the two public verification POST paths in section10.2 move beneath the existing refresh-cookie Path. All other approved requirements,44 mappings, cookie attributes and Q27-A remain unchanged. See [decision and provenance](../architecture/p1-006-session-contract-decision.md).

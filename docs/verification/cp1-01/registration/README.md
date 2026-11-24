# P1-021 integrated phone registration and professional UI

2026-11-23 UTC. CP1-01 is an approved scope amendment. P1-020 schema prerequisite is complete; P1-021 evidence below covers its bounded integrated scope. P1-022/023 and renewed P1-018/P1-019 remain required. Historical email test passes are not phone proof. EXT-01/02 remain unresolved.

## Implemented

- Cohesive Persian RTL home, registration/login, transient OTP form, completion/profile and real role dashboards. CSS Modules, Next/React/TypeScript and local Vazirmatn preserved; no fictional statistics or later-phase controls. Reusable shell, tokens, cards, focus/error/loading states and responsive navigation.
- Canonical Iranian phone requests and real eight-digit, five-minute single-use demo challenges. Only private allowlisted synthetic identities receive a code; outside numbers receive null decoys. No fake email, SMTP delivery or ownership claim. Separate demo proof; genuine phone verification remains false.
- Exact isolated phone-demo profile/database, loopback-only published gateway, trusted transport peer, explicit synthetic allowlist and production startup/authorization refusal. Existing D18 cookie Path, transactions and session rules preserved.
- Separate fresh PostgreSQL volume: actual zero public tables recorded before applying all versioned migrations. No existing environment cut over or data reset. Legacy eligibility/session policy preserved; unknown/real legacy accounts require a separate decision before any future login cutover.

## Executed verification

The JSON files retain commands, dates, outcomes and before/after content manifests. Counts overlap; do not sum them as unique tests.

| Evidence | Actual result |
| --- | --- |
| red-demo-configuration, red-demo-ingress-boundary, red-phone-demo-profile(-guard), red-phone-registration, red-disabled-verification-and-private-repr, red-frontend-phone | Real failing regressions retained before corresponding fixes |
| deployed-disclosure-and-ingress-regression.json | 23 configuration/ingress cases passed, including five deployed-wrapper refusal cases |
| green-phone-demo-profile.json | 28 preparation/guard checks passed; preserves existing private files |
| green-phone-registration-and-disabled-verification.json | 31 registration/account/challenge-schema checks passed |
| phone-session-security-contract.json | 9 PostgreSQL/API checks passed: both registration roles, decoys/CSRF/disabled mode, D18 prior access and refresh rejection, independent session survival, failed/exhausted/expired OTP preservation, stale cookie denial and deployed demo-identity denial with legacy eligibility retained |
| green-frontend-phone.json | 62 frontend unit checks passed |
| frontend-integrated-test-typecheck.json | Typecheck passed |
| frontend-production-build.json / frontend-runtime-build.json | Real host and Docker Next production compilation/type checks passed |
| backend-contract-runtime-build.json | Backend/worker images built; recreate-contract-backend-with-dependencies.json succeeded after Compose2.7 --no-deps failed with `no such service: mailpit`; failed attempt retained |
| complete-and-surface-browser.json | 3 integrated Chromium tests passed in14.3s: both roles register/complete/edit/reload/logout/login; entry surfaces, keyboard focus, computed text contrast, validation and 360/768/1440 widths; CSS200% scaling, not comprehensive accessibility certification |
| real-network-boundary.json | Host loopback200/no-store; forged-loopback untrusted edge403 and direct-backend400; only gateway loopback port published |
| runtime-openapi.json | Actual11-operation schema exported, phone-only inputs/demo fields/D18 routes and obsolete404 checked |
| runtime-source-identity.json | All125 application Python files matched host SHA256; actual image IDs recorded |

Browser traces/video/body dumps are disabled. OTP action errors are wrapped without secret values; captures occur only after no demo-code element remains. Safe real screenshots are under `screenshots/complete-and-cookie-review/`. Session-cookie evidence records attributes only. No code is copied into this document. The implementer inspected responsive captures; this does not satisfy the final human report-review gate. The shared T3 preview timed out twice on the same snapshot step, so the existing Playwright harness was used; the newly owned tab was closed, and the older other-session tab was left untouched.

## Review, limits and retrospective

[Independent reviews](reviews.md): Standards0, Spec0; no independent test rerun. Full old public email tests must be converted faithfully and rerun under phone authentication in P1-022, including races and unchanged Administrator security. Admin is not yet enabled on the new candidate. Local TLS and final academic artifacts remain later gates. Production phone auth is unavailable pending separately approved real SMS ownership verification.

Useful lessons: pin the exact edge ingress instead of trusting an RFC1918 range; test both transport peer and forwarded client. Keep real code consumption inside secret-safe browser helpers and store only assertions/statuses. Serialize builds and PostgreSQL work on the small Docker VM, record paused app processes and restore them; never solve resource pressure by resetting data. Separate implemented UI flows from broader acceptance evidence, and regenerate OpenAPI from the real candidate rather than editing JSON to resemble a passing contract.

## Continuation blocker

P1-022 could not enter its broader verification loop: restored original app processes were observed running, but the first HTTP probe timed out. Subsequent bounded container-list/version calls failed with daemon `i/o timeout`; diagnostic record `docker-control-diagnosis.json` retains timings and safe log keyword counts. Root cause is unproven. The exact19-app stop request then hung; its final state is unknown. Only owned hung CLI clients were terminated; engine/VM, data services and unrelated job-board were untouched. Do not infer current health from earlier passed browser checks. Recover shared Docker control without resetting data, inspect saved app names/volumes, restore intended services and continue022. No new human academic/report approval has occurred.

# P1-003: Prove encrypted django-otp Device and the complete MFA gate

**ID:** P1-003
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-00
**Implementation status:** complete
**Blocked by:** [P1-002: Establish isolated PostgreSQL tests and the custom identity schema](P1-002-isolated-postgresql-and-identity-schema.md)
**Recommended execution position:** 3 of 19
**Execution authorization:** Owner authorized P1-003–P1-019 implementation on 2026-11-22, including approved dependency installation and isolated tests. Git/release/deployment actions remain unauthorized.
**Implementation evidence:** Encrypted UUID Device, reusable Django/OTP/Admin gate, versioned migration, real Redis limits, setup/architecture/physical ERD; application Admin remains denied pending controlled enrollment.
**Execution evidence:** 131 final PostgreSQL/container checks, 53 overlapping host checks, 6 frontend unit checks and 7 browser checks in each of three environments passed; independent reviews and correction documented in docs/verification/p1-003/README.md.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Prove the selected encrypted django-otp Device and complete MFA authorization gate early, using real Django sessions and private integration fixtures. Retain the small reusable integration for the later approved Administrator journeys.

## Exclusions

No full operator provisioning/recovery workflow yet, public setup endpoint, password-only privileged Admin, plaintext Device plugin or hand-written TOTP cryptography.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Use established OATH verification with encrypted secret storage, replay state, throttling and fail-closed key handling. Enforce dedicated Administrator category, permissions, password/partial-session/MFA state and security version on every privileged and auxiliary route.

## Frontend and operator responsibilities

Use Django-rendered authentication/privileged interfaces for meaningful integration checks; no Next.js administrative frontend. Fixture provisioning is test-only, never a public enrollment bypass.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-21](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-21](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-22](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-22](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-23](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-23](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Integration checks began with an observed missing-route failure; real PostgreSQL/private fixtures retained.
- [x] Encrypted custom UUID Device uses django-otp with 20 random bytes, six digits, 30-second steps and ±1 tolerance, without drift learning.
- [x] User→Device locks protect replay/throttle state; partial sessions do not grant privilege.
- [x] Direct index/auxiliary requests, permissions/category/flag restrictions and public-auth substitutes checked.
- [x] Key/ciphertext failures, invalid/replayed factors, Redis/library limits and service failure deny access.
- [x] Feasibility, UUID loader adaptation and real results recorded before dependent work.

## Observable completion conditions

- [x] Persisted-row inspection confirms encrypted-only secret storage; established OATH verification used.
- [x] Dedicated identity/password/confirmed factor/permission succeeds; partial, unenrolled and mismatched states deny.
- [x] Auxiliary routes share the gate; replay/concurrency/key failure checks passed.
- [x] Real scoped feasibility evidence retained; only private generated test secrets used.

## Testing and reproducible verification

- Use operator/Admin, real HTTP/configuration and PostgreSQL integration seams for password-only denial, enrolled/unverified denial, valid verification, replay and permission gating.
- Test encrypted persistence/key failure and transactional accepted-step protection using private synthetic fixtures; never publish fixture secrets as report screenshots.
- Verify approved partial-session restrictions and reusable Redis/library throttle behavior; direct requests must be checked as well as screens.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Document the minimal Device/gate interface, integration feasibility results and safe secret/configuration requirements for SRS/architecture/security notes.
- Update the physical ERD only for actual introduced support structures and keep the future controlled enrollment/recovery workflows identified.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved but do not technically block this feasibility gate. They cannot be treated as resolved by adding authentication-support tables.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | backend/apps/admin_security, shared secret/Redis adapters, migration and settings; see current source hashes in P1-003 evidence. |
| Delivered documentation/diagrams | docs/architecture/p1-003-administrator-gate.md, docs/setup/p1-003.md, updated actual physical ERD and progress checkpoint. |
| Real application/report screenshots | Real shell regressions at three viewports in each environment; docs/verification/p1-003/screenshots. No MFA secrets or professor report claimed. |
| Automated test results and runner counts | Final 131 PostgreSQL/container, 53 overlapping host, 6 frontend unit and 7 browser tests per development/demo/E2E environment passed, zero final failures/skips. |
| Security/configuration/concurrency verification | CSRF, permissions, versions/timeouts, key/Redis failure, replay/concurrency, encryption and reporter secrecy passed; audit found no known dependency vulnerabilities. |
| Manual/browser/demo/document inspection | Automated Chromium regressions and real Django HTTP/Admin integration. Independent source Standards/Spec review; no manual professor demo or live deployment. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | 2026-11-22 Asia/Tehran; docs/verification/p1-003/README.md links exact commands, JUnit/JSON, schema, environment/source hashes. Only isolated test databases migrated. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Full controlled operator provisioning/enrollment is P1-012 and returning Administrator login is P1-013.
- Failure of Device/gate feasibility is an actual dependent-work blocker requiring reviewed correction; no successful verification is assumed.

- Scoped implementation and required automated verification are complete. Full operational Administrator journeys and cumulative acceptance remain later tickets.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Owner-authorized implementation is complete; no Git checkpoint/publication/phase acceptance is inferred.

## Comments

2026-11-22 — P1-003 completed after independent Standards and Spec source reviews.
Standards found one High/P1 exception-report secret exposure; sensitive-data
annotations and a real post-decryption failure regression resolved it. Spec had
zero confirmed findings. Final suite passed 131 checks; required browser/host/
unit/build/migration/audit outcomes and intermediate failures are retained in
[verification](../../../docs/verification/p1-003/README.md). VS-00 is complete in
its technical scope. P1-004's approved sequencing prerequisite is satisfied.
No full acceptance scenario set, Phase 1 acceptance or professor acceptance is
claimed. No Git operations or application-data migrations performed.

2026-11-22 — Autonomous implementation started under the owner's explicit
authorization. P1-001/P1-002 accepted; P1-002's email correction is documented
and its isolated PostgreSQL cluster is healthy. Using the approved Admin/HTTP/
PostgreSQL/configuration seams. No requirements interview or duplicate tickets.

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

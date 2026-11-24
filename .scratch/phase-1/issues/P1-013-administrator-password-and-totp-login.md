# P1-013: Sign in to permission-gated administration using password and TOTP

**ID:** P1-013
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-05
**Implementation status:** complete
**Blocked by:** [P1-012: Provision an Administrator and complete controlled MFA enrollment](P1-012-administrator-provisioning-and-mfa-enrollment.md)
**Recommended execution position:** 9 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** Returning password/TOTP, atomic audit, restricted read-only accounts and gated docs; docs/verification/p1-013/README.md
**Execution evidence:** 349 full backend/PostgreSQL;17 overlapping focused;87 host;1+1 returning/responsive and6 public Chromium;type/OpenAPI/runtime build passed; independent Spec0/Standards0.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Complete returning dedicated Administrator password-plus-TOTP login and the restricted initial Django Admin surface with permissions, session lifetimes, throttling and public/admin isolation.

## Exclusions

No custom Next.js Admin, remembered-device bypass, public JWT/session fallback, Coach credential approval workflow or public reset route.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Reuse Django auth/sessions and the proven gate; enforce category/flags/permissions/current security version on every privileged/auxiliary request. Apply 30-minute idle/eight-hour absolute limits, five-minute partial-session restrictions and approved password/second-factor/IP rate limits.

## Frontend and operator responsibilities

Complete Persian Django-rendered login/TOTP/error/logout states and approved read-only account/security views. Never expose default model editing or documentation routes that bypass the same verified-session gate.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-22](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-22](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-23](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-23](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-26](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-26](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-29](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-29](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-30](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-30](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-02](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-32](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write the returning password-plus-TOTP/direct-privilege test first and reuse the established enrollment/gate integration.
- [x] Complete session verification, timeout/version handling, password and second-factor throttling and correct CSRF/cookie behavior.
- [x] Constrain Admin model actions/fields and auxiliary deployed documentation routes to approved verified permissions; keep public APIs Bearer/session based, not implicitly Admin-cookie authenticated.
- [x] Exercise password-only, wrong category/flags/permissions, unenrolled/unverified, replay, expiry and direct-route bypass attempts.
- [x] Record actual session/security verification and update administrative login/permission documentation.

## Observable completion conditions

- [x] Only a valid dedicated Administrator with password, required second factor, current session/version and permissions reaches approved functionality.
- [x] Timeouts, partial sessions, wrong/replayed codes, rate violations and inconsistent privilege data are denied server-side.
- [x] Public JWT/OTP paths and default/auxiliary Admin routes cannot bypass the complete gate.
- [x] The restricted interface cannot modify public role/email/verification/security state through an unapproved shortcut; deployed cookies/CSRF are verified.

## Testing and reproducible verification

- Run real Django-rendered browser and direct HTTP/permission tests through the shared origin, including alternative Admin/auxiliary routes.
- Use controlled time for idle/absolute/partial limits and real Redis for configured login/verification abuse controls; test trusted client-IP handling at actual Admin interfaces.
- Verify current security-version checks, missing/invalid CSRF, cookie/HTTPS configuration, safe audit behavior and both directions of public/admin isolation.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Update administration login/session/permission, throttling and auxiliary-docs access instructions and relevant SRS/diagrams.
- Retain safe real screen/security evidence and document the exact initial Admin scope and exclusions.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved; neither technically blocks the approved Administrator login/permission work.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Returning authentication service, factor/session marker, read-only projection/filter guard, gated API docs; final-source-hashes.json |
| Delivered documentation/diagrams | docs/setup/p1-013.md; architecture/p1-013-returning-administration.md activity/use-case contribution; unchanged18-table physical schema |
| Real application/report screenshots | Actual Chromium Administration at360/768/1440 and logout, synthetic data only; no completed professor report claimed |
| Automated test results and runner counts | 349 backend/PostgreSQL plus17 overlapping focused;87host;1+1returning/responsive+6public Chromium;type/OpenAPI/runtime build passed |
| Security/configuration/concurrency verification | Atomic TOTP/audit rollback; replay/rates/epochs/timeouts/CSRF; actual secure cookie response; readonly mutations and hidden-field lookups denied; public/Admin separation |
| Manual/browser/demo/document inspection | Real shared-origin enrollment/return/logout and protected docs; responsive screenshots reviewed; no production deployment |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | docs/verification/p1-013/README.md and unique JSON/XML records; isolated test_fcp_identity, real8084 fcp_admin_tests;87runtime product files matched |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Emergency-code authentication and operator recovery remain P1-014/P1-015; successful ordinary TOTP login proves neither.
- Administrator flags or successful password entry alone are never evidence of authorized privileged access.

- Implementation and all application/manual verification remain unstarted at publication. Relevant prerequisites/build/MFA feasibility checks must actually execute before they can satisfy a gate.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-22 - Started after actual P1-012 completion (334 backend/PostgreSQL,87 overlapping host,46 frontend unit, final3 Chromium plus preceding1+6 browser, build/type/OpenAPI/advisory audit passed). Enrollment is real at isolated shared origin8084. Retain all public/Admin separation and existing data; no Git actions. Begin returning password/TOTP and restricted read-only/auxiliary surfaces using approved seams.

2026-11-23 (UTC verification22) - Complete within scope; VS-05 complete. Real returning flow rejects consumed authenticator step, requires new step, reaches read-only accounts/docs, denies mutation/public-cookie fallback and rejects retained session after CSRF logout. Hidden-field filter oracle reproduced in3red cases and fixed before fresh independent Spec0/Standards0 review. Small later testing/evidence changes implementer-reviewed. Final349 backend/PostgreSQL and17focused passed;87host; responsive and public browser regressions/type/OpenAPI/runtime build passed. No unresolved High/Critical in scope. Existing environment data preserved; no new migration/dependency or forbidden Git/deployment action. Phase1 and014/015/cumulative44-set academic gates remain incomplete; EXT-01/EXT-02 unresolved. Continue008 automatically.

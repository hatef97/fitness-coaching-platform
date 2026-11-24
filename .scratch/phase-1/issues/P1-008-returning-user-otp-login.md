# P1-008: Sign in as an existing public user

**ID:** P1-008
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** medium
**Vertical slice:** VS-03
**Implementation status:** complete
**Blocked by:** [P1-007: Complete and edit the owned profile and enter the correct dashboard](P1-007-profile-completion-and-role-dashboards.md)
**Recommended execution position:** 10 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** Complete within scope; docs/verification/p1-008/README.md, setup/architecture/OpenAPI and final source identity.
**Execution evidence:**370backend/PostgreSQL +20overlapping focused,87host,46unit,11production public+1Admin Chromium,4WebKit rerun passed;type/build/OpenAPI/runtime source verification passed. All processes restored/5origins200. Failed/interrupted attempts retained in README.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Complete the existing-user email OTP sign-in journey for Athlete and Coach, including a fresh browser context, without creating or changing identity/profile state. Provide the approved Persian public-recovery limitation guidance.

## Exclusions

No public passwords, alternate mailbox/SMS/security-question/document recovery, administrator-assisted public email reassignment or self-service email change.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Verify the separate LOGIN challenge, recheck the bound current public User's eligibility, consume once and establish the approved live server session. Reject Administrator/missing/inactive/ineligible subjects and never repurpose registration as login.

## Frontend and operator responsibilities

Connect the actual sign-in verification form, secure memory-only authentication state, backend-derived role/completion navigation and mailbox-access/recovery guidance.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-02](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-02](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-06](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-06](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-07](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-07](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-10](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-10](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-15](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-15](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-27](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-27](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-30](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-30](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-03](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-33](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-DEL-01](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-39](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write a real returning-user sign-in test first using an account created through the approved registration path.
- [x] Implement purpose-bound login consumption/session creation with current eligibility/category/profile checks and approved OTP security counters.
- [x] Connect the Persian verification UI and backend-derived navigation without recreating or resetting the account.
- [x] Present accurate mailbox-loss guidance and preserve a still-valid session's approved access.
- [x] Test denied code/account states, fresh contexts, incomplete-profile persistence and existing-account protection; document contracts and limitations.

## Observable completion conditions

- [x] Both existing public categories can authenticate from a fresh context and retain their original identity/profile/category.
- [x] Invalid/expired/reused/inapplicable codes and Administrator/ineligible subjects do not establish a public session.
- [x] Incomplete accounts remain restricted and complete accounts reach the correct dashboard.
- [x] Guidance explains the actual recovery boundary without enumeration leaks or an implied waiver of privacy obligations.

## Testing and reproducible verification

- Run browser/API/PostgreSQL integration for both roles, fresh contexts, state snapshots and incomplete/complete navigation.
- Test wrong-context/purpose, expiry, single use, request/verification controls and inactive/Administrator/missing rejection using actual supported interfaces.
- Verify profile edits persist after a later real login; inspect UI/API/Admin surfaces for excluded public recovery or email reassignment capabilities.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Update real login verification OpenAPI, login/use-case/activity material, account eligibility behavior and Persian public-recovery guidance.
- Add safe verification instructions/evidence and recovery limitations to technical documentation and professor-demo/report inputs.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved academic dependencies; neither blocks the returning-user flow.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Purpose-bound login service/API, current eligibility lock, atomic D18 replacement, shared Persian verification UI/memory state; review-source-hashes.json. Final8084backend/frontend artifact IDs and87product source matches retained |
| Delivered documentation/diagrams | docs/setup/p1-008.md; docs/architecture/p1-008-returning-public-login.md activity/use-case; retained validated OpenAPI; D18 continuation record |
| Real application/report screenshots | docs/verification/p1-008/screenshots/chromium/: real returning Athlete/Coach complete/incomplete at360/768/1440 on development8080; not professor report |
| Automated test results and runner counts |19 focused PostgreSQL/security,87host,46frontendunit,4fresh+1cookie Chromium passed (overlapping earlier runs retained); type/hostbuild/OpenAPI passed. Initial fullsuite interrupted; retry369pass/1startupwaitfailure, final370pass; sequential backend/frontend builds passed |
| Security/configuration/concurrency verification | Same-challenge and shared-cookie races, eligibility/purpose/expiry/attempts, CSRF, independent credentials, old-JWT/refresh denial, rollback; full post-helper370regression passed |
| Manual/browser/demo/document inspection | Shared T3 preview inspected Persian fa/RTL recovery guidance/no page overflow; snapshot operation timed out, evaluate returned actual DOM. Own tab closed. Real mobile screenshot inspected. Professor demo unfinished |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | docs/verification/p1-008/README.md and JSON/XML/runner records; UTC2026-11-22/local23; guarded test_fcp_identity and development8080; baseline/review/checkpoint source hashes. Current8084integrated images verified and production browser regressions passed |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Reload restoration and refresh lifecycle are P1-009, logout is P1-010; do not imply those scenarios passed from login alone.

- Historical unstarted/blocked states below are superseded by final closure. No remaining008blocker;009/010/011and full academic gates remain later work. The1.938GiBDocker VM needs sequential reduced-load verification; always restore temporarily stopped app processes.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-23 local (UTC2026-11-22): implementation started under existing owner authorization. P1-007 complete with actual305 backend/PostgreSQL and integrated browser evidence; subsequent012/013 public regressions passed. No additional blocking prerequisite. Approved D18 login verification route and unchanged narrow cookie/security contract apply. Baseline retained from013; no Git operations authorized.

2026-11-23local (UTC22) checkpoint: focused implementation/tests as recorded above. IndependentSpec0code/security defects and1Medium retainedOpenAPI gap corrected by validated host generation; Standards0hard violations/1Low duplication corrected by helper extraction. No independent re-review or independently executed tests claimed. Full post-helper suite/build became blocked by Docker engine timeout; cancelled only inspected command clients, no data services.13process restoration timed out and all5origin probes timed out. Do not mark complete, start009orclaim current runtime healthy until recovery/full verification. EXT-01/EXT-02 unresolved, no Git/release actions.

P1-008 RECOVERY21:04UTC: Docker engine info returned20.10.17 after build cancellation. All13temporarily stopped app/probe processes successfully started (restore-app-processes-recovered.json). No previous test_runner container remains active; cancelled run produced noJUnit, no testpasscount. Fullbackend-retry now running ALONE, no concurrentDockerbuild. Earlierblocked state is historical; implementation in-progress again, notcomplete. Afterfullsuite, sequentialbuild withidleapps stopped ifneeded, alwaysrestore/reprobe.

2026-11-23local final closure: P1-008 complete within scope. All criteria checked using actual370full+20overlappingfocused/87host/46unit/11productionpublic+1AdminChromium/4WebKitrerun, finaltype/build/OpenAPI and87runtimePythonmatches0mismatch. Initial5pass/3failcrossbrowser and369pass/1failworkerstartup retained; reduced-load reruns passed withoutpolicychange. IndependentSpecMediumdocumentation corrected,StandardsLowduplication corrected; noCrit/High. All13temporarily stoppedprocesses restored,5origins200/no-store.009eligible next, VS-03/Phase1stillincomplete. No migration/dependency/Git/datareset/academicacceptance.


2026-11-23 CP1-01 v0.1 scope-amendment record: Returning public login changes from email to phone demo. Legacy users are preserved without guessed phones; proposed no-new-email-login cutover consequence requires explicit approval. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

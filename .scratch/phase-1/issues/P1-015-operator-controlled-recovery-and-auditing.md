# P1-015: Recover Administrator credentials through audited operator commands

**ID:** P1-015
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-06
**Implementation status:** complete
**Blocked by:** [P1-014: Authenticate with a password and one emergency recovery code](P1-014-administrator-emergency-recovery-login.md)
**Recommended execution position:** 15 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** Complete within scope; docs/verification/p1-015/README.md and reviews.md
**Execution evidence:** 467 full backend/PostgreSQL, 89 host, 46 unit, final Chromium/Firefox/Linux-WebKit core flows and public TLS regression passed; exact commands/results and retained diagnostic failures in verification/p1-015/.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Implement operator-authorized Administrator password/MFA recovery with version-based session invalidation, correct old-factor handling, mandatory re-enrollment where applicable and protected secret-free audits.

## Exclusions

No public/self-service reset, password-only privileged bypass, Administrator-assisted public email reassignment, unaudited default command/model action or redundant recovery system.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Reuse the restricted operations authorization/provisioning framework and enrollment/gate. Password reset advances session security version while preserving valid MFA material; MFA reset advances both security/MFA versions and invalidates old devices, codes, grants and sessions.

## Frontend and operator responsibilities

Use controlled operator commands and the existing Django re-enrollment/login interfaces. No new public or Next.js recovery interface is appropriate.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-21](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-21](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-22](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-22](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-23](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-23](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-24](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-24](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-25](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-25](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-26](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-26](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write authorization-denial and password-reset session invalidation tests first, then implement that command through the controlled operator interface.
- [x] Validate verified operator identity/permission, target category/UUID, action/reason and hidden credential/password entry before mutation.
- [x] For password reset replace the approved hash and advance only session security state; prove existing MFA credentials and unused recovery codes remain applicable.
- [x] For MFA reset atomically advance both versions, revoke old Device/code/grant authority and sessions, issue a new controlled grant and keep privilege denied until re-enrollment/verification.
- [x] Exercise all alternative reset/password-change/Admin paths to prevent bypass and enforce secret-free protected append-only auditing.
- [x] Test failed/authorized outcomes with correct actor attribution and no secrets; document exact safe recovery/identity verification and demo procedures.

## Observable completion conditions

- [x] Unauthorized recovery cannot mutate an account or grant privilege and is accurately audited without claiming an unverified actor was authorized.
- [x] Password reset invalidates all old Administrator sessions without silently invalidating valid MFA material.
- [x] MFA reset invalidates old factors, recovery codes, grants and sessions and requires controlled re-enrollment before privilege returns.
- [x] Supported command/Admin routes provide no password-only or unaudited recovery bypass; audit access/mutation is restricted.

## Testing and reproducible verification

- Run real operator-command/Admin/API/PostgreSQL integration for denied/authorized resets, old-session rejection and correct separate version behavior.
- Test old TOTP/code/grant rejection after MFA reset, password-reset preservation of the second factor, mandatory re-enrollment and concurrent reset/verification/code consumption.
- Inspect target/operator/action/time/outcome records, distinguish unverified denied claims, and verify no credentials/secrets or unauthorized audit read/update/delete through supported interfaces/runtime authority.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Write operator password/MFA recovery, authorization safeguards, session/factor lifecycle and safe demonstration instructions.
- Update actual security architecture, recovery Use Case/Activity material, database/migration/audit documentation and secret-free verification evidence.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved academic dependencies, not technical reset blockers.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Authorized reset commands/services, accounts-owned epochs/hash, common private grant and command adapters; no migration/dependency change. |
| Delivered documentation/diagrams | docs/architecture/p1-015-operator-recovery.md; docs/setup/p1-015.md; activity/use-case and lifecycle material; current OpenAPI. |
| Real application/report screenshots | Actual secret-free password/MFA reset and read-only Admin screenshots under docs/verification/p1-015/screenshots/. Professor report remains018. |
| Automated test results and runner counts | 467 full backend; 88 affected/33 focused overlap; 89 host; 46 unit; final core browser1 each Chromium/Firefox/Linux WebKit; public TLS1 and extra Chromium cross-site1 passed. README records original failures. |
| Security/configuration/concurrency verification | Both reset types and User-lock orders; denial/rollback/old authority; operations isolation; runtime93source matches; known-secret scan54values/134files0matches; finite coverage limits in README. |
| Manual/browser/demo/document inspection | Source-level fix review and actual Linux360screenshot inspected separately; automated commands use private synthetic prompts, not a claimed human interactive authorization. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | Dated2026-11-23 JSON/XML/runner records; guarded PostgreSQL and synthetic admin-tests; final runtime/source manifests and external checkpoint metadata. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- The authorized host/deployment operator remains in the trust base; this workflow does not claim protection against malicious host root.
- A reset must never be counted successful from command exit alone without verifying session/factor/gate/audit outcomes.

- Historical publication state was unstarted; final scoped completion and exact evidence are recorded above. Extra WebKit cross-site diagnostic closes the engine and remains failed; actual Chromium enforcement and Linux Strict metadata/core flow passed. No exhaustive browser/race or academic acceptance claim.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-23 UTC/local: started after014scoped completion and verified1885entry/661sourcefile checkpoint. Existing operator authorization/enrollment/epoch/session/audit framework is prerequisite-complete. Exercise actual resets only on newly created synthetic targets/guarded disposable test DB; preserve all original data and existing private operator stores/credentials.015scope is explicitly authorized, not a public reset or password-only bypass.

2026-11-23 UTC: scoped completion after actual final467backend/89host/46unit, type/build/schema/runtime and three-engine recovery passes. Independent Spec0; Standards0hard/2optional duplication concerns addressed and parent-reviewed with88affected/full regressions. Additional WebKit cross-site diagnostic remains an explicit verification limitation, not a passing result. All13paused original app/probe processes restored; first8080timeout retained, affected app/gateway restart, final5origins200/no-store. No data reset, limiter clearing, original-store change or Git operation. VS-06 scoped complete; next016; EXT01/02 and Phase1 cumulative delivery incomplete. See README/reviews/source/mapping/external checkpoint metadata.

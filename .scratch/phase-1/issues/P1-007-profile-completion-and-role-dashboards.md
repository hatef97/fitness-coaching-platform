# P1-007: Complete and edit the owned profile and enter the correct dashboard

**ID:** P1-007
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** medium
**Vertical slice:** VS-02
**Implementation status:** complete
**Blocked by:** [P1-006: Verify registration and create one restricted public account](P1-006-atomic-registration-and-restricted-account.md)
**Recommended execution position:** 7 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** Real owned name completion/editing, approved Unicode validation, truthful own state and matching protected dashboards. Architecture/API/screenshots: docs/verification/p1-007/README.md.
**Execution evidence:** Final305backend/PostgreSQL,6Chromium+4Firefox/WebKit,46frontendunit,82overlappinghost passed;type/build/OpenAPI passed. Independent Spec0; Standards1Medium module-boundary finding fixed/retested. No unresolved Critical/High.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Deliver display-name completion and later own-profile editing, truthful read-only account fields and protected Athlete/Coach dashboards through real persisted Django APIs.

## Exclusions

No email/role self-service changes, sensitive/professional fields, credential review, public Coach visibility, fake statistics or later coaching actions.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Whitelist display_name, enforce the approved Unicode/2–80-code-point rules, ownership, immutable fields and backend completion/category gates. Lock/revalidate session before account mutation and preserve Coach verification as backend-controlled/unverified.

## Frontend and operator responsibilities

Build the Persian completion/profile/dashboard journey with genuine account data, direction isolation, matching character counts, clear errors and accessible responsive native controls.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-15](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-15](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-16](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-16](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-17](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-17](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-18](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-18](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-19](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-19](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-20](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-20](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-29](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-29](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-03](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-33](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write one end-to-end completion-to-correct-dashboard test first and implement its real API/UI path for both roles.
- [x] Apply shared Python/TypeScript validation fixtures for trim, Unicode letter/digit classification, code-point length, ZWNJ, punctuation and forbidden controls.
- [x] Persist only the authenticated owner's valid name, expose approved read-only fields and reject unknown/protected mutation inputs.
- [x] Add owner-profile editing and the two backend-protected dashboards; permit normal access only after valid persistence.
- [x] Exercise cross-account/category/completion bypasses, failed-update preservation, escaping and responsive RTL behavior.
- [x] Update API, profile/onboarding diagrams, user guidance and actual verification evidence.

## Observable completion conditions

- [x] Valid persisted completion opens only the correct role dashboard and later valid edits update the same owner.
- [x] Invalid names or crafted owner/email/role/status/permission payloads neither mutate protected state nor disclose another account.
- [x] Display-name counting/validation agrees across frontend/backend and accepted text is escaped.
- [x] Both real role interfaces show only approved fields; Coach status remains unverified and no fabricated business content appears.

## Testing and reproducible verification

- Use focused pure fixtures plus real API/browser tests for 1/2/80/81 code points, supplementary letters, Persian/Latin/mixed names, internal spaces/ZWNJ, punctuation, duplicate names, control/bidi rejection and escaped accepted markup-like text.
- Test anonymous/incomplete/wrong-role requests, direct navigation, forged ownership/read-only mutations and database persistence without mocking backend data.
- Check documented mobile/tablet/desktop viewports, language/direction, identifier isolation, keyboard/error usability; later P1-008/P1-009 complete login/reload persistence scenarios.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Update actual profile/dashboard contracts, completion restrictions and relevant Use Case/Activity material; retain safe real UI/API evidence.
- Document later-field exclusions and true verification status for the eventual SRS and professor report.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved; neither blocks the approved minimal profile/dashboard functionality.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Strict owned profile PATCH, canonical name validation, backend completion/category gates and real Persian completion/profile/dashboard UI. |
| Delivered documentation/diagrams | docs/architecture/p1-007-profile-and-dashboards.md, setup/p1-007.md and generated API; actual schema unchanged. |
| Real application/report screenshots | Actual Athlete/Coach dashboards at360/768/1440px in Chromium/Firefox/WebKit under docs/verification/p1-007/screenshots/. |
| Automated test results and runner counts |305finalbackend/PostgreSQL;6Chromium+4Firefox/WebKit;46frontendunit;82overlappinghost;type/build/OpenAPI passed. |
| Security/configuration/concurrency verification | Ownership/read-only forgery, CSRF/session/category/completion denial, actual lock-wait revocation, controlled PostgreSQL rollback and escaped-name checks passed. |
| Manual/browser/demo/document inspection | Real automated browser journeys and source/document review; no full academic professor demo claimed. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references |2026-11-22; development8080 and guarded test_fcp_identity. Unique command/runner evidence and source hashes under docs/verification/p1-007/. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Full persistence across returning login and page-reload restoration is exercised with P1-008/P1-009; this ticket must not claim those later portions already passed.

- Implementation and all application/manual verification remain unstarted at publication. Relevant prerequisites/build/MFA feasibility checks must actually execute before they can satisfy a gate.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-22 - Started after006 actual scoped completion and D18 evidence/review. Existing owner authorization applies. Approved browser/API/PostgreSQL/pure/configuration seams; no007 implementation/test pass claimed yet.

2026-11-22 - Complete within approved scope. VS-02 complete with006/D18; actual tests/findings/resolutions/docs/risks/retro are in docs/verification/p1-007/README.md. Reload/later-login/logout and formal44-set academic acceptance remain future work. Earlier publication statements are historical. No Git/data destruction/deployment. Next eligible012 depends on completed003.


2026-11-23 CP1-01 v0.1 scope-amendment record: Professional completion/profile/dashboard redesign and explicit phone/demo-proof fields proposed; ownership/role/name/Coach protections unchanged. Existing screenshots are historical. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

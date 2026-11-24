# P1-017: Reproduce the cumulative application and retain real verification evidence

**ID:** P1-017
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-07
**Implementation status:** complete
**Blocked by:** [P1-016: Reconcile SRS, diagrams, database and API documentation](P1-016-academic-database-and-api-documentation.md)
**Recommended execution position:** 17 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** Complete within scope; docs/verification/p1-017/README.md and reviews.md
**Execution evidence:** 467backend/PostgreSQL,92overlappinghost,46frontendunit; primary browser groups6public/2Admin/11TLS/10coordination/9normalprofile-login/6verification-restoration/1surface passed, with repeated corrected-procedure checks. Failed history and independent reproduction limits retained.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Reproduce the cumulative real full-stack candidate from the delivered instructions, run the required automated suites and documented manual checks, and capture actual release-bound evidence and safe application screenshots for professor evaluation.

## Exclusions

No mocked backend acceptance, fabricated test counts/screenshots, shared production secrets, external paid SMS requirement, unapproved performance threshold, production deployment or automatic release/Git action.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Verify migrations, PostgreSQL constraints/races, OTP/outbox/Redis/proxy security, public sessions, Admin/MFA/recovery, actual API documentation and configuration in isolated environments. Use synthetic data and the approved operational boundaries.

## Frontend and operator responsibilities

Exercise both public roles and separate Django Admin through the shared origin, including real local mail, profile completion/updates, dashboards, reload/refresh/logout and responsive Persian RTL behavior.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-01](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-01](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-02](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-02](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-03](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-03](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-04](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-04](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-05](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-05](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-06](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-06](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-07](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-07](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-08](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-08](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-09](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-09](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-10](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-10](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-11](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-11](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-12](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-12](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-13](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-13](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-14](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-14](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-15](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-15](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-16](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-16](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-17](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-17](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-18](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-18](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-19](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-19](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-20](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-20](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-21](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-21](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-22](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-22](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-23](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-23](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-24](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-24](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-25](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-25](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-26](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-26](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-27](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-27](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-29](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-29](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-30](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-30](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-01](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-31](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-02](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-32](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-03](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-33](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-05](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-35](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-06](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-36](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-08](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-38](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-DEL-01](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-39](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |
| [P1-DEL-02](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-40](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |
| [P1-DEL-03](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-41](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |
| [P1-DEL-04](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-42](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Prepare a clean isolated reproduction from documented prerequisites and identify the actual source/application artifacts, locks, images and reviewed configuration before evidence collection.
- [x] Run the existing approved pure, API/security, PostgreSQL/migration/concurrency, operator/Admin and real browser suites; record actual command/date/environment/output and runner counts.
- [x] Reproduce professor startup and synthetic demonstration data/accounts, real local email receipt and both public journeys solely through documented interfaces.
- [x] Reproduce controlled Administrator provisioning, TOTP enrollment/login and approved emergency/operator recovery using safe synthetic secrets; verify isolation and no bypass.
- [x] Perform documented RTL/mixed-direction/mobile/tablet/desktop and core-browser checks plus isolated deployed-mode TLS/cookie/host/proxy/debug/inbox configuration checks.
- [x] Capture real safe screenshots and separate manual results from automated results; sanitize or disable secret-bearing traces and preserve failures/skips/unexecuted work honestly.
- [x] Reconcile reproduction gaps against P1-016 instructions and record what actually ran; supply verified evidence inputs for the professor report without claiming report/whole-phase acceptance yet.

## Observable completion conditions

- [x] The professor can start and exercise the real cumulative Next.js/Django/PostgreSQL/Redis/local-inbox application from the supplied instructions.
- [x] Required automated suites have actual reproducible outcomes tied to source/configuration/artifacts and isolated test database identity.
- [x] Manual browser/demo/security results and safe real screenshots are recorded distinctly from automated counts.
- [x] Any failing/blocked/unexecuted required check stays visible and prevents the corresponding passing/phase-ready claim; no live deployment is implied.

## Testing and reproducible verification

- Execute pytest/pytest-django with isolated PostgreSQL and real Redis where relevant, Vitest for approved pure frontend behavior, and Playwright through the real shared-origin E2E stack/local inbox.
- Cover all software/configuration acceptance sets and documentation/API checks in P1-AC-01–42; retain real commands, tool/environment/lock/image identifiers, date, counts/output and failures/skips.
- Use a separately trusted isolated TLS test profile rather than globally disabling certificate verification; verify proxy IP spoofing, CSRF/cookies/cache, sensitive logs/storage and environment separation.
- Record manual RTL/usability, professor reproduction and controlled authenticator/operator participation honestly. Backup/retention defaults stay configurable documented policies, not speculative extra academic gates.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Deliver reproducible full-stack/demo/test instructions, safe synthetic data/account procedure, secure MFA setup and operator recovery guidance verified against the candidate.
- Retain executed automated/manual/security evidence and real screenshots for the acceptance checklist, professor HTML report and eventual manifest; distinguish code/source identity from later generated report artifacts.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 remains unresolved and prevents an unqualified academic-compliance claim even if technical checks pass. EXT-02 remains unresolved; this reproduction makes no calendar promise. Record both in demo/evidence notes without blocking unrelated technical checks.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Same approved product; fresh professor-demo8086 profile, guarded synthetic setup, reproducible verification and safe readiness corrections. No application business module expansion. |
| Delivered documentation/diagrams | docs/demo/phase-1-professor-demonstration.md, selected nonsecret account manifest, setup/verification/reviews/scenario index and actual migration/environment reconciliation. |
| Real application/report screenshots | Actual three-engine public dashboards/profile/logout, Admin recovery/read-only/Swagger, responsive/validation and TLS screenshots; diagram images are labelled separately. Report018 remains separate. |
| Automated test results and runner counts | 467backend;92host(overlap);46unit; type/build/audits passed. Primary browser6public+2Admin+11TLS+10coordination+9normal+6restoration+1surface passed; repeated/independent failures/retries are separately recorded, not summed as unique counts. |
| Security/configuration/concurrency verification | Fresh0table->18migrations/schema, runtime93product matches/operatorstore isolation, real gateway36matrix/20accepted10throttled/6forgery/independentpeer, actualTLS, safeAPI12checks, source/lock/image identity and known-secret scan. |
| Manual/browser/demo/document inspection | Actual selected visual/source inspection distinct from automation; independent original guide3pass1timeout then1affectedpass, corrected parent sequential1+1+2pass. No pristine-OS install, human credential entry or professor acceptance invented. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | 2026-11-23UTC records under verification/p1-017; guarded test databases, freshprofessor-demo and preserved localtest contexts. Final backend6050d4.../frontend628898...,93product matches, source/mapping/external checkpoint metadata. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- P1-018 still must build/verify the offline report and P1-019 must reconcile the final checkpoint; test execution alone does not complete Phase 1.
- No application test has run at ticket publication. An unavailable required environment or failed test becomes an actual recorded blocker, never an assumed pass.

- Historical publication was unstarted. Final scoped verification is recorded above; failed runs/diagnostic limits remain visible and do not establish report/final44set/academic acceptance.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-23 UTC: started after016scoped completion and verified2114entry/697source external checkpoint. Prepare a fresh professor-demo local project/port8086 with separate new secrets/data, preserving original demo8081 and all other existing data. No approved architecture/security/requirements change; this is a local isolated reproduction of the same candidate. Existing policy limits stay intact. First configuration red precedes setup support; then full regressions/build/migrations/browser/operator/manual evidence and independent review.

2026-11-23UTC: complete within scope after actual verification, reviewed corrections, final runtime/source/schema/API checks and restored original processes. On continuation owned data/gateway containers had recently exited255; restarted only existing owned containers, preserved all volumes/data and unrelatedjob-board; final5origins200/no-store. Extra professor/TLSapp processes stopped/data retained. Source/mapping/external checkpoint identifies uncommitted contents. Next018; EXT01/02andPhase1incomplete.


2026-11-23 CP1-01 v0.1 scope-amendment record: Prior candidate verification/demo is historical email behavior. New phone/migration/UI/security/Admin regression and synthetic demo evidence are required; old counts are not phone proof. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

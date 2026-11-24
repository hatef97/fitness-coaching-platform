# P1-016: Reconcile SRS, diagrams, database and API documentation

**ID:** P1-016
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** medium
**Vertical slice:** VS-07
**Implementation status:** complete
**Blocked by:** [P1-011: Keep sessions safe across tabs, races and dependency failures](P1-011-cross-tab-session-races-and-failure-handling.md); [P1-015: Recover Administrator credentials through audited operator commands](P1-015-operator-controlled-recovery-and-auditing.md)
**Recommended execution position:** 16 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** Complete within scope; docs/verification/p1-016/README.md and reviews.md
**Execution evidence:** Fresh18table PostgreSQL catalog/rights, no-op migration and guarded model drift, runtime OpenAPI identity,12real API checks,44mapping/physical/API/SVG consistency, independent reviews and corrected findings.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Reconcile the cumulative Phase 1 SRS v1.0, Use Case/Activity diagrams, architecture/security/database/migration documentation, actual physical ERD, Planned semester conceptual ERD and real Swagger/OpenAPI contracts against the delivered implementation.

## Exclusions

No application feature expansion, speculative later-phase migrations, assumed twelve-table compliance, invented commands, placeholder diagrams or silent edits to approved requirements/acceptance mappings.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Inspect actual supported APIs, authentication/CSRF/error behavior, migrations, introspected schema and module boundaries; execute representative documented API calls. Do not silently alter approved requirements to match implementation defects.

## Frontend and operator responsibilities

Compare the real public and Django Admin journeys, pages, RTL/error/guidance states and run/evaluation instructions with the diagrams/SRS/API descriptions.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-27](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-27](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-06](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-36](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-DEL-01](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-39](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |
| [P1-DEL-02](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-40](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Define documentation/schema/API consistency checks before changing delivery documentation; use the approved delivery and PostgreSQL/API seams.
- [x] Reconcile SRS v1.0 and relevant Use Case/Activity and architecture/security interaction material with actual flows and the approved requirements.
- [x] Generate/check the physical ERD against real migration/schema fields, relations and constraints; classify business, application security-support and framework tables separately.
- [x] Maintain the separate semester conceptual ERD with future entities Planned and unresolved relationships explicit; no map module or future-table implementation is implied.
- [x] Verify Swagger/OpenAPI operations, authentication/CSRF, inputs/errors and representative executable calls against the actual application.
- [x] Reconcile public recovery, operator/MFA, setup, test and professor-evaluation instructions and explicitly record external academic assumptions.

## Observable completion conditions

- [x] All named academic/technical documents are present and consistent with the actual delivered behavior or explicitly label a gap.
- [x] Physical ERD and migration/schema inspection agree; the conceptual ERD clearly separates Planned/Unresolved material.
- [x] Documented API operations/commands are real and representative calls produce the documented outcomes.
- [x] EXT-01/EXT-02 and any implementation/requirement discrepancy remain visible; academic compliance/deadline is not silently inferred.

## Testing and reproducible verification

- Automate applicable OpenAPI/schema/route consistency and migration/schema checks, then execute representative documented API calls.
- Manually compare SRS, Use Case/Activity diagrams, architecture and both ERDs with actual browser/operator flows and schema; record manual results separately.
- Verify setup/security/recovery instructions reference existing interfaces and safe configuration without credentials. A proposed diagram is not implementation evidence.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Deliver the reconciled SRS v1.0, Use Case/Activity and architecture/security material, actual physical ERD, Planned semester conceptual ERD and database/migration documentation.
- Deliver actual Swagger/OpenAPI, setup/test/operator/recovery and professor-evaluation instructions; preserve the 44 stable requirement/acceptance mappings and request review for any necessary behavior change.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 remains unresolved: the documentation must flag the professor's 12-table interpretation and cannot claim unqualified database compliance. EXT-02 remains unresolved: retain the conflicting final-deadline wording without selecting/rebasing dates. Neither prevents preparing accurate qualified documentation.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Documentation-only reconciliation plus repeatable schema/diagram/API/delivery check tools;330existing backend/frontend files byte-identical to015. |
| Delivered documentation/diagrams | SRSv1.0 with44approved traces; cumulative architecture/UseCases/Activities;6offlineSVGs; actual18table physical catalog and separate Planned/Unresolved ERD; migration/API/setup guidance; root navigation. |
| Real application/report screenshots | Actual generated activity render inspected/saved as diagram evidence; historical actual015application screenshots remain identified. No new application/report screenshot claim in016. |
| Automated test results and runner counts | 12representative API checks; structural check9artifacts/44mappings/18tables+keys+FKcardinalities+constraints/11operations+security/6SVGs. Initial missing-artifact and two correction reds retained; finalgreen. No new467backend run claimed. |
| Security/configuration/concurrency verification | Fresh isolatedPG18table/runtime-rights and rollback probes; no pending migrations; guarded model-drift No changes detected; fail-on-warning runtimeOpenAPI matches byte-for-byte. Prior015product security/races apply via330unchanged product hashes. |
| Manual/browser/demo/document inspection | Source/manual comparison of real page/route/permission/factor/session/schema behavior; shared-browser actual SVG render/path sampling; own tabclosed. Full cumulative professor demo017 remains separate. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | Dated2026-11-23 JSON/schema/PNG records and setup/p1-016.md; guardedtest_fcp_migrations and localhost8084.015product hashes plus016finalsource/mapping/external checkpoint identify contents. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- This is reconciliation of documents maintained during earlier tickets, not permission to defer all academic work until now.
- If implementation differs from approved behavior, identify/fix it through authorized work or obtain scope review; do not rewrite acceptance to manufacture success.

- Historical publication was unstarted; final scoped016verification is recorded above. This does not establish cumulative44scenario/demo/report/academic acceptance. Extra015WebKit cross-site diagnostic remains a documented browser coverage limitation.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-23 UTC: started after011/015 scoped completion, actual prerequisite verification and verified015external2065entry checkpoint. Approved scope/mappings remain unchanged. First delivery-seam check: missing SRS v1.0/conceptual ERD/API matrix and structural physical-schema consistency; inspect real isolated PostgreSQL schema and actual API responses. No product requirement change or existing data reset.

2026-11-23 UTC: complete within scope. Independent Spec2Medium/Standards2observedMedium(sharedBearerissue) exposed3unique documentation defects: guest authmatrix, FKmarkers and hiddenSVGbranch. All corrected and parent-reviewed; actual reds/greens and finalstructural+browsergeometry evidence retained. No product requirement/source/security change, newmigration/dependency, datareset/Git/deployment. EXT01/02unresolved, Phase1incomplete. Next017after durable checkpoint.


2026-11-23 CP1-01 v0.1 scope-amendment record: SRS/Use Case/Activity/physical ERD/migrations/API must be renewed for an amended candidate. Current implemented-email records remain historical; no phone implementation claimed. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

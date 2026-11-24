# P1-002: Establish isolated PostgreSQL tests and the custom identity schema

**ID:** P1-002
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-00
**Implementation status:** complete
**Blocked by:** [P1-001: Run a build-verified shared-origin application](P1-001-build-verified-shared-origin-application.md) — dependency satisfied; no remaining P1-002 blocker.
**Recommended execution position:** 2 of 19
**Execution authorization:** Owner explicitly authorized P1-002 implementation and verification only. P1-003 and later tickets, commits, tags, pushes and deployment remain unauthorized.
**Implementation evidence:** Custom UUID User, PostgreSQL constraints, initial migrations, separate migration/runtime/test authority and isolated runners implemented. See [database notes](../../../docs/database/phase-1-identity.md).
**Execution evidence:** Post-review email correction verified with 93 isolated PostgreSQL/container tests and 53 overlapping host tests passing. Original frontend/browser evidence remains historical; see [focused resolution](../../../docs/verification/p1-002/email-validation-fix/README.md) and [original verification](../../../docs/verification/p1-002/README.md).

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Establish the approved custom User before framework authentication migrations, canonical database-enforced email identity/category constraints, and a safe PostgreSQL migration/test boundary. Only structures required by this identity/foundation gate are introduced.

## Exclusions

No unverified public-account creation, speculative future-phase tables, profile CRUD, SQLite substitution or table-count padding. Public profile creation is P1-006.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Implement the custom identity, canonical ASCII/punycode email validation, row-level category/flag rules and database uniqueness. Separate migration/runtime/test authority and refuse non-test database targets in automated runners.

## Frontend and operator responsibilities

Reuse P1-001's shell; no additional product page is appropriate for this database/operator seam. Later forms consume these canonical identity rules.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-01](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-01](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-02](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-02](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-03](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-03](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-05](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-35](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-06](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-36](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. Actual failing-then-passing checks and final results are retained in the linked P1-002 evidence; no full phase acceptance is inferred.

- [x] Write constraint, normalization, migration and test-target-safety checks first at the approved PostgreSQL/pure/configuration seams.
- [x] Configure the custom User as the initial accounts migration before any default authentication/admin identity is migrated.
- [x] Enforce canonical unique email across all categories, UUID application identity and approved category/flag consistency; preserve plus tags/dots and reject noncanonical stored forms.
- [x] Configure isolated PostgreSQL test services, identities and credentials; make the runner refuse development/demo/deployed targets before destructive setup.
- [x] Exercise empty/repeated migrations, direct noncanonical/duplicate writes and synchronized cross-category email collisions using isolated connections.
- [x] Document the actual schema/constraints, required framework accounting, migration commands and safe test procedure.

## Observable completion conditions

- [x] Database-backed tests actually use isolated PostgreSQL and cannot initialize an ordinary application database.
- [x] The first migration creates the intended custom identity and database constraints enforce canonical identity under direct/concurrent writes.
- [x] Category/flag violations fail rather than granting privileges; normalization agrees with approved application policy.
- [x] Physical ERD and database notes describe only real migrated structures and retain the external academic count question.

## Testing and reproducible verification

- Run PostgreSQL migration/constraint/concurrency tests with independent connections, including conflicting case variants and Administrator/public identity collisions.
- Verify unsafe test-target configurations are rejected using controlled configuration fixtures without attempting destructive operations on real development/demo data.
- Run pure email validation independently of PostgreSQL where no database access is needed; cover ASCII/punycode, whitespace, dots/plus tags and malformed input.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Update initial physical ERD, schema/constraint and migration notes, framework/application table classification and reproducible PostgreSQL test instructions.
- Feed actual database decisions into the SRS/academic ERD package; do not call planned tables implemented.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 is unresolved: implement the approved incremental schema, but professor clarification is required before an unqualified academic database-compliance claim. EXT-02 remains an unresolved calendar matter, not a database implementation blocker.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Custom accounts.User with UUID identity, canonical email, category/flag/verification/password/length/version constraints, three accounts migrations and guarded isolated PostgreSQL testing. [Exact file inventory](../../../docs/verification/p1-002/files-changed.json). |
| Delivered documentation/diagrams | [Actual identity schema](../../../docs/database/phase-1-identity.md), [physical ERD with all actual fields/constraints](../../../docs/database/phase-1-physical-erd.md), [safe setup](../../../docs/setup/p1-002.md) and verification records. One business table and seven framework integration tables; EXT-01 unresolved. |
| Real application/report screenshots | No new product page in this operator/database ticket. Real existing-shell regression screenshots at [360px](../../../docs/verification/p1-002/screenshots/foundation-360.png), [768px](../../../docs/verification/p1-002/screenshots/foundation-768.png), [1440px](../../../docs/verification/p1-002/screenshots/foundation-1440.png); no professor report completion claimed. |
| Automated test results and runner counts | Latest [correction evidence](../../../docs/verification/p1-002/email-validation-fix/README.md): 93 container tests (43 DB-backed) and 53 overlapping host tests passed; zero failures/errors/skips. Original PostgreSQL/host runs were 87/49. Original frontend 6 and each browser environment 7 remain historical; they were not rerun for the validator-only correction. |
| Security/configuration/concurrency verification | Test-only cluster/settings/role preflight; negative setup probes; direct CHECK/UNIQUE/UUID tests; three independent-connection duplicate-email races; real runtime CREATE/ALTER denial and rolled-back DML proof. [Actual schema/privilege snapshot](../../../docs/verification/p1-002/schema.json). Admin remains denied. |
| Manual/browser/demo/document inspection | Real browser regressions and automated schema introspection executed. Local documentation links and protected inputs checked. No manual professor acceptance or complete phase review claimed. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | Executed 2026-11-22 Asia/Tehran (UTC artifacts may show 2026-11-21). [Commands/output](../../../docs/verification/p1-002/commands.json), [environment/image identities](../../../docs/verification/p1-002/environment.json), [source hashes](../../../docs/verification/p1-002/source-hashes.json), JUnit/JSON and schema evidence retained. Only isolated test databases migrated; development/demo/E2E app schemas remain empty. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- The independent combined review's Medium email-validator/database mismatch is resolved. Quoted U+0001 and DEL now raise Persian Django ValidationError before persistence; direct writes remain rejected by the unchanged database constraint. [Actual correction evidence](../../../docs/verification/p1-002/email-validation-fix/README.md).

- Exactly-one matching public profile is completed through the atomic interfaces in P1-006; do not claim cross-table CHECK constraints enforce it.
- The approved nine application-owned tables are an eventual Phase 1 design, not permission to create all tables in this foundation ticket.

- P1-002 is complete with scoped evidence. P1-003's dependency on this identity/test foundation is satisfied; its encrypted Device/MFA feasibility remains unimplemented and unverified.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- No P1-003 or later work is authorized or started. Development/demo migration execution, full phase acceptance and professor review are not claimed.

## Comments

Post-review focused correction — Owner authorized only resolution of the confirmed Medium email-validation defect. Four new pure regressions failed before the fix, then passed after a visible-ASCII check was added. Two direct-write PostgreSQL regressions also passed. Final runs: 93 container/PostgreSQL and 53 overlapping host tests passed, with zero failures/errors/skips; model/migration consistency reported No changes detected. Models, migrations, requirements and other tickets remain unchanged. P1-003 and the autonomous implementation workflow were not started. Exact commands, timestamps and current source identities are in the focused evidence record.

At publication, the owner approved the 19-ticket breakdown only, including the stable-ID filename convention, internal checklists and P1-004 sequencing clarification. No implementation or successful verification was claimed at publication.

2026-11-22 — Owner authorized P1-002 implementation only. P1-001's verified foundation supplied the prerequisite. Custom identity, constraints, migration/test authority and physical schema documentation were implemented and verified as recorded above. Separate Standards and Spec reviews each identified the same Unicode case-mapping issue; it was corrected and regression-tested. Final PostgreSQL/host suites and real shared-origin regressions passed. Development/demo data and all other tickets were preserved. No commit, tag, push, deployment, phase completion or professor acceptance occurred.


2026-11-23 CP1-01 v0.1 scope-amendment record: Proposed nullable canonical phone, contact/proof/channel fields and targeted constraint amendments require isolated fresh/populated migration and legacy/Admin preservation tests; no migration is authorized or run. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

# P1-012: Provision an Administrator and complete controlled MFA enrollment

**ID:** P1-012
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-05
**Implementation status:** complete
**Blocked by:** [P1-003: Prove encrypted django-otp Device and the complete MFA gate](P1-003-encrypted-device-and-mfa-gate-feasibility.md)
**Recommended execution position:** 8 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** Controlled operations/enrollment, protected grant/codes and audit; docs/verification/p1-012/README.md
**Execution evidence:** 334 backend/PostgreSQL; 87 overlapping host; 46 frontend unit; 1+6+3 overlapping Chromium; build/type/OpenAPI/audit passed. See scoped evidence.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

Only P1-003 is a blocking ticket. The recommended single-developer order places this work after P1-007, but public registration is not an additional technical dependency.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Provide the controlled operator-to-first-Administrator-enrollment journey using the proven Device/gate, strong password authentication, protected expiring grants, initial recovery-code presentation and secret-free provisioning audits.

## Exclusions

No public Administrator signup/reset, caller-supplied operator name as authority, secrets in command arguments/history/logs, password-only privileged route or public email OTP reuse.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Authorize individual operators through the restricted operations profile/store, hidden credential entry, target/action/reason confirmation and transactions. Provision only dedicated Administrators with Argon2/approved password policy, preserve normalized email/category invariants and gate ordinary bypass commands/actions.

## Frontend and operator responsibilities

Use Django-rendered password/controlled-enrollment screens, local QR generation and initial one-time recovery-code presentation, with Persian guidance/LTR codes and CSRF protection. No Next.js administrative UI.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-01](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-01](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-02](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-02](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-03](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-03](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-21](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-21](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-22](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-22](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-23](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-23](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-24](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-24](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-26](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-26](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-06](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-36](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write authorized/denied operator provisioning and first-enrollment integration tests before implementing the respective behavior.
- [x] Restrict operator authorization credentials/secret mounts to the operations profile; verify identity and action permission, confirm target/action/reason and hide credential input.
- [x] Provision the dedicated unique-email Administrator with approved flags/permissions, Argon2 and standard validators including the approved 14-character minimum; keep public accounts unusable-password-only for this backend.
- [x] Create the protected 256-bit single-use enrollment grant with 15-minute expiry and matching MFA version; permit only password/grant/CSRF-validated controlled enrollment.
- [x] Reuse the encrypted Device and complete gate from P1-003, verify the authenticator before privilege, and preserve approved partial-session restrictions.
- [x] Generate ten independent 128-bit emergency codes on confirmed enrollment, store protected digests and present them once without a later redisplay interface.
- [x] Introduce required enrollment/recovery/audit structures incrementally, record verified operator outcomes/denials without secrets, and gate createsuperuser/changepassword or Admin actions that could bypass the controlled process.
- [x] Execute real operator/Admin/browser tests and document secure bootstrap with synthetic demonstration identities, safe evidence and actual schema changes.

## Observable completion conditions

- [x] An authorized operator can provision a category/permission-consistent Administrator and complete controlled password-plus-TOTP enrollment through the shared origin.
- [x] Unauthorized provisioning, duplicate-email/category conflicts, expired/reused/incorrect grants and incomplete MFA state cannot gain privilege.
- [x] Recovery codes are protected and shown only at initial permitted presentation; passwords, grants and MFA material are absent from ordinary logs/history/report evidence.
- [x] Provisioning actions are audited with verified actor identity where established; alternative commands/Admin edits do not expose an unaudited bypass.

## Testing and reproducible verification

- Use real management-command/Admin/browser/PostgreSQL integration for authorized/denied operator identity, permission, password validation/hash and category/normalized-email collisions.
- Test grant expiry/single use/version binding, initial enrollment, MFA-required privilege, encrypted storage, initial recovery-code secrecy and no redisclosure.
- Inspect operations/web/worker secret isolation and command/log surfaces; verify audit records and database restrictions rather than assuming a supplied operator ID is authenticated.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Write the exact controlled provisioning/bootstrap/MFA enrollment procedure, operator trust boundary and safe professor setup instructions.
- Update SRS/security decisions, initial-administration Use Case/Activity material, actual support-table migrations/physical ERD and secret-safe audit/evidence procedures.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 remains unresolved; new security-support tables do not prove the university ERD count. EXT-02 remains unresolved; no deadline is created by this provisioning milestone.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Controlled operator command, pending/confirmed MFA and initial protected codes; final-source-hashes.json |
| Delivered documentation/diagrams | docs/setup/p1-012.md; architecture activity/use-case contribution; physical ERD and actual18-table schema |
| Real application/report screenshots | Real Chromium screens under docs/verification/p1-012/screenshots; QR/manual/recovery material masked; no report completion claimed |
| Automated test results and runner counts | 334 backend/PostgreSQL; 87 overlapping host; 46 frontend unit; 1+6+3 overlapping browser; raw commands/results in p1-012 evidence |
| Security/configuration/concurrency verification | Grant/CSRF/version/concurrent confirmation/privacy/audit rollback; runtime audit mutation and DDL denied; dependency audit no known vulnerabilities; operator store absent from web/worker |
| Manual/browser/demo/document inspection | Automated real8084 enrollment/public regressions; manual shared browser login GET200; masked image inspected; five origins restored200 |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | docs/verification/p1-012/README.md and unique JSON/XML records; test_fcp_identity, test_fcp_migrations, fcp_admin_tests;85 runtime product files matched |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- P1-003 feasibility must actually pass before this dependent work; library assumptions do not satisfy that gate.
- Returning TOTP login is P1-013, recovery-code authentication is P1-014 and controlled resets are P1-015. Initial code generation belongs here but does not establish recovery-login acceptance.

- Implementation and all application/manual verification remain unstarted at publication. Relevant prerequisites/build/MFA feasibility checks must actually execute before they can satisfy a gate.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-22 - Started in approved dependency order after VS-02. P1-003 encrypted Device/gate prerequisite has passed and remains covered by the final305-test007 regression. Owner authorization covers implementation; no Git/deployment/data destruction. Test-first operator/enrollment seams apply.

2026-11-22 - Completed within scope after actual334-test backend/PostgreSQL regression and final3-test Chromium run. Independent Spec found High missing root routing and Medium echoed getpass fallback; both fixed with retained failing regressions and passing affected checks. Independent Standards0 findings. Small corrections implementer-reviewed; no independent rerun claimed. All temporary idle app/probe stops restored;8080-8084 verified200. No existing development/demo/test/gateway schema changed; new admin-tests and isolated rehearsal migrated additively. Remaining012 limitations: lost initial code/grant presentation needs controlled015 recovery, returning login013/recovery authentication014 unfinished. Full Phase1/academic gates and EXT-01/EXT-02 remain unresolved. No Git/deployment/destructive action. Continue013 automatically.

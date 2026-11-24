# P1-014: Authenticate with a password and one emergency recovery code

**ID:** P1-014
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-06
**Implementation status:** complete
**Blocked by:** [P1-013: Sign in to permission-gated administration using password and TOTP](P1-013-administrator-password-and-totp-login.md)
**Recommended execution position:** 14 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** [Implemented behavior/review/verification](../../../docs/verification/p1-014/README.md)
**Execution evidence:** 434 backend/PostgreSQL,27 overlapping focused,87 host,46 unit; recovery Chromium/Firefox/WebKit plus returning TOTP/public browser regressions passed. Type/build/OpenAPI/runtime isolation passed. Independent Spec0defects; Standards1Low reproduced/fixed/verified. All13paused processes restored,5origins200/no-store; verified uncommitted checkpoint accompanies closure.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Support emergency Administrator authentication using a valid password plus one protected unused recovery code through the existing verification interface and privileged-session gate.

## Exclusions

No passwordless recovery, public reset endpoint, reusable emergency code, secret logging or parallel authentication system.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Atomically consume the current-MFA-version recovery digest under lock, require valid password/partial-session context and apply rate limits. Record the actual recovery factor rather than pretending TOTP was supplied, preserving category/permission/version/session controls.

## Frontend and operator responsibilities

Add recovery-code mode to the existing Django verification screen with safe Persian feedback and no post-enrollment code redisplay.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-22](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-22](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-24](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-24](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-26](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-26](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write the password-plus-unused-code success case and missing/wrong-password/reuse failures first.
- [x] Implement current-version protected digest verification and locked one-time consumption through the same approved session gate.
- [x] Connect recovery mode and correct factor/audit state without exposing stored codes or weakening TOTP/session requirements elsewhere.
- [x] Synchronize competing consumption and test session/public-isolation, CSRF and safe error behavior.
- [x] Document emergency authentication and safe professor reproduction using only synthetic secrets.

## Observable completion conditions

- [x] Valid password plus an unused valid current recovery code satisfies the second factor and only permitted administration is available.
- [x] Wrong/missing password, invalid/old/reused code and concurrent second consumption fail.
- [x] Code values stay protected at rest, unavailable after initial presentation and absent from logs/reports.
- [x] Recovery login preserves the same privileged gate, session limits, CSRF and public/admin separation.

## Testing and reproducible verification

- Use browser/operator/API/PostgreSQL integration for the password/partial-session/code matrix and independent-connection double-consumption races.
- Test rate/CSRF/session/category/permission failures and inspect actual audit/factor outcomes without logging secrets.
- Verify no subsequent response/UI/storage interface returns recovery codes and no public authentication route gains Admin access.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Update emergency authentication procedure, code lifecycle, audit/factor semantics and safe demo instructions.
- Retain real one-time/race/security outcomes for cumulative testing and the professor report without retaining usable codes.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved academic questions and are not blockers for emergency-code authentication.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Emergency factor on existing Admin verify route; protected current-code consumption/audit under User-Device-Code locks; same password/session/permission gate, real factor marker, masked Persian input and accessible error association. No schema/dependency/public JSON API change. |
| Delivered documentation/diagrams | docs/architecture/p1-014-emergency-authentication.md (security, lifecycle, failure boundary/activity), docs/setup/p1-014.md, actual docs/api/phase-1-openapi.json; reviews/retro in evidence. |
| Real application/report screenshots | Actual empty/rejected recovery screens at360/768/1440 and returning-Admin/public images under docs/verification/p1-014/screenshots; two explicitly visually inspected; final report remains later work. |
| Automated test results and runner counts | Full434backend/PostgreSQL,27overlapping focused,87host,46unit;3Chromium+1Firefox+1WebKit browser cases passed. Retained initial missing-feature/red-accessibility and corrected denied-status assertion failures. |
| Security/configuration/concurrency verification | Real independent-session single consumption, missing/wrong password, reuse/old/revoked/invalid codes, limits/CSRF, epochs/permissions/time boundaries, pre-consumption rollback and post-consumption session-store failure, privacy/no redisclosure;88runtime Python files match and operator store absent web/worker. |
| Manual/browser/demo/document inspection | Actual360px empty and1440px rejected-code screens visually inspected. Fresh independent Spec0defects, Standards1Low fixed/red-green verified; parent correction review, no independent test execution. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | docs/verification/p1-014/README.md, setup/p1-014.md and retained JSON/XML/runner records;2026-11-23UTC/local, guarded test_fcp_identity and isolated preserved Admin8084profile. Final source/mapping hashes and verified external ZIP identify uncommitted checkpoint. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Recovery-code login is distinct from operator resets; reset/invalidation acceptance is P1-015.
- Initial controlled recovery-code presentation is required functionality, not permission to redistribute codes as evidence.

- Historical publication was not implementation evidence. Scoped014implementation and checks now pass;015operator resets and cumulative44-set/academic delivery remain incomplete.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Execution used explicit owner003..019authorization; no Git/publication/deployment or destructive operation.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-23 UTC/local: started after011scoped completion/verified1810entry external checkpoint. Actual013permission/TOTP prerequisite complete; recovery digests/initial one-time presentation exist from012. Use existing verify route and shared privileged gate; no new authentication architecture or public reset. First observable password-plus-code tracer will precede implementation.

2026-11-23 UTC/local closure: completed within scope;434backend/27overlapping focused/87host/46unit and5finalbrowser cases passed. Independent Spec0defects, Standards1Low error association reproduced/fixed/verified. Post-consumption session-failure behavior explicitly observed/documented. All13originalapp/probe processes restored; initial3origin timeouts retained, application/gateway-only restart then all5origins200/no-store.23known private synthetic values/43textartifacts0matches (limited scan/noOCR). Next015authorized/prerequisite014satisfied; VS-06 and Phase1 incomplete, EXT01/02unresolved.

# P1-011: Keep sessions safe across tabs, races and dependency failures

**ID:** P1-011
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-04
**Implementation status:** complete
**Blocked by:** [P1-010: Log out and immediately revoke the current session](P1-010-logout-and-immediate-session-revocation.md)
**Recommended execution position:** 13 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** [Implemented behavior, review, tests and VS-04 checkpoint](../../../docs/verification/p1-011/README.md)
**Execution evidence:** 407 backend/PostgreSQL, 87 overlapping host, 46 frontend unit; final 9 TLS + 9 HTTP Chromium, 2 Firefox/WebKit passed; type/build/OpenAPI/runtime isolation passed. Independent Spec0 / Standards0 actionable findings; coverage limits retained.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Complete non-secret cross-tab identity coordination and prove the approved refresh/logout/protected-mutation order and fail-closed behavior under concurrency, late responses and dependency outages.

## Exclusions

No token rotation/reuse alarm, persistent cross-tab token cache, Redis active-session truth, global logout or cancellation of operations authorized before revocation.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Use authoritative PostgreSQL session checks and consistent session-before-account locking for mutations; preserve immutable revoked state and approved outcomes for work already authorized before logout.

## Frontend and operator responsibilities

Coordinate sign-out/identity changes with BroadcastChannel notifications containing no credentials, per-tab single-flight and generation guards. Distinguish same-browser peer tabs from genuinely independent browser/device sessions.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-11](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-11](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-12](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-12](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-13](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-13](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-14](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-14](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-15](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-15](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-17](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-17](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-29](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-29](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-30](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-30](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-02](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-32](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write one synchronized observable race at a time before changing the relevant locking/frontend behavior; reuse existing seam tests rather than duplicating them.
- [x] Prove both refresh-before-logout and logout-before-refresh outcomes under independent PostgreSQL connections; never reset revocation or recreate a missing session.
- [x] Exercise protected profile mutation versus logout with session-then-account lock order and the documented preauthorized-read policy.
- [x] Connect and test peer-tab identity/sign-out events and late login/refresh response rejection without broadcasting secrets.
- [x] Test account replacement/current-browser session revocation versus independent-session isolation and missing/unavailable PostgreSQL session authority.
- [x] Document accepted race outcomes and retain reproducible synchronization/browser procedures and real results.

## Observable completion conditions

- [x] Every accepted race outcome follows the approved order; no access/refresh session resurrects after revocation.
- [x] A mutation following revocation is denied and previously authorized work is described accurately rather than claimed retroactively cancelled.
- [x] Peer tabs discard stale private state and old responses cannot restore the wrong identity; independent sessions remain isolated.
- [x] Unverifiable session/User state fails closed without relying on JWT validity or a Redis cache.

## Testing and reproducible verification

- Run transaction-enabled tests with independent PostgreSQL connections for refresh/logout/mutation ordering and synchronized browser-context tests for cross-tab effects.
- Inject session storage failures and late responses at the approved seams; verify actual API denials and UI states, not private-method calls.
- Test current-browser identity changes and shared refresh-cookie semantics separately from independent device contexts; inspect notification/storage content for token leakage.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Document exact race/in-flight policy, failure behavior, cross-tab/account-switch semantics and repeatable concurrency verification.
- Update security/architecture material and retain real outcomes for cumulative acceptance and professor reporting.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved but do not block session concurrency work.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Shared bounded network helper, OTP request/verify and profile CSRF budgets, generation-aware refresh ownership, truthful unknown-auth peer invalidation; no schema/dependency change. |
| Delivered documentation/diagrams | docs/architecture/p1-011-session-coordination.md (race matrix/activity), docs/setup/p1-011.md, actual docs/api/phase-1-openapi.json; reviews and VS-04 retro in evidence directory. |
| Real application/report screenshots | Actual TLS account, HTTP restored Coach and signed-out responsive images under docs/verification/p1-011/screenshots; two explicitly visually inspected; final report remains later work. |
| Automated test results and runner counts | 407 backend / 87 overlapping host / 46 unit; final 9 TLS + 9 HTTP Chromium / 2 Firefox-WebKit; all passed. Historical reds and incorrect-selector failure retained. |
| Security/configuration/concurrency verification | Full PostgreSQL includes independent-connection ordered refresh/logout/write races, immutable revocation, missing/unavailable authority; actual peer/stale-response/browser storage/CSRF/cookie checks; 88 runtime Python matches, operator store isolated. |
| Manual/browser/demo/document inspection | Actual TLS account and HTTP360px signed-out screenshots visually inspected. Fresh independent Spec/Standards source reviews0findings; no independent test execution or exhaustive schedule claim. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | docs/verification/p1-011/README.md, setup/p1-011.md and JSON/XML/runner records, 2026-11-22/23 UTC; guarded test_fcp_identity and preserved HTTP8084/private-CA TLS8085 synthetic profiles. Final hashes and external verified checkpoint accompany closure. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Executed concurrency/browser coverage is finite; reviews.md identifies the unscheduled old-finalizer/new-pending-refresh permutation. Source ownership was reviewed. No exhaustive interleaving claim.
- No whole acceptance set may be marked passed solely because one race permutation succeeds.

- Historical publication was not implementation evidence. Actual scoped implementation and verification are now recorded above; cumulative44-set academic acceptance and014..019 remain incomplete.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Execution used the owner's explicit003..019authorization; no Git/publication/deployment or destructive operation was performed.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-23 local: started after010completion and verified external checkpoint1717entries/650sourcefiles.010actual406backend/87host/46unit plusrealTLS/browser/race/review corrections retained. ApprovedexistingPostgreSQL Session-before-User locks, Q27-A, generation/sessionbinding and nonsecretBroadcastChannel apply. Reuse010refresh/logout/mutation/reversedproof API tests; add onlymissing observable failure/late-response/peer cases. Knownremaining boundedness gap: OTPrequest and verification fetches can holdpendingforever;011willaddrealbrowserfaultreds beforefixing. No Git/datareset/deploymentauthorization. EXT01/02unresolved.

2026-11-23 UTC/local closure: completion criteria satisfied within scope; full407backend/87host/46unit and final20browser checks passed, fresh independent Spec/Standards0 actionable findings. Original13app/probe processes restored, extraTLS4stopped, all5HTTPorigins200/no-store after app-only development restart and retained cold-readiness failures. Known-private fixture scan14values/70textartifacts0matches (limited scope, no OCR). VS-04checkpoint/risks/retro in README; next014. EXT01/02and Phase1academic delivery remain unresolved/incomplete.


2026-11-23 CP1-01 v0.1 scope-amendment record: Cross-tab generation/race/failure behavior unchanged; new demo-code state must not persist or survive inappropriate navigation/expiry. Rerun affected browser/race checks. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

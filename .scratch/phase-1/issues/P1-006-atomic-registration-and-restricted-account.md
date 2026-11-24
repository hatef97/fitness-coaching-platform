# P1-006: Verify registration and create one restricted public account

**ID:** P1-006
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-02
**Implementation status:** complete
**Blocked by:** [P1-005: Add login OTP requests and verify delivery and abuse safeguards](P1-005-login-otp-requests-and-abuse-safeguards.md)
**Active blocker:** None. D18 approved, implemented and verified; no unresolved Critical/High.
**Recommended execution position:** 6 of 19
**Execution authorization:** Owner authorized P1-003 through P1-019 on 2026-11-22; no Git/publication/deployment authorization.
**Implementation evidence:** Atomic registration/profile/session, approved D18 previous-browser-session replacement, live DB/JWT authorization and real Persian restricted account. See docs/verification/p1-006/d18.md.
**Execution evidence:** Final245 PostgreSQL/container passed;42 overlapping host;4targeted+20broader Chromium;6frontend units;type/build/OpenAPI passed. Independent Spec0; Standards1Medium reporter disclosure fixed/retested. Original High resolved with red/green evidence.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Complete the registration-verification-to-restricted-account path for both public roles. Atomically create the User, matching profile and server-tracked public session after valid OTP consumption, then show real own-account information on the protected completion state.

## Exclusions

No overwrite or login of an existing User, role replacement at verification, normal incomplete-profile dashboard, later-phase fields or token persistence. Full name/dashboard interaction is P1-007, reload refresh is P1-009 and logout is P1-010.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Lock/recheck the bound challenge and eligibility, commit failed-attempt counters correctly, use database uniqueness/savepoints and atomically create matching profiles/session. Issue the approved five-minute access JWT and protected non-rotating refresh credential for a 24-hour absolute session; validate PostgreSQL session/User state on every authenticated request.

## Frontend and operator responsibilities

Connect the real verification form with Persian/Arabic decimal normalization and leading-zero-safe input, hold access only in memory, rotate/reacquire CSRF material and navigate to dedicated completion. Show actual own-account status and deny ordinary dashboard access.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-01](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-01](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-03](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-03](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-04](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-04](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-05](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-05](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-06](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-06](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-07](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-07](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-11](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-11](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-13](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-13](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-15](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-15](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-16](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-16](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-20](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-20](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-29](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-29](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-30](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-30](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Start with a real browser verification test for each role and a PostgreSQL atomicity test; implement one observable failing case at a time.
- [x] Add only required profile/public-session migrations and central atomic account-creation interfaces; keep role/profile invariants and email uniqueness authoritative.
- [x] Verify challenge purpose/context, eligibility, role binding, code, expiry, terminal state and maximum five failed attempts; commit failed counters rather than rolling them back with the error.
- [x] Within one transaction consume the valid challenge and create exactly one User, its matching public profile and first session; handle uniqueness races inside a savepoint without touching the winning account.
- [x] Issue/validate the approved JWT claims and live PostgreSQL session, store only the refresh digest, set its HttpOnly cookie and expose only the permitted authentication/account representation.
- [x] Connect verification and restricted own-account/completion UI; allow only explicitly permitted own-profile/session operations and narrowly scoped security bootstrap as they are delivered, never a blanket auth-route exception.
- [x] Test rollback, concurrent verification, existing-account preservation, privilege/read-only-field attacks and fail-closed session errors; update migrations, OpenAPI and diagrams.

## Observable completion conditions

- [x] Successful verification for each role creates one consistent User/profile/session, consumes the OTP and reaches the real incomplete-account state.
- [x] Failures/races leave no duplicate, orphan, partial creation or unauthorized existing-account sign-in; failed-attempt counters persist.
- [x] Access tokens require valid claims and an active verifiable PostgreSQL session, remain memory-only and reveal no refresh credential in JSON.
- [x] Own-account/bootstrap access does not expose others or bypass completion; new Coaches remain unverified and Administrator/public separation holds.

## Testing and reproducible verification

- Use browser/API integration with actual Mailpit delivery and PostgreSQL state for both role journeys and wrong/expired/consumed/wrong-purpose/wrong-context code cases.
- Run transaction-enabled synchronized verification and cross-challenge email-race tests, plus injected profile/session creation failures and existing-account snapshots across categories.
- Inspect real JWT/cookie/API representations and browser storage; test claim/session failure denial, original-role tampering and narrow bootstrap versus dashboard/other-account access.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Update registration/session issue contracts, actual profile/session migrations and physical ERD, atomicity/security decisions and registration activity/use-case diagrams.
- Record safe real verification evidence and the current completion boundary; do not mark whole scenario sets passed where later login/refresh/logout behavior is not yet delivered.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 remains unresolved: these incremental business/security-support tables do not settle the university count. EXT-02 remains unresolved and supplies no implementation deadline.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Accounts profiles/services/migration0004 and public_auth verification/session/JWT/migration0002, real Persian verification/restricted account and approved D18 atomic replacement; no unresolved Critical/High. |
| Delivered documentation/diagrams | Architecture/activity, physical ERD from real schema, generated OpenAPI, setup and approved/implemented D18 decision; docs/verification/p1-006/README.md. |
| Real application/report screenshots | Not implemented |
| Automated test results and runner counts | Final245 PostgreSQL/container passed;42 overlapping host;4targeted and20broader Chromium;6frontend unit;type/build/OpenAPI passed. Historical failures retained. See docs/verification/p1-006/d18.md. |
| Security/configuration/concurrency verification | Atomic rollback/races, live-session/JWT denial and schema privilege probe passed. High browser replacement regression now passes after D18; prior credential rejection, independent sessions, failed OTP and shared-row ordering pass; no acceptance waiver. |
| Manual/browser/demo/document inspection | Automated real Chromium both-role and replacement/stale-account flows passed. Historical old-session replay failure retained. Source/document and initial registration-page inspection performed; no complete professor demo or new P1-006 screenshot package claimed. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | 2026-11-22; local development, guarded test_fcp_identity/test_fcp_migrations; command JSON/XML/browser JSON, external development backup and source manifests under docs/verification/p1-006/. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Profile editing/dashboard completion, session restoration and logout remain explicit dependent Phase 1 tickets, not omitted requirements.
- No verification, application compatibility or acceptance result is present at publication.

- Implementation and all application/manual verification remain unstarted at publication. Relevant prerequisites/build/MFA feasibility checks must actually execute before they can satisfy a gate.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

2026-11-22 — Blocked after independent review and actual browser proof: the
approved refresh-cookie Path excludes verification URLs, leaving the previous
session authorized when a new cookie replaces it. D18's concrete proposed
route amendment awaits owner approval. Three Medium/P2 findings fixed and
retested; no High waiver. Work, raw results, reviews, backup and continuation
are linked from docs/verification/p1-006/README.md. Historical publication
statements below describe publication time only. P1-007 has not started.

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-22 ? Started after P1-005 actual scoped verification/review/documentation completed. Test-first at the already approved browser/API/PostgreSQL seams.

2026-11-22 - Owner approved D18: move only verification POST routes under the existing session cookie path; preserve cookie security, atomic prior-session revocation, independent sessions, failed-OTP isolation, Q27-A and all44 mappings. Implementation resumed; no passing D18 result claimed yet.

2026-11-22 - Completed within scope after approved D18. Original High and all confirmed in-scope review findings resolved with actual evidence. Final counts and remaining future-ticket/availability limits: docs/verification/p1-006/d18.md. VS-02 still requires007. Phase1 incomplete; EXT-01/EXT-02 unresolved. No data destruction or Git/deployment. Earlier blocked/publication records above are historical.


2026-11-23 CP1-01 v0.1 scope-amendment record: Phone-based atomic account/profile/session creation must retain D18 routes/cookie scope/current-session replacement/race safeguards. New evidence required; no security-contract weakening approved. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

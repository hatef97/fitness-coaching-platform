# P1-009: Restore memory-only authentication after reload

**ID:** P1-009
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-03
**Implementation status:** complete
**Blocked by:** [P1-008: Sign in as an existing public user](P1-008-returning-user-otp-login.md)
**Recommended execution position:** 11 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** [Actual implementation/review/verification](../../../docs/verification/p1-009/README.md)
**Execution evidence:** 387 backend/PostgreSQL, 16 overlapping focused, 87 overlapping host, 46 frontend unit; 11 production Chromium (1 TLS-only skip), 12 Firefox/WebKit, 1 separate TLS and 2 returning public/Admin browser passed; type/build/OpenAPI passed.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Restore public authentication after a reload using CSRF-protected cookie refresh, a memory-only access token and real current-account retrieval within the fixed session lifetime.

## Exclusions

No refresh rotation/reuse detection, localStorage/sessionStorage/IndexedDB tokens, private SSR/BFF, sliding extension or claim of OAuth public-client conformance.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Implement refresh against the locked active PostgreSQL session/User, issue only bounded access capability and retain the same opaque credential/digest without sliding expiry. Apply approved cookies, CSRF rotation/error contracts and no-cache behavior.

## Frontend and operator responsibilities

Implement bootstrapping/anonymous/incomplete/complete/unavailable states, masked CSRF memory, single-flight refresh and one bounded expired-access retry. Clear private state when restoration is invalid; derive role/completion from Django.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-11](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-11](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-12](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-12](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-13](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-13](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-15](../../../docs/specifications/phase-1-specification.md#profiles-onboarding-and-dashboards) | [P1-AC-15](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-30](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-30](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-02](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-32](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write the real reload-restoration test first, followed by controlled access/session expiry and invalid-refresh cases.
- [x] Add cookie-only refresh validation/locking with protected server digest, five-minute access cap and 24-hour absolute session expiry.
- [x] Implement the frontend CSRF-bootstrap/refresh/current-account sequence and bounded retry/error handling without serializing tokens into persistent storage or server-rendered props.
- [x] Handle CSRF secret rotation with permitted reacquisition, without blindly replaying unrelated mutations.
- [x] Inspect cookies/cache/storage and reject invalid, expired, revoked or unverifiable state; document the non-rotating credential trade-off.

## Observable completion conditions

- [x] Reload restores the same valid account through real CSRF/refresh/me requests without a new OTP.
- [x] Refresh neither rotates the credential nor extends absolute expiry; it never revives a revoked/missing session.
- [x] Browser/API integration demonstrates memory-only access, cookie-only refresh, correct scopes/attributes and effective CSRF/no-cache controls.
- [x] Failures produce the approved unavailable/sign-in/completion state without refresh loops, fabricated account data or unauthorized content.

## Testing and reproducible verification

- Run real shared-origin browser/API/PostgreSQL tests for reload after profile changes, token claims/expiry, fixed session expiry, inactive User and invalid/revoked refresh.
- Inspect browser persistent stores, JSON responses and cookie scope/flags in local and isolated TLS profiles; verify CSRF rejection and legitimate flows.
- Exercise single-flight and bounded retry/error transitions with controlled time/failures; full cross-tab/logout race coverage is P1-011.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Document refresh/API/error/cookie contracts, frontend state and session restoration/expiry verification instructions.
- Explain copied-credential reuse risk, lack of automatic theft detection/OAuth compliance claims and required reassessment before public production involving sensitive later-phase data.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved and are not technical session-restoration blockers.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Locked cookie refresh and bounded memory-only client restoration; final source manifest in docs/verification/p1-009/ |
| Delivered documentation/diagrams | Setup, architecture/activity/use-case contribution, OpenAPI, checklist/progress; see verification README |
| Real application/report screenshots | Actual Chromium/WebKit/TLS images; provenance and limits in verification README. Final professor report remains later work |
| Automated test results and runner counts | 387 backend;87 host;46 unit;11 production Chromium plus1 intentional TLS skip;12 Firefox/WebKit;1 separate TLS;2 returning public/Admin; raw JSON/XML retained |
| Security/configuration/concurrency verification | 16 focused PostgreSQL overlap; real TLS Secure/narrow cookie/CSRF; single-flight/expiry/stale response; Spec0confirmed, Standards0hard/1optional corrected |
| Manual/browser/demo/document inspection | Actual responsive screens captured,360Coach image visually inspected; generated OpenAPI validated; no full professor demo claim |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | docs/setup/p1-009.md and docs/verification/p1-009/: command/timestamp/environment JSON, isolated test_fcp_identity and fcp_tls_tests, runtime88Python match and image IDs, final source/checkpoint records |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Q27 Option A is approved, not an open choice. Its deliberate lack of rotation/reuse detection must remain explicit.
- Cross-tab identity changes and final race verification are P1-011; no result exists yet.

- The publication-time unstarted state below is historical. Scoped implementation/verification is complete; cumulative academic acceptance remains pending.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-23local: implementation started under standing owner authorization.008prerequisite complete with370backend,20focused,productionbrowser/runtime evidence; allprocessesrestored. ApprovednonrotatingQ27-A/CSRF/sessionlock/currenteligibility/absoluteexpiry apply. Read existing approvedseams; no new seamapprovalneeded. No Git/datareset.

2026-11-23 local FINAL: P1-009 and VS-03 complete within approved scope. Actual387full PostgreSQL/backend,16overlappingfocused,87host,46unit;11productionChromium with1intentionalTLS-onlyskip,12Firefox/WebKit,1separateTLS and2public/Adminreturning tests passed;type/build/host+runtimeOpenAPI validated. Independent Spec0confirmed; Standards0hard/1optional timeout duplication corrected and reverified. Held-refresh/peer replacement and originalD18held-own-account pass; full logout/PATCH/cross-tab matrix remains010/011. No new migration/dependency/security-contract change. RealTLS uses private localCA with explicitly test-only certificate-verification exception; no deployment/publicCA claim. Resource-related failures retained. All13existing app/probe processes restored and all5origins200/no-store in restored-origins-final.json. Extra localTLSapps stopped after verification with data preserved. No Git mutation/datareset. Next010 is authorized. EXT-01/02 and academic44-set release gates remain unresolved/incomplete.


2026-11-23 CP1-01 v0.1 scope-amendment record: Memory-only tokens and cookie restoration remain approved; updated account types and phone/demo eligibility need renewed regression evidence. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

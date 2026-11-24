# P1-010: Log out and immediately revoke the current session

**ID:** P1-010
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-04
**Implementation status:** complete
**Blocked by:** [P1-009: Restore memory-only authentication after reload](P1-009-memory-only-session-restoration.md)
**Recommended execution position:** 12 of 19
**Execution authorization:** Owner authorized implementation of P1-003 through P1-019 on 2026-11-22, without routine inter-ticket approval. Actual prerequisites still apply. Git/publication/deployment operations remain unauthorized.
**Implementation evidence:** [Actual implementation/review/evidence](../../../docs/verification/p1-010/README.md)
**Execution evidence:** 406 backend/PostgreSQL,19 overlapping focused,19 overlapping selected JWT cases(33deselected),87 host,46 unit; finalTLS9passed/2failed then affected2passed;2Firefox/WebKit,2restorationChromium,1Administrator;type/build/OpenAPI passed. All3unique Medium review findings corrected/red-green verified.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Deliver successful current-session logout from the real public UI through atomic backend revocation, cookie deletion, memory clearing and sign-in navigation, while preserving independent sessions.

## Exclusions

No logout-all-devices feature, client-supplied session-UUID authority or retroactive cancellation promise for previously authorized operations.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Validate current refresh proof or current Bearer session plus CSRF, reject conflicting valid session proofs, lock/revoke the identified session before responding and prevent any subsequent authorization/refresh from that session.

## Frontend and operator responsibilities

Connect logout controls and signing-out/error states, clear private memory on sign-out, and claim server success only after confirmation. Use the authentication-generation guard against late state restoration.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-12](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-12](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-13](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-13](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-14](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-14](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-30](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-30](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-02](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-32](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write logout followed by unexpired access/refresh replay tests first, retaining credentials only in isolated test memory.
- [x] Implement approved proof resolution, session locking/revocation and matching-attribute refresh-cookie removal with idempotent already-ended behavior.
- [x] Connect the frontend controls and clear account/access state; prevent a late response from reporting an authenticated state after successful logout.
- [x] Test invalid/conflicting proofs, CSRF failure, unavailable revocation and independent sessions.
- [x] Document actual logout/error semantics and retain safe API/browser evidence.

## Observable completion conditions

- [x] Confirmed logout commits revocation and subsequent access/refresh/restoration for that session fails even before JWT expiry.
- [x] The correct cookie is removed, private frontend state is cleared and navigation returns to sign-in.
- [x] A separate session stays active and conflicting proofs cannot revoke an unrelated session.
- [x] A failed revocation request is not presented as successful server logout; revoked state never reactivates.

## Testing and reproducible verification

- Use real browser/API/PostgreSQL tests for successful logout, old-token replay, cookie deletion, reload restoration failure and independent contexts.
- Reject missing/invalid CSRF and conflicting valid proofs; exercise idempotent ended-session behavior and storage failure safely.
- Verify the frontend generation/error guard through observable behavior, without asserting cancellation of already-authorized reads.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Update logout/OpenAPI, current-session revocation, cookie/error and demonstration instructions.
- Retain real safe replay/negative-test evidence and clarify the distinction between local state clearing and confirmed server revocation.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved academic matters and do not block current-session logout.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Locked current-session revocation, strict/conflicting proof controls, exact cookie deletion, signing-out UI and account/session-bound retries; final source manifest |
| Delivered documentation/diagrams | docs/setup/p1-010.md; architecture/activity/use-case contribution; actual OpenAPI; scoped checklist/progress and review/retro record |
| Real application/report screenshots | Actual TLSChromium signed-out/unconfirmed-private-hidden screens, separateFirefox/WebKit andAdmin/restoration screenshots; final report remains later work |
| Automated test results and runner counts | 406full;19focused/19selectedJWT(overlap,33deselected);87host;46unit;finalTLS9pass2fail then2affectedpass;2cross-browser/2restoration/1Admin; rawJSON/XML retained |
| Security/configuration/concurrency verification | Actual HTTP refresh/logout and mutation/logout commit orders; reversed-proof lock order; CSRF/TLS/isolation/stale response/retry bounds;3unique Medium findings reproduced and fixed |
| Manual/browser/demo/document inspection | 360PersianRTL signed-out and hidden-private failure screens visually inspected; actual schema validated; no formal professor demo acceptance claimed |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | docs/verification/p1-010/README.md and JSON records; test_fcp_identity isolatedDB, localHTTP8084/TLS8085;88runtimePython match0mismatch; image IDs/final manifest/backup |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- The synchronized refresh/logout/mutation ordering and peer-tab matrix are completed in P1-011.
- No prior token or test secret may be included in ordinary logs or professor evidence.

- The publication-time unstarted state below is historical. Scoped implementation/verification is complete; cumulative acceptance and the full P1-011 matrix remain pending.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-23 local: started under standing owner authorization after009/VS-03 completion.009 actual387backend/87host/46unit/11productionChromium/12Firefox-WebKit/1TLS/2returningbrowser, type/build/OpenAPI/reviews and external verified backup recorded. Approved logoutproof/conflict/CSRF/revocation/generation semantics apply; no new requirements, Git, datareset or deployment.

2026-11-23 local FINAL: P1-010 complete within scope. Actual406fullbackend/PostgreSQL,19focused+19selectedJWT(overlap/33deselected),87host,46unit; final11TLS cases9pass2fail(testclientsmissingHTTPSOrigin),affected2passaftercorrectOriginwithCSRFunchanged;2Firefox/WebKitlogout,2postbindingrestoration,1Adminreturning passed. Type/build/host+runtimeOpenAPI passed.3unique Medium source findings(accountretrybinding,unboundedlockwait,sameaccount/sessionisolation) independently identified, actualred/greenfixed; finalfocusedsource recheck clear.1optional matching-cookie-attribute duplication judgement retained, notdefect. Exact account+sessionbinding UUIDs only; noJWT/profilepersisted;explicitpubliccookiecleanupdistinct. No newmigration/dependency. Devdaily100requestlimit preserved; noreset. All13stoppedoriginalapps/probes restored;localTLSapps stopped/dataretained; first8080timeout correctedbyapp-onlybackend/gatewayrestart;finalall5origins200/no-store in restored-origins-retry.json. No Git/publication/deployment/datareset. Next011authorized;VS-04stillrequires011;Phase1/44setacademicgatesincomplete;EXT01/02unresolved.


2026-11-23 CP1-01 v0.1 scope-amendment record: Current-session logout/revocation/CSRF/session isolation unchanged; rerun affected phone-candidate flows after amendment implementation. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

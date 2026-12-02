# P2-016: Active drafts and version-scoped consent

**What to build:** Let Athlete edit active sections privately and deliberately share only current replacements.

**ID:** P2-016
**Publication:** owner-approved breakdown, published locally2026-11-26.
**Execution authorization:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority.
**Implementation evidence:** Started after reviewed P2-015 commit145f21df8e94dbc591ad6b4519ef8b9bbdef7ff5. Completed at active text-assessment/consent seam; private encrypted partial drafts, latest explicitly shared replacement, sensitive withdrawal without closure, declared-age guards, current non-medical export and real RTL forms. P2-013 prerequisite verified; no new model/migration/dependency/runtime/storage choice.
**Verification evidence:** [Actual evidence](../../../docs/verification/p2-016/README.md):258serialized affected backend passes;1additional nutrition integration pass;15real shared-origin browser passes;89frontend units/typecheck/Linux production build. Suites overlap; all98final acceptance sets remain unverified.

**CP2-01 v0.2 contract:** approved in principle with owner conditions; synchronized for final review, not implementation. [Exact conditions](../../../docs/specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../../../docs/adr/0009-cp2-01-academic-operational-boundaries.md). Every new file request reauthorizes; already-authorized response may finish. Restore application+ALL-Mock checkpoint together, discard later synthetic activity; CURRENT privacy manifest must have verified integrity/environment/checkpoint and established current deletion/consent-revocation state, otherwise private access stays disabled.30day retention/7day expiry remain.

## Authority and common completion requirements

[Approved source entry](../breakdown-proposal.md#16-p2-016--active-drafts-and-version-scoped-consent); [published index and dependency graph](../README.md); [complete ownership map](../coverage.md); [durable progress](../../../docs/implementation/phase-2-progress.md). Root README is the sole current-status authority. AI-generated ticket text was approved by the owner as part of the complete breakdown; no uninvoked triage skill is claimed.


Read [approved specification](../../../docs/specifications/phase-2-specification.md), [acceptance contract](../../../docs/specifications/phase-2-acceptance-checklist.md), [technical plan TP1–TP17](../../../docs/specifications/phase-2-technical-plan.md), [physical design](../../../docs/database/phase-2-proposed-schema.md), [API contract](../../../docs/api/phase-2-proposed-contract.md), [requirements reconciliation](../../../docs/requirements/phase-2-reconciliation.md), [glossary](../../../GLOSSARY.md), [workflow](../../../docs/agents/development-workflow.md) and [coverage ownership](../coverage.md). Source IDs/ACs below are contributions, not passed criteria. Coverage supplies exact original source/decision tags and primary/final verification ownership.

Approved ADR sources: [0001](../../../docs/adr/0001-engagement-commercial-boundary.md), [0002](../../../docs/adr/0002-request-commercial-terms-snapshot.md), [0003](../../../docs/adr/0003-closed-engagement-financial-obligations.md), [0004](../../../docs/adr/0004-assessment-access-and-deletion-boundary.md), [0005](../../../docs/adr/0005-phase-2-transaction-gate.md), [0006](../../../docs/adr/0006-mock-provider-and-transfer-ledger.md), [0007](../../../docs/adr/0007-private-file-access-gateway.md), [0008](../../../docs/adr/0008-privacy-journal-and-encrypted-assessments.md). Preserve the delivered Phase1 contract/amendments linked by root README and its retrospective, rather than treating old email/demo wording as current policy.

Initial publication metadata: Category enhancement; original implementation not-started and no completed ticket. Current status/evidence fields above and below govern; no CP2-01 acceptance has passed. Canonical triage is ready-for-agent except human judgment P2-026/P2-028 ready-for-human. Triage is not execution permission and does not waive predecessors. Technical foundations are genuinely verifiable prerequisites; feature tickets integrate applicable schema/service/API/UI/tests. No speculative wide refactor is identified; preserve existing auth rather than preemptively redesign it.

For every applicable ticket:
- Backend current session/role/ownership/state/eligibility/deadline/consent/content version/deletion guards, CSRF and IDOR negatives ship with the capability, not as final hardening.
- Use existing RTL design/auth/navigation; real backend data, loading/empty/error/validation/denial/pending states, safe generation/cross-tab/async/Blob cleanup. No token persistence or fabricated future functionality.
- Define meaningful red/green behavior checks at approved seams, implement a narrow complete path, run affected regression/build/type checks, independent Standards+Spec review, fix confirmed in-scope findings, rerun affected checks. Real PG/Redis where applicable, real MinIO and real shared-origin browser/operational proof cannot be replaced by mocks.
- Record source/environment/command/date/outcome/output, failures/skips/limits and safe screenshots where relevant; update ticket and durable progress only after actual completion. Never sum overlapping suites into false acceptance.
- Incrementally update affected SRS/API/actual schema/migration/ERD/architecture/demo/report contributions and evidence; future delivery tickets consolidate rather than invent them at the end.
- CP2-01 v0.2.1 is finally approved and eligible implementation is resumed under the consolidated authorization. Separate release/Git boundaries remain. Do not modify installed skills, run destructive live operations or weaken approved boundaries. Escalate only material unapproved product/architecture/security changes, destructive operations or genuine external blockers. Routine implementation/test/review corrections are autonomous once authorized.

## Confirmed upload clarification

The owner explicitly confirmed2026-11-26 that previous “authentication before unauthorized upload spooling” wording **does not change TP8/TP13**. Strictly bounded pre-Django-auth request-body spooling in tmpfs is permitted; strict per-request/aggregate resources, concurrency and timeouts are required. Existing authentication, applicable CSRF, ownership, engagement state and consent must precede protected processing/MinIO writes. Reject/failure/interruption cleanup and unauthorized/resource-exhaustion regressions belong to P2-004/P2-017. No unresolved boundary decision remains.


## Ticket-specific scope, dependencies and acceptance

**Blocked by:** P2-013.

**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S04
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** complete
**Dependency eligibility:** Actual predecessor outcomes remain required under resumed implementation authority. Storage-dependent work additionally requires separate storage qualification/adoption; triage is not proof of prerequisite completion.

**Scope and integration:** Implement active private drafts, explicitly shared replacements, version-scoped consent and withdrawal using normal transactional state/access epochs and simple encryption. No journal or per-chunk authorization machinery.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** CP2-01 v0.2/ADR0009 supersede affected mechanisms; all original IDs/product sources remain traceable.  TP5,TP7,TP10–TP12; ADR0004/0005/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-033, P2-FR-035, P2-FR-038, P2-FR-039, P2-FR-041; corresponding ACs: P2-AC-033, P2-AC-035, P2-AC-038, P2-AC-039, P2-AC-041. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-010/P2-AC-010, P2-FR-033/P2-AC-033, P2-FR-034/P2-AC-034, P2-FR-035/P2-AC-035, P2-FR-036/P2-AC-036, P2-FR-037/P2-AC-037, P2-FR-038/P2-AC-038, P2-FR-039/P2-AC-039, P2-FR-040/P2-AC-040, P2-FR-041/P2-AC-041, P2-FR-042/P2-AC-042, P2-FR-060/P2-AC-060, P2-FR-064/P2-AC-064, P2-FR-072/P2-AC-072, P2-FR-074/P2-AC-074, P2-NFR-001/P2-AC-075, P2-NFR-002/P2-AC-076, P2-NFR-005/P2-AC-079, P2-NFR-007/P2-AC-081, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 15, 16, 17, 30, 38, 39, 44, 45, 46, 47, 48, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [x] Only latest explicitly shared content is visible; drafts/superseded medical content and cross-account/Coach references deny. Optional sensitive withdrawal keeps service; essential withdrawal closes/refunds.
- [x] Current deletion/consent-revocation metadata is exportable for operator restore without medical bodies. New protected reads always use current guards.
- [x] Applicable preserved role/ownership/state/consent/CSRF/deadline checks, actual targeted verification, independent review/corrections, incremental documentation and durable status evidence satisfy the common completion contract. No final multi-ticket AC is marked passed prematurely.

**Verification:** Targeted tests at the actual changed application seam; ordinary role/ownership/IDOR/CSRF and relevant financial/concurrency/error/retry checks. Real isolated PG/Redis and separately qualified storage where required; new-request file access and operator-controlled matched-checkpoint/current-manifest restore cases as applicable. No vulnerability reproduction/exploit generation or specialized third-party research. Cumulative formal verification remains P2-023, with026/028 human gates.

**Completion evidence:** Actual implementation/tests/review and source identity linked above; Standards0hard/1optionalLow validator duplication corrected, SpecP1 exact-consent/display andP2 retained owner draft corrected, fresh focused0. Actual red/green proof and final reruns preserved, including invalid overlapping-test run and corrected test-order fixture. API/architecture/progress updated. Actual attachments/deletion-purge/restore remain017-022; whole ACs remain023. No eligible independent ticket after016;004 external qualification/adoption remains blocked. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

## Comments

- 2026-11-26: the owner formally approved all28 IDs/sizes/boundaries/direct dependencies/classifications/milestones and authorized individual local publication only. No merging/splitting, implementation, Git mutation or external issue creation authorized. This ticket remains not-started with no executed verification.

- 2026-11-26 CP2-01 v0.2: updated documentation under owner conditional in-principle approval. Final review and implementation resumption pending; no execution/acceptance/completion claimed. Unchanged ticket ID, filename, direct predecessors and execution classification; storage qualification approval is an additional explicit external condition within P2-004, not a new ticket or a completed human gate.

- 2026-11-26 final CP2-01 approval/resumption: C01-C07 and both C07 corrections approved; eligible implementation resumed. Existing historical comments remain scoped to their date/state. Storage qualification/adoption and mandatory026/028 gates remain separate.

- 2026-12-01 integration guidance from P2-008: Reuse P2-008 assessments.schemas.declared_age before the adult-participation decision for initial replacement/sharing. JSON Schema integer accepts integral JSON floats: 17.0 and 17e0 must normalize consistently to17 and invoke eligibility loss, never become ADULT_DECLARED merely because schema validation succeeded. Preserve original account/session behavior and use the P2-012 canonical closure/refund path.

- 2026-12-02: P2-016 completed with actual API/browser/financial/permission/concurrency/nutrition verification, independent review/corrections and no-op31table rehearsal. No final AC pass, storage adoption or release operation. P2-004 remains blocked;017and later dependency chain cannot proceed.

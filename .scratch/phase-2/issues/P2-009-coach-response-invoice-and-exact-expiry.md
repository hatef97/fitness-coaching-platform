# P2-009: Coach response, invoice and exact expiry

**What to build:** Let the associated Coach accept/reject and both parties see truthful awaiting-payment or terminal results.

**ID:** P2-009
**Publication:** owner-approved breakdown, published locally2026-11-26.
**Execution authorization:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority.
**Implementation evidence:** Complete Coach response/unpaid closure, frozen Invoice, exact expiry/worker/effective capacity and real RTL controls. [Checkpoint](../../../docs/verification/p2-009/README.md).
**Verification evidence:** [Actual complete index](../../../docs/verification/p2-009/README.md): corrected164 affected backend tests;27 final response/S02/OpenAPI tests;10 integrated browser tests plus2 delayed-read/withdrawal tests;89 frontend tests/typecheck/Linux build;26-table populated/no-op/runtime-privilege rehearsal; independent Standards/Spec and fresh UI/SQL rechecks cleared. Broad runner703 tests/0failures predates later affected corrections and has a separately recorded CLI timeout; not a final phase acceptance pass.

**CP2-01 v0.2 contract:** approved in principle with owner conditions; synchronized for final review, not implementation. [Exact conditions](../../../docs/specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../../../docs/adr/0009-cp2-01-academic-operational-boundaries.md). Every new file request reauthorizes; already-authorized response may finish. Restore application+ALL-Mock checkpoint together, discard later synthetic activity; CURRENT privacy manifest must have verified integrity/environment/checkpoint and established current deletion/consent-revocation state, otherwise private access stays disabled.30day retention/7day expiry remain.

## Authority and common completion requirements

[Approved source entry](../breakdown-proposal.md#9-p2-009--coach-response-invoice-and-exact-expiry); [published index and dependency graph](../README.md); [complete ownership map](../coverage.md); [durable progress](../../../docs/implementation/phase-2-progress.md). Root README is the sole current-status authority. AI-generated ticket text was approved by the owner as part of the complete breakdown; no uninvoked triage skill is claimed.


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

**Blocked by:** P2-008.

**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S02
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** complete
**Dependency eligibility:** P2-008 actually complete; P2-009 is now complete and enables P2-010. Actual predecessor outcomes remain required under resumed implementation authority. Storage-dependent work additionally requires separate storage qualification/adoption; triage is not proof of prerequisite completion.

**Scope and integration:** Add Invoice schema/frozen read projection; accept/reject/reason UI/API, accepted prepayment cancellation and effective72h/48h deadlines with worker/on-command materialization. Extend essential/eligibility closure to ACCEPTED with capacity release; no working checkout claim yet.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP3–TP5,TP7,TP9,TP11,TP12; ADR0002/0003/0005; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-011, P2-FR-013, P2-FR-014, P2-FR-015, P2-FR-017, P2-FR-018, P2-FR-020, P2-FR-025, P2-FR-027, P2-FR-028, P2-FR-043; corresponding ACs: P2-AC-011, P2-AC-013, P2-AC-014, P2-AC-015, P2-AC-017, P2-AC-018, P2-AC-020, P2-AC-025, P2-AC-027, P2-AC-028, P2-AC-043. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-011/P2-AC-011, P2-FR-013/P2-AC-013, P2-FR-014/P2-AC-014, P2-FR-015/P2-AC-015, P2-FR-017/P2-AC-017, P2-FR-018/P2-AC-018, P2-FR-020/P2-AC-020, P2-FR-023/P2-AC-023, P2-FR-024/P2-AC-024, P2-FR-025/P2-AC-025, P2-FR-027/P2-AC-027, P2-FR-028/P2-AC-028, P2-FR-029/P2-AC-029, P2-FR-043/P2-AC-043, P2-FR-044/P2-AC-044, P2-FR-072/P2-AC-072, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-006/P2-AC-080, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 11, 19, 20, 21, 22, 24, 25, 32, 33, 49, 50, 52, 65, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [x] Valid acceptance creates one invoice and slot/48h deadline; exact/after response cutoff denies despite delayed worker.
- [x] Cross-type finalslot contenders have one winner; capacity gates and reduction never oversubscribe.
- [x] Reasoned rejection, withdrawal, cancellation and both expirations close Coach initial access and apply correct slot delta exactly once.
- [x] S02 integration proves multiple coaches/types, renewal after matching closure, locked-time boundaries and frozen invoice price.
- [x] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** A/P/B/O M1 current transitions, independent connections, before/at/after and lock-wait deadlines, replay/capacity and invoice assertions. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** [Complete increment evidence](../../../docs/verification/p2-009/README.md), [independent reviews/corrections](../../../docs/verification/p2-009/independent-review.md), actual architecture/API increment docs, source manifest and durable progress. Ticket completion is not final Phase2 acceptance. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

## Comments

- 2026-11-26: the owner formally approved all28 IDs/sizes/boundaries/direct dependencies/classifications/milestones and authorized individual local publication only. No merging/splitting, implementation, Git mutation or external issue creation authorized. This ticket remains not-started with no executed verification.

- 2026-11-26 CP2-01 v0.2: updated documentation under owner conditional in-principle approval. Final review and implementation resumption pending; no execution/acceptance/completion claimed. Unchanged ticket ID, filename, direct predecessors and execution classification; storage qualification approval is an additional explicit external condition within P2-004, not a new ticket or a completed human gate.

- 2026-11-26 final CP2-01 approval/resumption: C01-C07 and both C07 corrections approved; eligible implementation resumed. Existing historical comments remain scoped to their date/state. Storage qualification/adoption and mandatory026/028 gates remain separate.

- 2026-12-01: local Docker runtime accepts metadata requests but cannot start new containers/processes, including no-mount/network-none Python noop and existing-container exec. Owned abandoned Created probes removed without volumes; retry still blocked. Owner Desktop recovery needed. Preserve current source; do not claim pending tests executed or start dependent tickets.

- 2026-12-01: owner-authorized Docker Desktop restart recovered new-container and existing-container exec paths. Acceptance/invoice integrity rerun2passed. Remaining response/deadline/UI/review work in progress; no completion or final AC pass.

- 2026-12-01 completion: Desktop restart was explicitly authorized and recovered process start. Completed response/invoice/expiry/worker/capacity/RTL integration and S02 checks. Corrected stale private UI, missing cancel confirmation, repeated expiry code and nested accepted-eligibility counter guard. Independent axes and focused rechecks cleared; actual targeted/browser/build/migration evidence linked above. All98 final Phase2 ACs remain unverified. Continue P2-010; storage004 remains separately blocked.

# P2-013: Real Mock checkout and guarded activation

**What to build:** Let the owning Athlete pay an invoice through Mock and see actual activation or pending/failure truth.

**ID:** P2-013
**Publication:** owner-approved breakdown, published locally2026-11-26.
**Execution authorization:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority.
**Implementation evidence:** [Reviewed real checkout](../../../docs/verification/p2-013/README.md): owner-only attempt/outcome/status/verify, current backend-authoritative Mock verification, atomic full hold/lifecycle-owned activation/duration, pending recovery and real Persian RTL payment controls. Baseline9861aff; no storage or program-delivery adoption.
**Verification evidence:** [Actual evidence](../../../docs/verification/p2-013/README.md):35checkout cases,228current affected backend passes,13current shared-origin browser passes,89frontend units/typecheck/Linux build,31-table populated upgrade and restricted runtime proof. Broad903pass/10host-boundary failures retained; correct host rerun13passes. [Independent review](../../../docs/verification/p2-013/independent-review.md): Spec0; Standards1Medium ownership correction verified. Suites overlap; all98final ACs remain unverified.

**CP2-01 v0.2 contract:** approved in principle with owner conditions; synchronized for final review, not implementation. [Exact conditions](../../../docs/specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../../../docs/adr/0009-cp2-01-academic-operational-boundaries.md). Every new file request reauthorizes; already-authorized response may finish. Restore application+ALL-Mock checkpoint together, discard later synthetic activity; CURRENT privacy manifest must have verified integrity/environment/checkpoint and established current deletion/consent-revocation state, otherwise private access stays disabled.30day retention/7day expiry remain.

## Authority and common completion requirements

[Approved source entry](../breakdown-proposal.md#13-p2-013--real-mock-checkout-and-guarded-activation); [published index and dependency graph](../README.md); [complete ownership map](../coverage.md); [durable progress](../../../docs/implementation/phase-2-progress.md). Root README is the sole current-status authority. AI-generated ticket text was approved by the owner as part of the complete breakdown; no uninvoked triage skill is claimed.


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

**Blocked by:** P2-012.

**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S03
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** complete
**Dependency eligibility:** P2-012 verified complete; eligible under resumed consolidated authorization. Storage-dependent work additionally requires separate storage qualification/adoption; triage is not proof of prerequisite completion.

**Scope and integration:** Implement attempt/outcome/verify/status API+UI through existing auth; backend queries independent provider, validates exact binding and activates only accepted eligible primary before48h. Core unknown/late/extra/refund safeguards are mandatory here; P2-014 expands verification/history, not delayed correctness.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP4–TP6,TP11,TP12; ADR0003/0005/0006; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-019, P2-FR-046, P2-FR-047, P2-NFR-009; corresponding ACs: P2-AC-019, P2-AC-046, P2-AC-047, P2-AC-083. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-011/P2-AC-011, P2-FR-019/P2-AC-019, P2-FR-027/P2-AC-027, P2-FR-035/P2-AC-035, P2-FR-043/P2-AC-043, P2-FR-044/P2-AC-044, P2-FR-045/P2-AC-045, P2-FR-046/P2-AC-046, P2-FR-047/P2-AC-047, P2-FR-048/P2-AC-048, P2-FR-049/P2-AC-049, P2-FR-050/P2-AC-050, P2-FR-071/P2-AC-071, P2-FR-072/P2-AC-072, P2-FR-074/P2-AC-074, P2-NFR-001/P2-AC-075, P2-NFR-002/P2-AC-076, P2-NFR-003/P2-AC-077, P2-NFR-004/P2-AC-078, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 3, 11, 25, 26, 27, 28, 29, 30, 33, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [x] Optional sensitive data never blocks checkout; valid confirmation holds exact money and starts full duration.
- [x] Forged identity/invoice/amount/currency/status, wrong account/role/session or CSRF cannot pay/activate.
- [x] Unknown blocks another attempt across reload; definitive failure retry requires current eligibility/deadline.
- [x] Before/exact/after48h and both cancel/pay orders preserve terminal permanence, full refund and capacity; no stale cross-tab/identity response restores old state.
- [x] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/A/P/B/O real shared-origin checkout/pending/failure, authoritative negatives, clock/order and existing memory-only session/navigation regression. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** [P2-013 actual evidence and source identity](../../../docs/verification/p2-013/README.md), independent review/correction, current affected verification, actual API/schema/architecture updates and durable progress satisfy this ticket scope. Final cumulative acceptance remains P2-023; no complete multi-ticket AC is inferred. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

## Comments

- 2026-11-26: the owner formally approved all28 IDs/sizes/boundaries/direct dependencies/classifications/milestones and authorized individual local publication only. No merging/splitting, implementation, Git mutation or external issue creation authorized. This ticket remains not-started with no executed verification.

- 2026-11-26 CP2-01 v0.2: updated documentation under owner conditional in-principle approval. Final review and implementation resumption pending; no execution/acceptance/completion claimed. Unchanged ticket ID, filename, direct predecessors and execution classification; storage qualification approval is an additional explicit external condition within P2-004, not a new ticket or a completed human gate.

- 2026-11-26 final CP2-01 approval/resumption: C01-C07 and both C07 corrections approved; eligible implementation resumed. Existing historical comments remain scoped to their date/state. Storage qualification/adoption and mandatory026/028 gates remain separate.

- 2026-12-02: P2-013 completed after actual targeted/current integration checks and independent review. Medium TP2 lifecycle ownership finding corrected without changing transaction/state behavior;228affected regressions and13real browser journeys passed. Exact failed broad host-boundary run preserved and corrected host13pass evidence linked. Next lowest eligibleP2-014; storage004still separately blocked.

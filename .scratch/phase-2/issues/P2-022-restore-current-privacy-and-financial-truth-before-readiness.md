# P2-022: Restore current privacy and financial truth before readiness

**Current storage authority: owner approved2026-12-02:** [ADR0010](../../../docs/adr/0010-proposed-silo-academic-storage.md) selects PGSTY SILO RELEASE.2026-11-12T00-00-00Z-distroless at the exact published multi-platform manifest digest sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. SILO is a MinIO-derived S3-compatible fork, NOT official MinIO. Academic qualification EXT-03 requires professor confirmation, not yet obtained. Keep minio==7.2.20, CP2-01v0.2.1/current authorization/encryption/30-day retention/effective-deletion-derived7-day expiry and all acceptance IDs/outcomes. Earlier evaluation-only/adoption-pending statements retain their historical scope and no longer block implementation. P2-024 must prove clean pinned installation or verified license-compliant offline installation before final delivery; no fresh pull/signature/attestation verification is inferred.

**What to build:** Restore older isolated data without resurrecting deleted/revoked content or rewinding provider truth.

**ID:** P2-022
**Publication:** owner-approved breakdown, published locally2026-11-26.
**Execution authorization:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority.
**Implementation evidence:** Completed2026-12-03 against021commit31780a708f258a04caf4b0fd2b3b301f39e8fef0. [Reviewed actual restoration/evidence](../../../docs/verification/p2-022/README.md), [operation and limits](../../../docs/setup/phase-2-restore-operations.md). No final acceptance passed.
**Verification evidence:** Current196backend/API/finance passes,6Windowshost passes,7PostgreSQL lifecycle/deadline/fault component cases, real funded5cause/10object restore with same-key payment retry, retainedOwner/currentprivacy/Mock consistency and final independent Standards0/Spec0. Earlier failed/intermediate records remain source-qualified. [Evidence](../../../docs/verification/p2-022/README.md); no final acceptance passed.

**CP2-01 contract:** C01-C06 approved as documented; two narrow C07 corrections v0.2.1 await final approval, not implementation. [Exact conditions](../../../docs/specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../../../docs/adr/0009-cp2-01-academic-operational-boundaries.md). Every new file request reauthorizes; already-authorized response may finish. Restore application+ALL-Mock checkpoint together, discard later synthetic activity; CURRENT privacy manifest must have verified integrity/environment/checkpoint and established current state covering engagement closure, participation eligibility loss, superseded shared versions, consent withdrawal and explicit deletion, otherwise private access stays disabled.30day retention/7day expiry remain.

## Authority and common completion requirements

[Approved source entry](../breakdown-proposal.md#22-p2-022--restore-current-privacy-and-financial-truth-before-readiness); [published index and dependency graph](../README.md); [complete ownership map](../coverage.md); [durable progress](../../../docs/implementation/phase-2-progress.md). Root README is the sole current-status authority. AI-generated ticket text was approved by the owner as part of the complete breakdown; no uninvoked triage skill is claimed.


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

**Blocked by:** P2-014, P2-021.

**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S05
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** complete
**Dependency eligibility:** Actual predecessor outcomes remain required under resumed implementation authority. Storage-dependent work additionally requires separate storage qualification/adoption; triage is not proof of prerequisite completion.

**Scope and integration:** Restore only to a NEW isolated synthetic target in maintenance from the already-approved matched application+ALL-Mock checkpoint. Require authenticated CURRENT operator privacy-manifest coverage of engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal and explicit deletion. Apply affected actor/resource/revision denials before private readiness; preserve C06 synthetic rollback limits,30day/7day policies and simple maintenance architecture.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** CP2-01 C07 corrections v0.2.1/ADR0009 supersede affected mechanisms; all original IDs/product sources remain traceable.  TP5,TP6,TP9,TP10,TP13,TP14; ADR0003/0006/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-067, P2-NFR-013; corresponding ACs: P2-AC-067, P2-AC-087. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-055/P2-AC-055, P2-FR-067/P2-AC-067, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-006/P2-AC-080, P2-NFR-008/P2-AC-082, P2-NFR-012/P2-AC-086, P2-NFR-013/P2-AC-087, P2-NFR-014/P2-AC-088, P2-NFR-016/P2-AC-090, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 61, 64, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [x] Application/Mock/object checkpoint mismatch refuses restore; matched restore is internally financially consistent and explicitly discards post-checkpoint synthetic activity. No production financial disaster recovery or later-event preservation claim.
- [x] Missing/invalid integrity, wrong source/target environment or checkpoint/digest, incomplete records, or current privacy state not established keeps PRIVATE ACCESS DISABLED. A correctly signed old manifest alone is insufficient.
- [x] For EACH of the five causes (engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal, explicit deletion), restore a checkpoint preceding the current outcome. Old AND fresh protected requests/links must not regain revoked actor/resource/version access; retained legitimate owner access follows Q14. If replacement shared content is absent from the old checkpoint, never fall back to its superseded predecessor.
- [x] Omit each required cause/scope or leave currentness/completeness unestablished, even with valid integrity: private access remains disabled. Apply complete verified current outcomes before private readiness; pending physical cleanup remains truthful,30day/7day policies and unrelated Phase1/Git/evidence artifacts remain intact. Reject expired backups using C07 effective-deletion deadlines; privacy metadata does not fabricate post-checkpoint financial history.
- [x] Applicable preserved role/ownership/state/consent/CSRF/deadline checks, actual targeted verification, independent review/corrections, incremental documentation and durable status evidence satisfy the common completion contract. No final multi-ticket AC is marked passed prematurely.

**Verification:** Targeted tests at the actual changed application seam; ordinary role/ownership/IDOR/CSRF and relevant financial/concurrency/error/retry checks. Real isolated PG/Redis and separately qualified storage where required; new-request file access and operator-controlled matched-checkpoint/current-manifest restore cases as applicable. No vulnerability reproduction/exploit generation or specialized third-party research. Cumulative formal verification remains P2-023, with026/028 human gates.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

## Comments

- 2026-11-26: the owner formally approved all28 IDs/sizes/boundaries/direct dependencies/classifications/milestones and authorized individual local publication only. No merging/splitting, implementation, Git mutation or external issue creation authorized. This ticket remains not-started with no executed verification.

- 2026-11-26 CP2-01 v0.2: updated documentation under owner conditional in-principle approval. Final review and implementation resumption pending; no execution/acceptance/completion claimed. Unchanged ticket ID, filename, direct predecessors and execution classification; storage qualification approval is an additional explicit external condition within P2-004, not a new ticket or a completed human gate.

- C07 v0.2.1: require every current private-access revocation cause and prevent older-checkpoint/superseded-version access resurrection. Documentation correction only; C01-C06, matched Mock rollback, ticket ID/dependencies/classification and all verification statuses are unchanged.

- 2026-11-26 final CP2-01 approval/resumption: C01-C07 and both C07 corrections approved; eligible implementation resumed. Existing historical comments remain scoped to their date/state. Storage qualification/adoption and mandatory026/028 gates remain separate.

- 2026-12-02: owner approved exact SILO adoption/manifest identity, retained MinIO SDK and authorized autonomous implementation through025. EXT-03 professor confirmation and clean-install/offline final delivery evidence remain explicit. No completed acceptance is inferred.

- 2026-12-03: P2-022 complete: actual current196backend/6host/7lifecycle component passes plus funded live-source five-cause restore, same-key financial retry and final independent Standards0/Spec0. All findings corrected; failed/intermediate receipts preserved. Next023; all98final ACs remain unverified.

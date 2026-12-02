# P2-017: Single-request encrypted uploads and owner controls

**Current storage authority: owner approved2026-12-02:** [ADR0010](../../../docs/adr/0010-proposed-silo-academic-storage.md) selects PGSTY SILO RELEASE.2026-11-12T00-00-00Z-distroless at the exact published multi-platform manifest digest sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. SILO is a MinIO-derived S3-compatible fork, NOT official MinIO. Academic qualification EXT-03 requires professor confirmation, not yet obtained. Keep minio==7.2.20, CP2-01v0.2.1/current authorization/encryption/30-day retention/effective-deletion-derived7-day expiry and all acceptance IDs/outcomes. Earlier evaluation-only/adoption-pending statements retain their historical scope and no longer block implementation. P2-024 must prove clean pinned installation or verified license-compliant offline installation before final delivery; no fresh pull/signature/attestation verification is inferred.

**What to build:** Single-request private uploads and owner controls.

**ID:** P2-017
**Publication:** owner-approved breakdown, published locally2026-11-26.
**Execution authorization:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage adoption approved in ADR0010; actual004 prerequisite is complete. Specialized investigation remains suspended. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority.
**Implementation evidence:** Started2026-12-02 after reviewed004 milestone4a96912a171df3a730ae4e5ab24a721b626e715f and completed016. Completed2026-12-03 at its owned seam; no final multi-ticket acceptance completion claimed.
**Verification evidence:** [Actual evidence](../../../docs/verification/p2-017/README.md):117final affected backend passes,89frontend units, typecheck/build and16integrated browser passes. Standards0/Spec2Medium corrected; focused independent recheck0. Failed attempts/limits remain indexed; no final AC passed.

**CP2-01 v0.2 contract:** approved in principle with owner conditions; synchronized for final review, not implementation. [Exact conditions](../../../docs/specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../../../docs/adr/0009-cp2-01-academic-operational-boundaries.md). Every new file request reauthorizes; already-authorized response may finish. Restore application+ALL-Mock checkpoint together, discard later synthetic activity; CURRENT privacy manifest must have verified integrity/environment/checkpoint and established current deletion/consent-revocation state, otherwise private access stays disabled.30day retention/7day expiry remain.

## Authority and common completion requirements

[Approved source entry](../breakdown-proposal.md#17-p2-017--validated-encrypted-uploads-and-owner-file-controls); [published index and dependency graph](../README.md); [complete ownership map](../coverage.md); [durable progress](../../../docs/implementation/phase-2-progress.md). Root README is the sole current-status authority. AI-generated ticket text was approved by the owner as part of the complete breakdown; no uninvoked triage skill is claimed.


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

**Blocked by:** P2-004, P2-016.

**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S04
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** complete
**Dependency eligibility:** Actual predecessor outcomes remain required under resumed implementation authority. Storage-dependent work additionally requires separate storage qualification/adoption; triage is not proof of prerequisite completion.

**Scope and integration:** Implement one authenticated multipart upload with bounded RAM spool, actual content validation/image EXIF normalization/safe PDF download, encrypted private storage, atomic actual-size/count budgets and minimal staged/pending IO metadata. No browser reservation/PUT/finalize protocol or generic fencing coordinator. Depends on qualified/adoption-approved P2-004 and P2-016.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** CP2-01 v0.2/ADR0009 supersede affected mechanisms; all original IDs/product sources remain traceable.  TP5,TP7–TP10,TP12,TP13; ADR0007/0008; review corrections; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-056, P2-FR-057, P2-FR-058, P2-FR-059, P2-FR-061, P2-FR-062; corresponding ACs: P2-AC-056, P2-AC-057, P2-AC-058, P2-AC-059, P2-AC-061, P2-AC-062. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-041/P2-AC-041, P2-FR-056/P2-AC-056, P2-FR-057/P2-AC-057, P2-FR-058/P2-AC-058, P2-FR-059/P2-AC-059, P2-FR-060/P2-AC-060, P2-FR-061/P2-AC-061, P2-FR-062/P2-AC-062, P2-FR-064/P2-AC-064, P2-FR-065/P2-AC-065, P2-FR-070/P2-AC-070, P2-FR-072/P2-AC-072, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-003/P2-AC-077, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-007/P2-AC-081, P2-NFR-008/P2-AC-082, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-NFR-012/P2-AC-086, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 40, 41, 42, 46, 48, 58, 59, 67, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [x] JPEG/PNG/PDF only; real qualified storage and processed-size limits10MiB/10 retained files/50MiB, including concurrent quota contenders, are verified.
- [x] No protected processing/storage before auth/CSRF/ownership/current state/consent. Failed or uncertain writes never publish success; pending cleanup retains quota until settlement and verified absence.
- [x] Owner controls integrate real frontend/backend; no public object URL and no completion while writer/controlled object versions remain uncertain.
- [x] Applicable preserved role/ownership/state/consent/CSRF/deadline checks, actual targeted verification, independent review/corrections, incremental documentation and durable status evidence satisfy the common completion contract. No final multi-ticket AC is marked passed prematurely.

**Verification:** Targeted tests at the actual changed application seam; ordinary role/ownership/IDOR/CSRF and relevant financial/concurrency/error/retry checks. Real isolated PG/Redis and separately qualified storage where required; new-request file access and operator-controlled matched-checkpoint/current-manifest restore cases as applicable. No vulnerability reproduction/exploit generation or specialized third-party research. Cumulative formal verification remains P2-023, with026/028 human gates.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. Actual implemented behavior, executed tests, independent review/corrections, schema/API/architecture updates and durable checkpoint are linked in the evidence index. Next018. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

## Comments

- 2026-11-26: the owner formally approved all28 IDs/sizes/boundaries/direct dependencies/classifications/milestones and authorized individual local publication only. No merging/splitting, implementation, Git mutation or external issue creation authorized. This ticket remains not-started with no executed verification.

- 2026-11-26 CP2-01 v0.2: updated documentation under owner conditional in-principle approval. Final review and implementation resumption pending; no execution/acceptance/completion claimed. Unchanged ticket ID, filename, direct predecessors and execution classification; storage qualification approval is an additional explicit external condition within P2-004, not a new ticket or a completed human gate.

- 2026-11-26 final CP2-01 approval/resumption: C01-C07 and both C07 corrections approved; eligible implementation resumed. Existing historical comments remain scoped to their date/state. Storage qualification/adoption and mandatory026/028 gates remain separate.

- 2026-12-02: owner approved exact SILO adoption/manifest identity, retained MinIO SDK and authorized autonomous implementation through025. EXT-03 professor confirmation and clean-install/offline final delivery evidence remain explicit. No completed acceptance is inferred.

- 2026-12-03: completed reviewed upload/owner-control increment. Actual117affected backend/89frontend/16browser passes, typecheck/build success; two Medium Spec findings corrected and independently rechecked. No final98-set acceptance or future018-022 capability inferred.

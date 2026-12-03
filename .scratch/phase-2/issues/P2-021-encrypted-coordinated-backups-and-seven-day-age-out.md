# P2-021: Encrypted coordinated backups and seven-day age-out

**Current storage authority: owner approved2026-12-02:** [ADR0010](../../../docs/adr/0010-proposed-silo-academic-storage.md) selects PGSTY SILO RELEASE.2026-11-12T00-00-00Z-distroless at the exact published multi-platform manifest digest sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. SILO is a MinIO-derived S3-compatible fork, NOT official MinIO. Academic qualification EXT-03 requires professor confirmation, not yet obtained. Keep minio==7.2.20, CP2-01v0.2.1/current authorization/encryption/30-day retention/effective-deletion-derived7-day expiry and all acceptance IDs/outcomes. Earlier evaluation-only/adoption-pending statements retain their historical scope and no longer block implementation. P2-024 must prove clean pinned installation or verified license-compliant offline installation before final delivery; no fresh pull/signature/attestation verification is inferred.

**What to build:** Create verified coordinated backups and age out only copies covered by deleted assessment policy.

**ID:** P2-021
**Publication:** owner-approved breakdown, published locally2026-11-26.
**Execution authorization:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority.
**Implementation evidence:** Completed2026-12-03 against reviewed020 milestone66dd545440322c48354f449e72e93a14927d7b9a; [actual operator/expiry/current-manifest evidence](../../../docs/verification/p2-021/README.md). No final acceptance passed.
**Verification evidence:**34current targeted and6Windows host passes;365broader affected passes before the qualified final small corrections; real matched32table/all-Mock/5object backup, actual scheduled physical expiry and independent review/corrections. [Evidence/limits](../../../docs/verification/p2-021/README.md); all98final acceptance sets remain unverified.

**CP2-01 contract:** C01-C06 approved as documented; two narrow C07 corrections v0.2.1 await final approval, not implementation. [Exact conditions](../../../docs/specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../../../docs/adr/0009-cp2-01-academic-operational-boundaries.md). Every new file request reauthorizes; already-authorized response may finish. Restore application+ALL-Mock checkpoint together, discard later synthetic activity; CURRENT privacy manifest must have verified integrity/environment/checkpoint and established current state covering engagement closure, participation eligibility loss, superseded shared versions, consent withdrawal and explicit deletion, otherwise private access stays disabled.30day retention/7day expiry remain.

## Authority and common completion requirements

[Approved source entry](../breakdown-proposal.md#21-p2-021--encrypted-coordinated-backups-and-seven-day-age-out); [published index and dependency graph](../README.md); [complete ownership map](../coverage.md); [durable progress](../../../docs/implementation/phase-2-progress.md). Root README is the sole current-status authority. AI-generated ticket text was approved by the owner as part of the complete breakdown; no uninvoked triage skill is claimed.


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

**Blocked by:** P2-020.

**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S05
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** complete
**Dependency eligibility:** Actual predecessor outcomes remain required under resumed implementation authority. Storage-dependent work additionally requires separate storage qualification/adoption; triage is not proof of prerequisite completion.

**Scope and integration:** Daily encrypted matched application+ALL-Mock backup; enforce existing Q14 expiry from EFFECTIVE DELETION, including backups created while physical deletion remains pending. Export the small CURRENT operator manifest with complete private-access revocation coverage and authenticated environment/checkpoint identity; no independent journal or enterprise recovery.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** CP2-01 C07 corrections v0.2.1/ADR0009 supersede affected mechanisms; all original IDs/product sources remain traceable.  TP7,TP10,TP13,TP14; ADR0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-066; corresponding ACs: P2-AC-066. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-066/P2-AC-066, P2-FR-067/P2-AC-067, P2-NFR-006/P2-AC-080, P2-NFR-008/P2-AC-082, P2-NFR-013/P2-AC-087, P2-NFR-016/P2-AC-090, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 60; original text and final verifier in coverage.

**Acceptance criteria:**

- [x] Backup quiesces relevant writes, verifies DB/Mock/object checkpoint and protected bundle contents, then records success. No mismatched backup or plaintext secret/data evidence.
- [x] Each recoverable bundle expires at the earliest of created_at+7days and effective_deletion_at+7days for ANY logically deleted content present or possibly present in DB/object/version/derivative contents, including pending/uncertain cleanup. Unknown timestamps/coverage never extend expiry. At/past the applicable deadline no such bundle is finalized as recoverable; exclusion is valid only when proved for BOTH DB export and all controlled object copies. Host scheduling verifies actual archive removal;30day retention and unrelated artifact exclusions remain.
- [x] While physical deletion is pending, create a backup at d+6days after effective logical deletion d; verify its deadline is d+7days, not creation+7days. Cover before/exact/after deadlines, delayed retention cleanup, multiple included deletion timestamps (earliest wins), verified exclusion and unknown-coverage refusal. Copy/repack must not reset the deletion deadline. These are required future operational tests, not completed evidence.
- [x] CURRENT manifest identifies source/target environment and checkpoint/digest, generation/currentness evidence, deletion scopes/effective_deletion_at and all relevant private-access revocations: engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal and explicit deletion. Include affected actor/grant/resource/version/epoch/effective-time scope without medical content. Canonical authenticated integrity uses a separate local key; signature alone is not currentness/completeness.
- [x] Applicable preserved role/ownership/state/consent/CSRF/deadline checks, actual targeted verification, independent review/corrections, incremental documentation and durable status evidence satisfy the common completion contract. No final multi-ticket AC is marked passed prematurely.

**Verification:** Targeted tests at the actual changed application seam; ordinary role/ownership/IDOR/CSRF and relevant financial/concurrency/error/retry checks. Real isolated PG/Redis and separately qualified storage where required; new-request file access and operator-controlled matched-checkpoint/current-manifest restore cases as applicable. No vulnerability reproduction/exploit generation or specialized third-party research. Cumulative formal verification remains P2-023, with026/028 human gates.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. Actual evidence is indexed above; P2-022 restore and P2-023 final reconciliation remain outstanding. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

## Comments

- 2026-11-26: the owner formally approved all28 IDs/sizes/boundaries/direct dependencies/classifications/milestones and authorized individual local publication only. No merging/splitting, implementation, Git mutation or external issue creation authorized. This ticket remains not-started with no executed verification.

- 2026-11-26 CP2-01 v0.2: updated documentation under owner conditional in-principle approval. Final review and implementation resumption pending; no execution/acceptance/completion claimed. Unchanged ticket ID, filename, direct predecessors and execution classification; storage qualification approval is an additional explicit external condition within P2-004, not a new ticket or a completed human gate.

- C07 v0.2.1: two independent-review findings corrected in documentation only: effective-deletion expiry during pending cleanup and complete current revocation coverage. No implementation/test pass claimed; C01-C06, ticket ID/dependencies/classification are unchanged.

- 2026-11-26 final CP2-01 approval/resumption: C01-C07 and both C07 corrections approved; eligible implementation resumed. Existing historical comments remain scoped to their date/state. Storage qualification/adoption and mandatory026/028 gates remain separate.

- 2026-12-02: owner approved exact SILO adoption/manifest identity, retained MinIO SDK and authorized autonomous implementation through025. EXT-03 professor confirmation and clean-install/offline final delivery evidence remain explicit. No completed acceptance is inferred.

- 2026-12-03: reviewed021operator implementation complete; actual34targeted/6host/365broader (overlapping/source-qualified) checks and matched backup/scheduling evidence recorded. Next022; no final AC/release approval.

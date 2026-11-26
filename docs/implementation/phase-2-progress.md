# Phase2 implementation progress - CP2-01 approved implementation

Date2026-11-26. [README](../../README.md#current-project-status) is the only current-status authority. This concise checkpoint links the [published tracker index](../../.scratch/phase-2/README.md), [approved breakdown history](../../.scratch/phase-2/breakdown-proposal.md), [coverage](../../.scratch/phase-2/coverage.md) and [decomposition review](../verification/phase-2-ticket-decomposition-review.md), rather than duplicating history.

| Field | Actual state |
| --- | --- |
| Source baseline | phase-2; HEAD319f718de53822ef48b11b6d94992b13d92e08b3; stablev0.1.3 at ae1e38f4ba46230f8f7dccc39582d675681db106. Existing uncommitted requirements/specifications/design/ADRs/evidence preserved. |
| Approved contracts | Q01–Q17/clarifications/reconciliation,98-set specification/acceptance, technical plan/physical/API/operational/security design and technical ADR0005–0008. |
| Owner upload clarification | Approved TP8/TP13 preserved: bounded pre-auth tmpfs spool; strict per-request/aggregate/admission/concurrency/timeouts and temp cleanup; auth/CSRF/owner/state/consent before protected decoding/MinIO. No new architecture decision pending. |
| Current stage | CP2-01 v0.2.1 C01-C07 and both C07 corrections finally approved; implementation resumed. P2-001/P2-002/P2-003/P2-005/P2-006/P2-007 complete;6 tickets complete; all98 final ACs unverified. |
| Implementation authorization | Consolidated implementation grant resumed under CP2-01 v0.2.1; ordinary in-scope code/tests/migrations/runtime/dependencies/review authorized. No specialized storage investigation or storage adoption;026/028 human gates remain; final release/tag/merge/push/deployment separately authorized. |
| Current/last complete ticket | P2-008 next / P2-003 complete. [Encryption evidence](../verification/p2-003/README.md), [capacity/state evidence](../verification/p2-007/README.md). [Actual foundation verification/review](../verification/p2-001/cp2-resumption/README.md). |
| First dependency-eligible ticket | P2-008 initial assessment/consent/request submission; P2-003 and P2-007 complete. Storage qualification remains a separate P2-004 blocker. |
| Subsequent recommended order | 001,002,005,006,007,003,008-016,004,017-025, STOP026; then027/028 only after their real gates. Published direct predecessor graph remains acyclic. |
| Current blockers/escalation | No external blocker for P2-008; P2-001/P2-002/P2-003/P2-005/P2-006/P2-007 completed. Storage external blocker moved to P2-004: SILO evaluation only, compatibility/licensing/provenance/storage behavior/academic suitability and separate owner adoption approval outstanding. No candidate selected or substituted. |
| Verification | [P2-003 actual encryption/Admin/configuration proof](../verification/p2-003/README.md); [P2-007 capacity/state and browser proof](../verification/p2-007/README.md); [P2-006 S01 package/build proof](../verification/p2-006/README.md); [P2-005 actual199 backend/83 frontend/5 browser/review/screenshots](../verification/p2-005/README.md); [P2-002 actual110 tests/additive upgrade/review](../verification/p2-002/README.md), [delivered increments](../architecture/phase-2-delivered-increment.md); document/ID/link/DAG/coverage/publication checks plus previous independent decomposition review; [publication evidence](../verification/phase-2-ticket-publication.md) records actual results/hashes. All98 application ACs remain Not implemented / Not verified. |
| Academic qualifications | EXT01/02 owner-controlled, not technical blanket blockers. No invented table target/date/professor acceptance. |
| Prohibited current actions | Specialized storage research/exploits, unapproved storage adoption, destructive existing-data operations, final release/tag/merge/push/deployment. |

## Recovery and future update discipline

On resume: read current README/actual Git/AGENTS/PROJECT_RULES/workflow, approved contract and this checkpoint; inspect actual issue publication/authorization state before acting. Do not reconstruct prior conversations or preload all Phase1 history. Preserve .scratch permanent records and hidden/untracked evidence in separately authorized backups; Git does not protect uncommitted documents.

Publication complete; real individual-ticket index is linked above and the approved proposal remains byte-identical history. After consolidated implementation authorization record its exact scope, actual prerequisites and first eligible ticket. At each ticket/slice closure update actual status/source/commands/outcomes/review findings/docs/evidence/next frontier. No ticket can complete on a ready label or planned tests. Human report approval, technical delivery, professor acceptance and separate Git grant remain distinct.


## Authorized continuation boundary

Final CP2-01 approval/resumption is provided; recover the scoped P2-001 foundations and execute implement/applicable TDD/independent review/corrections/affected verification/durable closure, then continue eligible frontier. Use approved real test seams and S00-S06 gates. Preserve public session/CSRF/memory-only token and separate Admin controls. P2-026 requires actual owner judgment of exact academic artifacts; P2-028 requires separate covering Git authority. No code/tests/migrations/dependencies/runtime or Git changes occurred during publication.

## Historical pre-CP2-01 partial P2-001 checkpoint

Read actual implement/TDD/code-review/workflow and full ticket. No callable Skill invocation claimed. Actual baseline remains319f718; no commit made yet. Docker20.10.17/Compose2.7.0, about2GiB/4CPU, existing services left unchanged. uv has Python3.14.10; host Node22.22.0 and cached Node24 container. New target prep is being developed with node:test red/green at approved configuration seam. Keep all acceptance incomplete until actual ticket review/verification.

## Historical pre-CP2-01 storage-blocked checkpoint

Partial P2-001 evidence, source/security findings and independent corrections are indexed in [security escalation](../verification/p2-001/security-escalation.md). Preparation4passed; configuration/build/affected Phase1 infrastructure8passed; Python audit exit0; real PG/Redis/private MinIO roundtrip and Phase1 baseline preservation passed. These are targeted results, not phase acceptance. No models/migrations/features or ticket completion. HEAD remains319f718, no commit/tag/push. Pinned OSS candidate is not accepted despite successful compatibility. New isolated MinIO stopped without removing data; original demo/test services remain alive. The final hardened candidate build was intentionally interrupted at module verification after vendor advisory rejection; its nonzero record is preserved, not a pass. No build job remains scheduled. Before resuming inspect the actual build record, resolve owner distribution direction, verify required notices and repeat relevant service/security/adoption checks. P2-002 remains blocked by001.

## CP2-01 current recovery contract

Read the [amendment v0.2.1](../specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../adr/0009-cp2-01-academic-operational-boundaries.md), amended specification/acceptance/technical plan and [C07 correction verification](../verification/phase-2-cp2-01-c07-corrections.md); [v0.2 verification](../verification/phase-2-cp2-01-contract-review.md) remains historical. No application verification was executed in this documentation revision; prior evidence remains unchanged and scoped to its original source.

Manifest must identify source/target environment and checkpoint/digest, include CURRENT deletion scopes/effective times and all private-access revocations (engagement closure, eligibility loss, superseded shared versions, consent withdrawal and explicit deletion), pass authenticated integrity verification AND have currentness established from operator/source evidence. Valid signature alone is not freshness; unknown current privacy state keeps private access disabled. Matched application+ALL-Mock rollback discards post-checkpoint synthetic activity, but current privacy revocations/deletions must be reapplied.30day retention remains. Backup expiry is the earliest of creation+7days and each applicable effective-deletion+7days for deleted content present or possibly present, including pending physical cleanup; an old checkpoint cannot restore a revoked grant/superseded version. All new file requests reauthorize, including old links; an already-authorized response may finish. SILO is evaluation-only, not a qualified/adopted replacement.

Next action is P2-008 initial assessment/consent/request submission. Six tickets completed; all98 final acceptance sets remain unverified.

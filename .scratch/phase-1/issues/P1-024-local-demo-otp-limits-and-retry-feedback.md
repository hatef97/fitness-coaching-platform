# P1-024: Local university OTP policy, accurate retry feedback and operator inspection/reset

**ID:** P1-024
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-07
**Implementation status:** complete
**Blocked by:** None within completed patch scope. Owner approved the verified patch and authorized the local main commit/annotatedv0.1.1 checkpoint. Active-demo reset, remote/push/deploy/history rewrite/Phase2 remain unauthorized.
**Authority:** Owner approved v0.1.1 candidate implementation/tests/review/local configuration on2026-11-24. Baseline v0.1.0 remains immutable.

## Scope and dependencies

Implement [approved patch contract](../../../docs/specifications/phase-1-patch-011-demo-limits.md) on the completed P1-001..023 technical delivery. Backend: bounded guarded request configuration, Redis-authoritative atomic retry information and host-only request-counter tooling. Frontend: configured cooldown, accurate accessible Persian retry feedback. Preserve existing security/data/production behavior and44stable mappings. No Phase2, active-demo reset, database migration, commit/tag/push/deployment or public operator endpoint.

## Requirements and completion

P1-FR-07/AC07, FR08/AC08, FR09/AC09, NFR03/AC33, NFR08/AC38 and patch evidence/setup/API contributions AC39..44. See approved amendment for all exact values and safeguards.

- [x] Configurable guarded demo defaults/bounds and non-demo rejection tested.
- [x] Real Redis multi-bucket retry/concurrency and actual HTTP contract verified.
- [x] Operator inspect/dry-run/apply isolation verified only in disposable test Redis; active counters not reset.
- [x] Persian countdown/local timestamp/fallback behavior and production build/typecheck pass.
- [x] Authentication/Admin/security regressions pass; new real local registration/login succeeds with no persistent usable OTP evidence.
- [x] Independent Spec/Standards review completed, confirmed in-scope findings fixed/retested.
- [x] Specifications, decisions, API/setup, actual evidence and candidate release checkpoint updated; original tag/commit/data/backups preserved.

## Evidence and limitations

Executed patch results are in the final scoped-completion comment and docs/verification/v0.1.1/README.md. Historical pre-fix diagnosis:2026-11-24T09:40:47UTC shared client-IP rolling24hour quota100/100, no full phone bucket; earliest natural capacity18:49:25.275UTC. The v0.1.0 frontend wrongly substituted60seconds for every429; the verified patch supersedes that behavior. Preserve original results as v0.1.0 provenance, never relabel them patch passes. EXT-01/02 unresolved; no academic/professor acceptance.

## Comments

2026-11-24: approved request settings and operator command; run actual tests/reviews without routine approval. No active-demo counter reset without separate authorization. AI-maintained local record from explicit owner approval, not independent acceptance.

2026-11-24 FINAL SCOPED COMPLETION: approved default30/10/100/120/1000 applied only to guarded local demo; Redis atomic maximum retry metadata/API and Persian countdown verified. Exact host inspect/dry-run work; active reset never executed. Real isolated Redis reset tests preserve verification/unrelated keys. IndependentStandards0, Spec1P2remoteDockercontext reproduced with4RED tests, fixed by local transport validation/pinning;34console checks and fresh independentrecheck0remaining. Actual549PG335.22s,141host67.43s,79unit,host+Docker type/productionbuilds,3retrybrowser2.9s and2realboth-role registration/login/profile journeys9.3s passed. FourgenuineOTPrequests, no retainedcode;12safe post-auth screenshots. Applicationdata preserved:333legacy+69existingphone rows,2newsyntheticusers;531privatefiles unchanged. Original100limiterkeys dump digest identical before/afterconfig+inspect/dryrun, notreset. Quota observed2026-11-24T10:26:13UTC:104/1000day,4/120shortwindow,0blockedphonebuckets. Read-onlycandidate verifier passed123delta files/44stable mappings/28baselinefiles, SHA256c4e088986972a7b6ddd9b00285dcc082b3f7c3f4a3e81cda7c98965e163e8f21. See docs/verification/v0.1.1/README.md/reviews.md and docs/releases/phase-1-v0.1.1-candidate.json. Existing23ticket records and v0.1.0commit/tag preserved; no stage/newcommit/tag/push/deploy/Phase2. Readyforownerreview beforecheckpointauthorization. EXT-01/02remainunresolved. Externalcandidatebackup follows finalclosure; exactpath/hash/CRC/byteverification in docs/verification/v0.1.1/external-checkpoint.json.

2026-11-24 OWNER CHECKPOINT APPROVAL: owner accepted the verifiedv0.1.1patch and explicitly authorized local main commit `fix: improve demo OTP limits and retry feedback` plus annotatedv0.1.1 `Phase 1 - Demo OTP Usability Patch`, subject to successful fresh security/hygiene/integrity checks. Earlier no-commit/pending-review statements are assembly-time history and superseded only for this bounded checkpoint. Preserve v0.1.0 exactly; no reset/remote/push/deploy/rewrite/Phase2. Candidate manifests/evidence remain byte-identical; current checkpoint/recovery instructions are at the top of docs/implementation/phase-1-progress.md. Actual Git identity must be read from the resulting tag, not fabricated into this commit.

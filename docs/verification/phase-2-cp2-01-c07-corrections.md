# CP2-01 v0.2.1 — narrow C07 review corrections

2026-11-26. **Documentation only; C07 final owner approval pending.** The owner reports an independent review of the v0.2 archive, 127 hashes, 28 tickets, 98 requirement/acceptance mappings, 72 stories, 17 decisions and the acyclic 31-edge graph. C01-C06 are approved as documented. This record addresses only the two reported C07 findings; it is agent document reconciliation, not a new independent review or executed application verification.

## Finding 1: backup expiry while deletion remains pending

The existing Q14 deletion-effective seven-day deadline is preserved. For each recoverable bundle:

`expires_at = min(created_at + 7days, every applicable effective_deletion_at + 7days)`

Applicable deletion scopes include content present OR possibly present in recoverable DB exports, objects, versions or derivatives, including incomplete/uncertain physical cleanup. Effective deletion is the logical deletion time, or the actual retention cutoff for automatic expiry, not delayed worker cleanup. Copy/repack cannot reset it. At/past the deadline, do not finalize a recoverable bundle unless exclusion is verified for BOTH the DB export and all controlled object copies. Unknown coverage/timestamps do not justify an extension. Actual physical archive removal remains required, not merely catalogue expiry. Thirty-day assessment retention and unrelated-artifact exclusions remain unchanged.

Required future operational verification: delete logically at d; keep physical cleanup pending; create backup at d+6days and verify expiry by d+7days, not d+13days. Exercise before/exact/after boundaries, multiple deletion scopes (earliest deadline wins), delayed retention cleanup, verified exclusion, unknown coverage, copies/repacking and truthful removal failures.

## Finding 2: complete current private-access revocation coverage

The small operator-controlled CURRENT manifest covers engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal and explicit deletion, including retention-triggered deletion scopes. It records non-medical cause, affected actor/grant, resource/engagement, version/access epoch and effective time, plus existing environment/checkpoint binding and authenticated integrity. Integrity alone does not establish currentness or completeness.

Before private readiness, restore applies all current scoped denials. An older checkpoint cannot make a revoked grant or superseded version readable; absence of newer shared content never permits fallback to its predecessor. Preserve otherwise-authorized retained owner access. Missing cause/scope, invalid integrity/binding or unestablished current state keeps private access disabled. This remains a simple operator export, without a chained journal or enterprise recovery infrastructure.

Required future operational verification: for EACH of the five causes, restore a checkpoint predating the revocation, apply the current manifest and check old and fresh protected requests/links. Omit each required cause/scope and independently invalidate integrity, binding or currentness; private access must stay disabled. Include a newer shared version missing from the older checkpoint and legitimate retained owner access. Privacy metadata does not reconstruct financial events: C06 matched application+ALL-Mock rollback and discarded post-checkpoint synthetic activity remain unchanged.

## Authoritative corrections and ownership

| Contract | Corrected identifiers / locations | Future implementation and verification owner |
| --- | --- | --- |
| Deletion-derived backup expiry, including new backups during pending cleanup | [FR066](../specifications/phase-2-specification.md), [AC066](../specifications/phase-2-acceptance-checklist.md), [TP10](../specifications/phase-2-technical-plan.md#tp10---operator-controlled-privacy-manifest-and-matched-demo-recovery), ADR0004/0008/0009 | [P2-021](../../.scratch/phase-2/issues/P2-021-encrypted-coordinated-backups-and-seven-day-age-out.md); P2-022 refuses expired restore sources; P2-023 cumulative verification |
| All current private-access revocation outcomes; no restored obsolete access | FR067/NFR013; AC067/AC087; TP10; [ADR0009](../adr/0009-cp2-01-academic-operational-boundaries.md); schema manifest format | P2-021 exports complete current manifest; [P2-022](../../.scratch/phase-2/issues/P2-022-restore-current-privacy-and-financial-truth-before-readiness.md) applies and verifies scoped denials/fail-closed restore; P2-023 cumulative verification |

The [amendment](../specifications/phase-2-amendment-01-academic-simplification.md), [ticket ownership mapping](../../.scratch/phase-2/coverage.md), [technical verification mapping](phase-2-technical-coverage.md) and README/recovery pointers reflect these two corrections. Only P2-021/P2-022 ticket criteria change; IDs, predecessors and classifications remain unchanged. C01-C06 decision-table text is preserved.

## Verification and preservation

Executed read-only structure/reference/content-hash checks on 2026-11-26, using the existing backend Python interpreter (`-B`, no application test runner):

| Document check | Observed result |
| --- | --- |
| Unique requirement and acceptance definitions | 74 FR + 16 NFR + 8 DEL = 98; 98 unique matching ACs, all still Not implemented / Not verified |
| Narrow normative row changes against the pre-correction snapshot | Only FR066, FR067, NFR013 and AC066, AC067, AC087 changed; other requirement/AC definition rows are identical |
| Preserved approved material | C01-C06 decision-table rows identical to the pre-correction snapshot; 72 complete story rows, 17 Q mapping rows and 98 requirement/AC ticket-ownership mappings identical to the reviewed v0.2 ZIP |
| Ticket graph and execution metadata | Same 28 IDs and exact predecessor lists; 31 edges, acyclic; 26 ready-for-agent, P2-026/P2-028 ready-for-human; no newly completed tickets; only P2-021/P2-022 ticket files changed |
| Local references | All 229 relative file links in the 15 affected documents resolve; corrected current TP10 anchor matches its actual heading |
| Preservation snapshot | Compared all 3,611 pre-existing Git-tracked/untracked non-ignored paths by SHA-256; changes limited to the 14 named existing Markdown documents plus this new correction record. All other recorded files, including Phase1 evidence and application/dependency/runtime files, are unchanged |
| Git identity and index | Still phase-2, HEAD `319f718de53822ef48b11b6d94992b13d92e08b3`; index hash and all tag references unchanged. Read-only Git commands used `GIT_OPTIONAL_LOCKS=0` |
| Original review package | Desktop v0.2 ZIP and checksum sidecar hashes unchanged; ZIP SHA-256 `16cf42efa09b4b41518c58db5542c41aeaad21e7b23cc8cb9d76602235b793fb` |

Required implementation/operational tests above have **not been executed**. No backup/restore behavior has been reported as passed. No application code, dependencies, migrations, runtime settings or Git objects were changed by this correction. Final C07 approval remains pending.

The [v0.2 reconciliation](phase-2-cp2-01-contract-review.md), original Desktop review ZIP/checksum and historical evidence remain unchanged records of their own versions. This correction neither regenerates nor replaces that archive. Application code/tests, migrations, dependencies, runtime configuration, Phase1 evidence and Git state are outside scope. SILO remains unadopted; storage qualification and implementation resumption remain separate from this correction approval.

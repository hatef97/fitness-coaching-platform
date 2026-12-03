# P2-018 independent focused correction review

Reviewed 2026-12-03 against base/current HEAD `0c2fbe981d04d48510093686bf500a3e5aa486d3` (no intervening commits). Independently recomputed all four SHA-256 hashes in [correction-source-manifest.json](correction-source-manifest.json): **4/4 match**. Read the installed code-review guidance, AGENTS/PROJECT_RULES/workflow, ticket018, TP5, CP2-01 v0.2.1 and both initial reviews. This is a focused source review of the correction, including its callers and concurrency regression.

## Standards correction outcome

**Initial Low finding resolved; 0 remaining findings in the correction.** `services.assessment_reader` extracts the existing assessment-read authority check. It calls the system form of `domain_transaction`, which acquires the PostgreSQL gate and UUID-ordered User locks without locking PublicSession. It then reloads the actor and checks current account eligibility and a matching, unrevoked, unexpired session using a plain `exists()` query, sampling database time after waits. No gate-to-session row lock is introduced.

Download authorization, grant issuance, Coach metadata and owner list/status reads now reuse that guard. Public mutation commands retain their existing session-first ordering. Storage retrieval, key access, decryption and response IO remain outside these short transactions. No material smell or unrelated refactor found.

## Spec regression outcome

**0 confirmed correction regressions or scope expansions.** Current role/ownership/association checks still run with the refreshed actor under the gate. Coach reads retain current party eligibility, ACTIVE effective lifecycle/deadline, consent, shared revision and deletion guards; owner reads retain current retention enforcement. Download checks still rebuild and verify actor/session/file/section/engagement context both before retrieval and before releasing bytes, preserving CP2-01's new-request revocation and permitted completion of an already-authorized response.

The added real-API/PostgreSQL concurrency test waits until the file request is blocked on the advisory gate, probes its session row with `FOR UPDATE NOWAIT` from another connection, then requires a successful response. It addresses the original lock defect; it was added after correction and is not red-first evidence.

No tests, runtime/Docker operations, private-file reads or application edits were performed by this reviewer. Earlier 131-backend/14-API+browser results predate the correction; affected reruns and ticket closure remain the implementing agent's responsibility.

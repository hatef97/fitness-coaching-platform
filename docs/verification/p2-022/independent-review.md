# P2-022 independent WIP review

2026-12-03. Fixed baseline31780a708f258a04caf4b0fd2b3b301f39e8fef0, tracked diff plus explicitly listed new restore/operator/probe/profile/test files. Two fresh independent Codex reviewers followed the installed code-review Standards/Spec axes. Both read actual test contents. Neither executed tests, modified files, delegated further, used Git mutation or read/ran the prohibited historical storage-evaluation files.

## Standards

Zero confirmed actionable findings in the reviewed snapshot. Reviewed source preservation, live-witness authentication, pending deletion, version/ciphertext handling, session invalidation and practical single-node maintainability. Known unfinished negative tests/docs did not establish completion. This is not a pass for subsequent source changes or ticket closure.

## Spec

Two P2 findings:

1. **OPEN: older lifecycle checkpoint recovery.** restore_replay.py sends current terminal state through ordinary close_engagement. Engagements0004 transition/deadline guards reject skipped REQUESTED→PAYMENT_EXPIRED/UNFULFILLED and valid earlier cancellation when replay happens after the restored state's deadline. TP10/FR067 require complete current denials/deadline materialization. Actual five-cause proof covered ACTIVE snapshots within their deadlines only. Correct this without weakening live SQL guards or fabricating post-checkpoint lifecycle/payment history. No product-contract amendment or owner repeat approval is currently needed; technical correction remains unfinished.
2. **Corrected, independently recheck pending: command HMAC identity.** New target Django SECRET_KEY invalidated copied CommandReceipt.request_hmac. execute_command uses salted_hmac under that secret; unchanged payload incorrectly returned IDEMPOTENCY_KEY_REUSED after fresh target login. TP5 requires same-key financial retries to return the original attempt. Real red: preserved-financial-idempotency-red.json. Corrected Compose uses the original external Django secret; fresh JWT key, revoked public/Admin sessions and incremented file epochs independently invalidate prior authentication/links. New target no longer generates an unused Django secret. Actual fresh-clone and explicit probe green: financial-idempotency-and-five-causes-current.json and preserved-financial-idempotency-green.json. Original-attempt replay and all five denials/Owner retention pass. This later correction has not yet had an independent recheck.

Reviewed source hashes before this key correction:

- restore_replay.py:6fbbf08371b23224f6d6ffa0b650dde3cf1c8bfb13ff3923bcd5d4d1f6dcecf1
- restore_readiness.py:090af4847d7b5175d5de3aa3374a4828ace14f4b3da496cfa7f084da075c757d
- management/commands/phase2_restore.py:d065f2fb1caca5c0e8c3d4eb2822e8ee7f7c8681449f605a7d2bc3dc0ff37827
- scripts/phase2-restore.py:90756aabe06ae0c748e1a59624c8116abe8dfa21b7a77c34e0698ebb9190e620
- infra/compose.phase2-restore.yaml:fc6583fa605d683573b40bc982d70764ede87cbd0508cb46571f8405cf9f23a3

The key correction and strengthened probe are later working-tree changes, not covered by those hashes. P2-022 remains in progress with one unresolved confirmed finding; all final acceptance remains unverified.


## Final correction reviews and executed regressions

The historical OPEN labels above describe the initial reviewed snapshot. Subsequent fresh independent Standards/Spec correction reviews examined restore_closure.py, restore_replay.py, the actual lifecycle verifier and funded operational receipts. Initial correction feedback added checkpoint-own deadline materialization when the source remains open, explicit engagement epoch/timestamp maintenance and a real post-mutation PostgreSQL fault test. A later review found the fault assertion could accept any error; it now requires SQLSTATE23514, the controlled message AND the unique injected function in PostgreSQL context. No internal service behavior is mocked.

A real funded restore then failed because financial obligations must follow the terminal write under deferred constraints. The operator now flushes constraints before DDL, defers them while canonical closure/debt/ledger effects execute, validates every effect and restores the original guards before commit. [Failed funded attempt](current-real-restore-after-lifecycle-correction.json) remains evidence; [current funded green](funded-restore-deferred-constraints-rerun.json) verifies ten objects/two funded closures/all5denials/Owner retention/same-key retry/unchanged provider and pre-ready503. [Final current seven-case component run](final-lifecycle-component-regression.json) covers exact final production hashes, lifecycle/deadline/epoch/capacity/retention/retry and specifically observed fault rollback.

**Final independent reports: Standards0, Spec0 actionable findings.** Both reviewers read actual test/probe contents and retained evidence; neither executed tests or changed files. No outstanding confirmed review finding remains in the reviewed code. Documentation/ticket closure and final application acceptance are separate. Final reviewed identities:

- restore_closure.py:21217cee87c6781e70ccc0d979fcba50317eded479b801a21d39a704896e993d
- restore_replay.py:03d3c5be459de15e957025c5c42e7661ee869eac957ef2ba59f644157ec33429
- phase2_restore.py:d065f2fb1caca5c0e8c3d4eb2822e8ee7f7c8681449f605a7d2bc3dc0ff37827
- verify-phase2-restore-lifecycle.py:b9affd16e12644d3dd0a5a710b7f4c8d8eefa0b50df13ad8663bd8980697f57e

The exceptional path is clone-owner-only temporary maintenance, not a new live lifecycle permission: exact marker/operator/role/unready/no-other-session checks, transactional DDL rollback, retained history/financial constraints, unchanged live/source trigger functions and no schema migration. Missing postcheckpoint acceptance/activation is represented by terminal cancellation with true source reason/time and separate source-outcome audit, never fabricated dates, payments or delivery. The operational guide documents this explicitly.

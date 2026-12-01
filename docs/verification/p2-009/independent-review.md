# P2-009 independent review

2026-12-01. Fixed baseline `50c4a0e5f4d6a4294b324b7f1d01ee161756545b`; actual tracked WIP and complete new transitions, Invoice source/migrations and response tests included. Commit range was empty because the increment was uncommitted. Historical SILO evaluation files were excluded. Fresh read-only Codex reviewers did not execute tests or services. This source review does not certify final acceptance.

## Standards

Reviewer `p2_009_standards`: no confirmed documented-standard violation or correctness/security defect. One Low optional possible Duplicated Code finding: offering-scoped ordered unpaid expiration and occupancy refresh appeared in request submission, acceptance and capacity update. Corrected during review by an engagements-owned `expire_offering_unpaid` helper. The callers retain their existing gate and Offering lock; no new abstraction framework or authorization boundary.

**Initial Standards result: 0 confirmed violations, 1 Low optional smell.**

## Spec

Separate reviewer `p2_009_spec` identified two P2 findings against TP12:

1. Late transition errors retained old assessment/action display; focus/cutoff refetch was missing.
2. Cancellation sent immediately instead of displaying consequences and requiring confirmation (J4).

Corrected with synchronous private-display clearing and request-epoch fencing before asynchronous cleanup; fresh aggregate/assessment reads on mutation outcome, focus, persisted pageshow and conservative server-relative cutoff. A distinct cancellation confirmation explains closure/access loss and invoice retention. Existing account-generation/session guards remain authoritative. New browser assertions verify confirmation, focus revocation and delayed authorized-response fencing; no claim that previously downloaded content can be retrieved.

**Initial Spec result: 2 P2 findings; no scope creep or additional backend defect reported.**

## Fresh focused correction recheck

Reviewer `p2_009_ui_correction_check` found no remaining findings in that correction scope. It confirmed that old detail/assessment continuations check the epoch, refresh clears private state before refetch, cancellation requires a separate confirmation, and the helper extraction preserves ordering. This was a source review, not an executed test.

Inspected source hashes reported by the reviewer:

| File | SHA256 |
| --- | --- |
| frontend/src/features/engagements/EngagementPages.tsx | 0924792059ed3a58104695ba1c07012257bb1cf153df356fc35cd1a2e685f65d |
| backend/apps/engagements/services.py | ba493e5d69f1aaa3ca864f50db2591b4f84cde6aa30321877256869efd755dc4 |
| backend/apps/engagements/transitions.py | a86838d3ab0cfd7a58039a10876b41b4b9017d55cc6c20108bafc628645c30a7 |
| tests/e2e/phase2-requests.spec.ts (before later delayed-response assertion) | dc468bebc3c4713a844e7a10301eda730cc6ca8ae3ba21c53c437ed0ec98c58f |

The final source manifest distinguishes later added verification from the inspected source identity. The reviewer explicitly did not certify cutoff timing or delayed-response execution merely from the test source.

## Accepted eligibility-loss finding

Additional real PostgreSQL tests exposed an existing counter guard rejecting depth3 updates from eligibility trigger -> engagement transition -> offering counter, although ordinary depth2 closure worked. All four accepted eligibility-loss paths failed. [Sanitized red evidence](accepted-eligibility-and-schema-sanitized.json) and [JUnit](accepted-eligibility-and-schema-sanitized.xml) retain actual failures; [sanitization provenance](evidence-sanitization.json) records original hashes and private preservation without publishing transient test credentials.

A forward coaching migration permits precisely the two existing depth2/depth3 trigger contexts, preserving identity/gate guards and runtime counter-column privilege denial. This is an in-scope correctness fix to accepted closure, not a new product/security boundary.

Fresh reviewer `p2_009_nested_capacity_check` found no remaining correctness/privilege-boundary finding: runtime cannot UPDATE the counter or invoke the internal SECURITY DEFINER function; schema CREATE remains denied; no new privileges are granted. The graph is acyclic and the original function exists before the forward replacement. Reviewed migration SHA256: `9a5f1ac3d1b41635733025f792187ed6dcbab50529ac96e6c8cf32296ce66878`. Reviewer read the actual corrected164-pass evidence but did not execute it. The subsequent [populated rehearsal](nested-eligibility-populated-upgrade.json) applied that migration, repeated as no-op and verified runtime counter restrictions/Phase1 fixture preservation at26 tables.

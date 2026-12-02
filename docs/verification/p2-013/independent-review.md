# P2-013 independent review

2026-12-02. Fixed baseline9861aff68955ce414305061db7a522cabc1b10b4 equals HEAD; reviewed changes are tracked WIP plus complete new sources, not an empty committed three-dot comparison. [Pinned source manifest](pre-review-source-manifest.json) identifies19files including untracked checkout/API/migrations/UI/browser tests. Reviewers receive actual standards and approved ticket/spec/CP2-01 sources, work read-only in fresh Codex contexts, and do not execute tests or mutate services/Git.

The initial Spec attempt failed with a provider usage-limit message naming05:34reset; it is **not a completed review**. Fresh Standards/Spec attempts started after observed local05:35; no provider/model fallback or owner approval waiver was used.

## Standards

Fresh reviewer p2_013_retry_standards verified all19SHA256s before/after review and unchanged HEAD. It reported one **Medium documented TP2 ownership breach**: finance reconciliation directly assigns lifecycle fields, version, expiry work and activation audit, while TP2 assigns lifecycle ownership to engagements and says finance must not independently change those fields. Move the exact activation block into the engagement lifecycle coordinator and call it in the existing reconciliation transaction; financial binding/hold/activation must remain atomic.

One optional **possible Duplicated Code** heuristic: current participation/Offering/INITIAL-consent predicates appear in checkout eligibility and verified reconciliation. This is not a hard violation. The two operations recheck current eligibility at distinct independently committed provider boundaries; retain explicit policy checks rather than changing security behavior solely to remove a small repetition.

**Initial Standards:1Medium documented breach requiring correction;1optional heuristic.** No additional actionable correctness/authorization/concurrency finding was confirmed by this reviewer. Source review is not test execution.

## Spec

Fresh reviewer p2_013_retry_spec verified all19SHA256s before/after review and unchanged HEAD. **0confirmed findings:** no missing/partial P2-013 behavior, scope creep or incorrect implementation identified. It confirmed owned checkout/status/verify, authoritative Mock binding/exact IRR, unresolved-attempt exclusion, atomic hold/duration/activation, terminal permanence/full late/extra refunds, durable verification recovery and existing session-generation/retry safeguards. Later014/015/016 and blocked storage boundaries were respected. No edits/tests/service operations or final acceptance were claimed.

## Correction status

After both source reviews finished, the exact activation block moved to `engagements.services.activate_verified_engagement`; finance calls that owner inside the existing reconciliation transaction immediately after its verified primary hold. No transaction, guard, field value, work identity, audit or provider boundary changed. The domain owner documents its caller/lock/verified-hold contract. No source was changed underneath either review.

This is a small ownership-only extraction, not a substantial security/state correction; no additional independent recheck is claimed. Affected current-source tests and final integration remain required and are indexed separately. The optional eligibility-predicate heuristic is retained with the rationale above.

**Standards:1Medium documented breach corrected,1optional heuristic retained. Spec:0confirmed findings.** [Current affected228pass and final integration verification](README.md#reviewed-ticket-closure) completes the ticket checks; no full Phase2 AC is passed by source review.

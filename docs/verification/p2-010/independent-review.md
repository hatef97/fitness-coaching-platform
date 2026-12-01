# P2-010 independent review

2026-12-01. Fixed baseline `320054ee5fdcac0bbd509e54c0a7ac5f7d775e09`; tracked WIP plus complete new finance adapter/migrations/tests and runtime verifier included. Historical SILO files and private credentials excluded. The [pre-review source manifest](pre-review-source-manifest.json) fixes the inspected18 Python source identities. The reviewers were fresh read-only Codex contexts; neither executed tests/services or delegated work.

## Standards

Reviewer `p2_010_standards` found **0 documented violations**. It confirmed the approved CP2-01 application-database Mock boundary and the documented immutable-ledger requirements.

One **Low optional possible Duplicated Code** smell: charge/refund getters repeated lookup, row locking, pending resolution and observation construction. Corrected during review with one small private `_get_transaction` helper while retaining the four explicitly named adapter operations. This is a routine refactor, not a new provider framework or interface redesign.

**Standards: 0 documented violations; 1 optional Low smell corrected.**

## Spec

Separate reviewer `p2_010_spec` found **no confirmed Spec findings or scope creep**. It verified all18 inspected hashes and identified these dependent-ticket integration requirements:

- P2-013 must add activation within the existing reconciliation transaction after verified primary linkage/hold, including deliberate existing-event replay handling. Public activation is not delivered by010.
- P2-011/P2-012 must couple terminal closure with `HOLD_TO_REFUND_DUE` in one transaction; provider refund confirmation happens later. Durable obligations and retries remain their responsibility.
- P2-021/P2-022 must restore all Mock state with the application checkpoint. Same-database layout supports this, but this review is not operational restore acceptance.

**Spec: 0 confirmed findings; dependent integration boundaries retained.**

## Additional parent-agent status correction

After the independent review, an additional projection case reproduced a real status defect: a historical confirmed independent extra charge obscured a new unresolved attempt, returning CONFIRMED instead of PENDING_VERIFICATION. [Actual red](pending-summary-priority-red.json) records the failed assertion. The single-statement financial projection now gives any unresolved attempt precedence while retaining all actual confirmed amounts/counts/refund history. Financial writes, ledger constraints and authorization were unchanged.

The getter extraction and this small read-projection correction receive affected executed regression verification in the evidence index. No additional independent recheck is claimed for these routine corrections. Initial independent review must not be described as execution of the parent's tests or final Phase2 acceptance.

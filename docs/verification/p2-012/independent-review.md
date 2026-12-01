# P2-012 independent review

2026-12-02. Fixed baseline `40c5e43cf6c8492f625abdb4e98e0de4db4ac576`; tracked WIP plus complete new finance0010, assessments0004, active-closure API/SQL tests and consent browser test. Both fresh read-only Codex contexts verified all14 [pinned source hashes](pre-review-source-manifest.json) with unchanged HEAD. Neither edited files, ran tests/services or delegated.

## Standards

Reviewer `p2_012_standards` identified one **Low documented lock-order breach**: `assessments/services.py` explicitly locked Invoice before AssessmentSection, while approved TP5 requires assessment sections before finance rows. The earlier expiry call could acquire finance locks too. The domain gate limits current contention; no observed deadlock was reported. Correction/affected verification remains required before ticket closure.

One optional **Low possible Duplicated Code** smell: the frontend consent and party-action functions repeat small mutation/retry/mounted/refresh/error lifecycles. Retain separate typed payloads and retry identities for these two distinct user intentions; no generic mutation framework is introduced. This is a maintainability judgment, not a documented-rule or acceptance failure.

**Initial Standards: 1 Low documented breach requiring correction; 1 optional Low heuristic.**

## Spec

Separate reviewer `p2_012_spec` reported **0 confirmed findings or scope creep**. It confirmed both-party active cancellation, exact unfulfilled closure, four eligibility-loss causes under SQL defense, durable full obligations, terminal permanence, owner-only essential-consent withdrawal with version/acknowledgment guards, retained owner content and delayed-read fencing.

Public activation013, private files/storage018 and operational recovery remain later dependent work. Cumulative tests, documentation and closure are parent responsibilities; source review does not pass final ACs.

**Spec: 0 confirmed findings.**

## Confirmed correction and affected verification

Corrected the Low ordering breach without changing outcomes: the assessment owner now locks ordered sections/current grants before any closure/finance step. Party closure and multi-engagement expiry acquire the same assessment scope before invoice/refund rows; charge reconciliation prelocks it before possible due closure. Withdrawal no longer explicitly locks Invoice ahead of its section. The SQL eligibility path receives the same ordered aggregate/assessment prelocks in **forward assessments0005**, preserving the already-executed0004 migration and all closure reasons/effects.

[Affected current-source verification](review-lock-order-green.json), [JUnit](review-lock-order-green.xml): **202 passed**, including real PostgreSQL active closure, eligibility, consent, financial/refund/concurrency and public authentication regressions. The earlier778-pass full run applies to the14-file pre-review identity, before this routine ordering correction; counts overlap and are not summed. Forward populated/runtime and current-source browser verification are separately recorded in the evidence index.

This was a small ordering correction bounded by the existing global gate, not a product/security-boundary or state-machine change. No additional independent recheck is claimed for it. Initial source reviews remain independent; correction verification is the parent's executed work. **Final disposition: 1 Low documented finding corrected; no unresolved confirmed finding; optional UI heuristic retained with rationale.**

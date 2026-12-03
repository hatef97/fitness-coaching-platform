# P2-019 independent Standards review

Reviewed 2026-12-03 against baseline/HEAD `3b2797943567485b3a9f32224b42461d2d23c140`: `git diff <base>` plus all 15 source files in `review-source-manifest.json`, including untracked files. Independently calculated SHA-256 hashes: all 15 match. There are no commits after the baseline. Historical SILO evaluation files are outside this review.

Standards sources: root AGENTS, PROJECT_RULES, README, development workflow, issue-tracker instructions, installed code-review skill, approved technical plan TP5/7/8/9/10/12, CP2-01 and ADR0009. No additional CODING_STANDARDS or CONTRIBUTING file was found. Tooling-enforced style is excluded.

## Documented-standard violations

1. **Medium — deletion polling ignores visibility and backoff.** `frontend/src/features/engagements/AssessmentPrivacy.tsx:68-71` schedules `setTimeout(()=>setVersion(v=>v+1),5000)` for every pending result. It neither checks document visibility nor increases the retry interval, so an unchanged pending deletion continues polling from a hidden mounted tab. The approved technical plan, TP12 (`docs/specifications/phase-2-technical-plan.md:283`), requires: “Polling for pending payment/refund/deletion uses bounded backoff while visible”. Pause scheduling while hidden, resume on visibility, and use capped increasing delays; preserve unmount cancellation. Existing `FinancialHistory.tsx` supplies a local implementation pattern.

## Heuristic smells

No additional actionable baseline smell identified. This is a judgment, separate from the documented-rule finding above.

D24 remains an acknowledged unresolved requirement, not an approved pre-activation policy or a completed acceptance path. Its explicit unfinished 503 branch is not classified as a standards violation in this partial increment. Ticket/phase completion and pending broader verification are not certified.

Source inspection only: no application tests, Docker commands, private-runtime reads or runtime verification were executed by this reviewer.

Standards total: **1 documented violation; 0 heuristic findings**.

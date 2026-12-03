# P2-018 independent Standards review

Reviewed 2026-12-03 against fixed base `0c2fbe981d04d48510093686bf500a3e5aa486d3`; HEAD equals that base and there are no intervening commits. Examined `git diff <base>` and all 16 application/test/configuration sources in [the review manifest](review-source-manifest.json), including untracked sources. Independently recomputed SHA-256: **16/16 match**.

Standards consulted: root AGENTS.md, PROJECT_RULES, README, development workflow, issue tracker, installed code-review skill, P2-018, approved TP7/TP8/TP13 and relevant TP5 concurrency rules, CP2-01 v0.2.1 and ADR0007/0009/0010. No additional CONTRIBUTING/CODING_STANDARDS file was found. Tooling-enforced checks were excluded.

## Documented rule violations

- **Low — file reads retain a session row lock during the permission decision.** [TP5](../../specifications/phase-2-technical-plan.md#tp5--concurrency-transaction-ordering-and-idempotency), line131, states: “File reads validate current session without retaining its row lock”. New `backend/apps/assessments/access.py:111` and `:126` instead call `domain_transaction(actor_id=..., session_id=...)`; `backend/apps/engagements/commands.py:59` consequently takes `PublicSession ... FOR UPDATE` and retains it through the gate/actor checks. This adds session serialization to both download permission transactions, contrary to the explicit file-read rule. Follow the existing `read_assessment` non-locking current-session validation pattern under the short gate, preserving the final session/eligibility check. Storage IO is already outside both transactions; no authorization bypass or gate-to-session inversion was found.

## Heuristic smells

**0 findings.** No material baseline smell warrants a refactor in this bounded capability.

This is source review only. No tests, Docker actions, private runtime reads, external security research or application edits were performed. New-request revocation, safe download headers, encrypted-object verification, explicit attachment selection and Blob cleanup were inspected; runtime acceptance is not certified here.

**Totals:** 1 low documented-standard finding; 0 heuristic findings.

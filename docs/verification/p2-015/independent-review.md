# P2-015 independent code review

2026-12-02. Fixed baseline `d7c98a20aaa7bbc5021d7a6956225593c2045723`; tracked WIP plus complete relevant untracked sources, excluding preserved historical SILO evaluation files. Fresh parallel Codex contexts followed installed code-review instructions; each read the actual ticket/contracts/standards. Reviews were source inspection, not executed tests.

## Standards

One P2 finding: browser preparation generated replacements when a previously provisioned JWT/limiter/MFA key was missing. This violated private-state preservation. Corrected with explicit initialization identity, missing-key recovery refusal, intact legacy-pair validation and additive initial MFA adoption only. [Failing behavior](missing-initialized-browser-key-red.json) precedes the correction; [three host tests](browser-key-recovery-guard-green.json) pass after it. Actual rerun preserved all14workspace keys and created only the non-secret initialization marker ([evidence](actual-browser-key-marker-adoption.json)). No additional actionable smell finding; conventional Django projections/proxy fit the approved architecture.

Fresh focused independent correction recheck: **0findings**. Confirmed initialized missing-key refusal before writes, intact legacy-pair adoption, partial-pair/fixture-bearing failure and exclusive non-overwriting creation. No private state was accessed or test run by reviewers.

## Spec

**0findings.** Reviewed FR/AC068-070, TP3/TP11, Q16/ADR4/CP2-01 against explicit permissions, read-only projections, hidden-field filtering, existing MFA/site gate, metadata-only migrations and browser/private-static isolation. Real file-version negatives remain018 and final98ACs remain unverified.

## Parent verification correction after review

Visual inspection of the first real screenshot found missing Admin styling: Caddy exposed `/static/`, whereas existing Django uses `/django-static/`. The parent strengthened the actual browser stylesheet assertion, observed [red](actual-stylesheet-red.json), changed only the static prefix and observed [corrected green](corrected-actual-stylesheet-green.json). Caddy reload was refused because its admin API is deliberately off; only the owned stateless gateway was restarted. This routine route correction did not change authentication, private mounts, field permissions or approved requirements; no additional independent recheck is claimed for it.

Initial reviewer totals: Standards1P2(corrected), Spec0; focused recovery recheck0. No unresolved required review finding.

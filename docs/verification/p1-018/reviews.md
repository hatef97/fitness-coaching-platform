# P1-018 independent review

Two fresh native Codex review agents ran read-only in parallel, applying the installed code-review skill's separate axes. The fixed point was the verified external017 ZIP recorded in `../p1-017/external-checkpoint-final.json` (SHA25651b587fe239fa5294bcc10668ddf60fbe0ef16e1c6fff79b43a3a704ed6c0229). No Git commit/diff was manufactured. Both reviewers verified checkpoint/input hashes and source applicability. No unavailable Skill-tool invocation is claimed.

## Standards

0 hard findings and0 actionable smell suggestions. The reviewer read repository standards/instructions, scripts, browser test, HTML/input manifest and evidence. All60 input/report hashes matched; all59 inputs inside the external017 ZIP matched its bytes (the later checkpoint metadata was outside its own archive).467backend/92overlappinghost XML outcomes matched claimed counts with0fail/error/skip. UTF-8, embedded SVG asset references and obvious JWT/private-key text inspection found no defect. Visual/secret review is separate.

## Spec

1 Medium finding: the standalone report invoked the isolated PostgreSQL suite without preparing `.local/database-tests/secrets/*`. Only professor-demo preparation preceded it. Project rules sections6/7 require independently usable evaluation instructions and prerequisites/configuration/database setup.

Parent resolution: added a rendered-content guard, observed an actual failure (`red-isolated-test-prerequisite.json`), inserted `node scripts/prepare-database-tests.mjs` before the suite command, rebuilt and passed the guard (`green-isolated-test-prerequisite.json`). The preparation command preserved existing secrets and complete Compose configuration validated; final standalone offline/browser/print case passed. Actual full PostgreSQL suite was not rerun for a report-only instruction change. No fresh independent retest is claimed.

The reviewer also explicitly identified the ticket's required human readability/content/secret review as an outstanding gate. Automated rendering and AI visual inspection cannot be recorded as human participation. This is retained in `human-review.json` and the active ticket/checkpoint.

Standards:0 findings, no severity. Spec:1 Medium finding corrected with parent regression evidence; separate human-review completion gate pending. No unresolved Critical/High implementation finding.

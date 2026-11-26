# P2-006 — real owned packages and exact commercial terms

2026-11-26. Reviewed working-tree increment on phase-2, baseline319f718de53822ef48b11b6d94992b13d92e08b3. P2-005 prerequisite complete. Storage remains unqualified and unused.

## Delivered and verified

ServicePackage, additive schema/identity-guard migrations, owned list/create/detail/update and public package projections are integrated with `/coach/packages` and actual Coach discovery/detail. Positive integer toman input converts exactly to integer IRR; API monetary values are decimal strings and the frontend uses BigInt, including values beyond JavaScript Number precision. Only TRAINING/NUTRITION are accepted. Current role, ownership, CSRF, revision and command replay authorization apply. Deactivation preserves package identity; no DELETE or fabricated purchase/delivery action exists. Engagement snapshot protection is completed by P2-007/008/009 rather than claimed prematurely here.

| Evidence | Actual result |
| --- | --- |
| [Backend and affected Phase1 regression](backend-integrated-02.json), [JUnit](backend-integrated-02.xml) |220 passed on real isolated PostgreSQL, including same-key concurrent creation, revision races, SQL ownership/amount constraints, public/owned authorization, command tests, all account tests, provisioning and public contract |
| [Frontend unit](frontend-unit-final.json) |89 passed; includes literal exact-money/boundary cases |
| [Typecheck](typecheck-final.json) |Passed |
| [Real browser integration](browser-integrated-03.json), [machine report](browser-integrated-results-03.json) |7 Chromium scenarios passed through real shared-origin Caddy/Next/Django/PG/Redis: P2-005 journeys plus package create, repeated edits, persisted public terms and truthful list-error/retry preserving a draft |
| [Populated upgrade](populated-upgrade.json) |22 actual tables, repeated migration noop, controlled existing Phase1 identity/profile/session/security/private fixture preserved |
| [Linux production build](production-build.json) |Next build exit0 with current readonly src/public, matching cached package/lock hashes, network disabled. Only the owned browser frontend was temporarily stopped to serialize resource use, then restored. The host evidence wrapper subsequently hit a Windows console UnicodeEncodeError while printing already-saved output; this was not a build failure |

Each machine record retains actual command/date/outcome/output and relevant source hashes. Runs are separate, overlapping test counts are not summed. Screenshots live in unique per-run subdirectories under `screenshots/` and the corresponding P2-005 screenshots directory; they show synthetic information only. Private session fixtures stay in ignored local state, never evidence. Existing demo/storage services and volumes were preserved.

## Independent Standards review

Fresh-context read-only Codex p2_006_standards_review reported two Low findings: missing mutation headers in Swagger and a stale list-error alert. Added required CSRF/idempotency/revision schema headers and separated list-load errors from mutation errors, clearing them on successful retry. No other actionable finding was reported.

## Independent Spec review

Fresh-context read-only Codex p2_006_spec_review reported one Medium finding: unavailable package data was incorrectly presented as a successful empty collection. Added explicit unavailable/retry behavior that preserves form drafts. [Red browser run](browser-list-error-red.json) demonstrates the defect; the corrected integrated run passes. Reviewers inspected source, did not execute tests, and no extra independent recheck is claimed for these narrow fixes.

## Failures and remaining boundaries

Initial missing-route/API red and money red were observed before implementation. The first integrated browser rerun retained five passes but failed on an ambiguous global price locator after the reused synthetic fixture had multiple packages; tests now scope terms to the named package article. These failed records remain unchanged and are not passes. Subsequent integration and backend concurrency/header checks passed.

S01 profile/directory/package integration is delivered; capacity follows in P2-007. All98 final Phase2 acceptance sets remain Not implemented / Not verified until designated final verification. No medical assessment, financial settlement, storage adoption or successful program delivery is claimed.

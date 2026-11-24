# P1-006 independent source reviews, 2026-11-22

Fresh-context Codex reviewers read the approved ticket/specification/technical
plan and repository rules, against baseline-hashes.json. No HEAD exists for a
committed diff. Reviewers did not edit files or run concurrent DB suites. These
are independent source reviews; test execution belongs to the implementer.

## Standards

**Medium/P2:** after committed registration, awaiting another CSRF-bootstrap GET
could fail and leave the UI reporting OTP failure despite consumption/account
creation. Fixed: safe completion navigation uses successful authentication;
every subsequent unsafe request reacquires proof before its mutation. A browser
route abort reproduced two failures, then both-role flows passed after the fix.

No other confirmed Standards/security or optional smell findings were reported.

## Spec

**High:** successful replacement leaves the previous browser session authorized.
The approved refresh-cookie Path excludes the approved verification endpoints;
no prior cookie proof reaches verification after reload. Fixing only a currently
available Bearer would leave reload/peer-tab cases unresolved. **Unresolved**;
the real browser check expected 401 but observed 200 for the previous JWT. See
post-review-browser.json and the concrete proposed contract amendment in
docs/architecture/p1-006-session-contract-decision.md. No amendment is applied.

**Medium:** authentication response omitted token_type/expires_in. Fixed to the
approved four-field representation and documented in generated OpenAPI.

**Medium:** current account flattened display_name and used credential_verified;
approved representation requires profile.display_name and Coach-only
coach_verification_status. Fixed consistently in backend, serializers and UI.
The approved-contract test failed before and passed after the fixes.

Totals: Standards one Medium/P2, fixed; Spec one High unresolved plus two Medium,
fixed. Small fixes received implementer source review and regression tests, not
a fresh independent review. The ticket remains incomplete; no High waiver or
formal phase acceptance is claimed.

Implementer contract reconciliation additionally found that the custom 401
exception retained its status but bypassed DRF's normal Bearer-header branch.
A database-independent HTTP test failed for missing `WWW-Authenticate`; the
common handler now emits `Bearer` for these public 401 errors. All three public
contract tests passed after that correction (green-bearer-challenge.json/xml).
This is implementer review/red-green evidence, not an independent finding.

## D18 focused review and final resolution

Owner approved only the two verification-route moves under the current cookie Path. Fresh independent Spec review:0confirmed findings; retained-cookie availability limitation documented. Fresh Standards:1Medium/P2 refresh-cookie reporter disclosure, fixed with configured filter and text/HTML regressions for both names. Small correction implementer-reviewed. Original High now resolved with preserved red and actual passing replacement/browser evidence.245 final backend/PostgreSQL and4targeted+20broader Chromium tests passed. Four shared-row ordering tests were added after Spec review; future009/010 HTTP coverage remains deferred. See [D18 details](d18.md). No unresolved Critical/High.

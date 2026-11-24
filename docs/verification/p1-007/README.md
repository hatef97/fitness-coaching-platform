# P1-007 verification checkpoint

P1-007 is complete within its scope on2026-11-22. VS-02 is complete; Phase1 and formal academic acceptance remain incomplete.

Screenshot provenance correction during P1-012: its public regression reused the
profile test's fixed screenshot path, replacing the six Chromium dashboard images
with fresh captures from the8084 P1-012 stack. They now depict that regression,
not the original007 run. Original007 runner output remains historical evidence;
Firefox/WebKit captures were unaffected. Subsequent runs use an explicit evidence
directory, and current Chromium captures are also retained under012.

| Check | Actual outcome | Evidence |
| --- | --- | --- |
| Initial real browser |1 failed: no display-name form | red-profile-browser.json and runner |
| Initial API/PostgreSQL |1 failed: profile route404 | red-profile-api.json/xml |
| First API implementation run |1 failed: missing inline_serializer import; corrected | green-profile-api.json/xml |
| First real completion/edit |1 passed | green-profile-browser.json and runner |
| Unicode/API matrix |53 passed | profile-api-unicode.json/xml |
| Initial frontend corpus |6 existing tests passed; new suite failed to load unpaired surrogate JSON | name-unit.json and runner |
| Numeric surrogate fixture representation |46 frontend unit passed | name-unit-retry.json and runner |
| Expanded ownership/concurrency |55 passed/1 failed: transaction-cached PostgreSQL activity snapshot hid the waiter | profile-ownership-concurrency.json/xml |
| Real session-row waiter observation |1 passed after pg_stat_clear_snapshot | profile-session-lock-retry.json/xml |
| Both-role Chromium completion/edit/escaping/layout |2 passed, six actual dashboard screenshots | profile-both-roles.json and runner |
| Post-review focused API/Unicode/ownership/session locking |56 passed | post-review-profile-tests.json/xml |
| Firefox and WebKit both-role core flow |4 passed, actual screenshots at360/768/1440px | cross-browser.json and runner |
| Final backend/PostgreSQL |305 passed, zero failures/errors/skips,157.86s | final-backend.json/xml |
| Final Chromium registration/replacement/profile regression |6 passed | final-browser.json and runner |
| Host contract/security/pure checks |82 passed (overlapping) | host-contract-security.json/xml |
| Final frontend unit |46 passed | final-frontend-unit.json and runner |
| Typecheck and Next production build |passed | typecheck.json, build.json |
| Generated OpenAPI |validated with zero warnings | openapi-generation.json |

Counts overlap. Test names and exact cwd/commands/date/output are in the unique
record JSONs; runner XML/JSON contains actual cases. PostgreSQL tests use only
guarded disposable test_fcp_identity, real Redis and real Mailpit. No mocked
backend acceptance, OTP bypass, session-cache authority or limiter reset.
New name-only writes require no migration; the existing versioned schema is used.

## Review

Two fresh independent Codex source reviewers used the completed006 hash baseline
(`baseline-hashes.json`) and the approved ticket/specification/technical plan.
No HEAD exists, so this was source review pinned by hashes, not a committed diff.
Neither reviewer changed files or executed tests.

Spec:0confirmed findings. Runtime Unicode parity beyond the corpus, accessibility
and final broad regressions were still verification limits at review time.

Standards:1Medium/P2 documented module-boundary violation. The profile HTTP view
owned session locking/account persistence. Fixed by delegating transaction/session
authority to public_auth and User locking/persistence to the accounts interface.
Lock order is unchanged. The small refactor was implementer-reviewed;56 focused
tests passed afterward. No separate independent re-review is claimed.

Implementer additionally reconciled Persian-only unexpected-error feedback,
clearing prior account state on load failure/view change, canonical completion
checks and plain-text/bidirectional name rendering. The final backend suite also
contains real PostgreSQL update-failure rollback and invalid stored-data gates.
The final305-test run passed, including those cases.

## Reproduce

From repository root, after the isolated test services are prepared:

```powershell
docker compose -f infra/compose.test.yaml -f infra/compose.p1003-test.yaml -f infra/compose.p1004-test.yaml -f infra/compose.p1007-test.yaml run --rm test_runner pytest apps/accounts/tests/test_profile_api.py apps/accounts/tests/test_display_name.py -q -o cache_dir=/tmp/pytest-cache
```

From frontend with development on8080 and its actual Mailpit worker available:

```powershell
$env:FCP_BASE_URL='http://localhost:8080'
npm.cmd run e2e -- profile-completion.spec.ts --workers=1
$env:FCP_CROSS_BROWSER='1'
npm.cmd run e2e -- profile-completion.spec.ts --workers=1
```

Cross-browser mode selects Firefox/WebKit; default remains Chromium. Required
engines were actually installed (install-browser-engines.json). Respect real
rolling request limits and preserve development test accounts/inbox/state. Never
run PostgreSQL suites concurrently or reset a data volume to repeat a scenario.

## Risks and retrospective

Reload/later-login persistence is intentionally exercised with008/009; this ticket
does not claim those future journeys. Administrator and academic delivery remain
later tickets. EXT-01/EXT-02 stay unresolved. No Git/deployment/data destruction.

Use numeric code-point fixtures for invalid scalar inputs across JSON parsers.
Clear PostgreSQL statistics snapshots when observing a waiter inside a held
transaction; do not weaken the actual lock assertion. Shared fixture imports must
not make the product Docker build depend on test files outside its build context.
Review transaction placement as well as security behavior. Existing system checks
already catch URL-import failures; run them promptly after routing edits. No CI
guardrail is currently installed; wiring the established checks remains a delivery
improvement, not evidence that unexecuted CI has passed.

## VS-02 vertical-slice checkpoint

006/007 implement real registration verification, atomic matching accounts/profiles and scoped browser-session replacement, restricted account reads, owned name completion/editing and backend-protected role dashboards. Actual final305 PostgreSQL/backend,6Chromium,4Firefox/WebKit,46frontend-unit and82overlappinghost checks passed; type/build/OpenAPI passed. Earlier006 targeted/broader results and all red history remain linked separately, not summed.

Independent006 High replacement finding resolved with D18 approval and real regressions;006 smaller Medium findings and007 Medium module-boundary finding fixed/retested. Final007 Spec0 and Standards1fixed; small corrections implementer-reviewed. Updated architecture/activity/use-case contribution, generated OpenAPI, setup and genuine screenshots agree with this scope. No new007 schema; physical15-table record unchanged and no academic12-table claim. Remaining risks: retained revoked-cookie availability limitation; later008/009/010 login/restoration/logout; Admin and final44-set/delivery gates still pending. Retrospective lessons above apply. This slice completion is not formal academic phase acceptance.

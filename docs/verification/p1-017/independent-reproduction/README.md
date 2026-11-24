# P1-017 independent professor-procedure reproduction

Executed 2026-11-23 UTC by a separate Codex review context, with the same provider. This is automated procedure reproduction and limited screenshot inspection. No human/professor acceptance or whole-phase completion is claimed.

The existing isolated `professor-demo` environment at `http://localhost:8086` was already built, initialized, migrated, populated by earlier verification, and running. This review did not reproduce installation on a pristine host, dependency/browser downloads, image builds, initial zero-table migration, or startup from stopped services. Existing data, stores, secrets, limits and process state were preserved. The parent owns final restoration of other stacks. The review made a new UUID fixture rather than reusing a consumed grant.

## Actual results

| Procedure | Record | Observed result |
| --- | --- | --- |
| Repeat local preparation | `20261123-prepare-local.json` | Exit 0; existing configuration preserved |
| Compose configuration validation | `20261123-compose-config.json` | Exit 0 |
| New synthetic fixture with separate recovery authority | `20261123-prepare-fixture.json` | Exit 0; UUID `5bc96b07603c4263842812d3f77105f3` |
| Running service check | `20261123-service-state.json` | Exit 0; backend/frontend/gateway/PostgreSQL/Redis/Mailpit healthy; worker running |
| Source and operator-store isolation | `20261123-runtime-source-command.json`, `20261123-runtime-source-and-isolation.json` | Exit 0; 93 product Python files matched, zero mismatch; operator store absent from web and worker |
| Provision the new fixture through documented guarded operations command | `20261123-provision-new-fixture.json` | Exit 0 before browser execution |
| Exact documented three-file Chromium command, single worker | `20261123-three-file.json`, `20261123-three-file-runner.json` | Exit 1; 3 passed, 1 timed out, 0 skipped, 0 flaky; 1796750.793 ms total |
| Separate returning-Admin-only follow-up, same newly retained fixture | `20261123-returning-only.json`, `20261123-returning-only-runner.json` | Exit 0; 1 passed, 0 failed/skipped/flaky; 20794.499 ms total |

`20261123-identities.json` records SHA-256 identities of the guide, locks, browser configuration, test files and procedure scripts, plus the actual image IDs/digests for seven running services. Full actual commands, working directories, UTC dates, exit codes and meaningful output are in the command records. No Git action was used to identify the candidate.

The combined run passed controlled enrollment/password-reset/MFA-reset/old-authority rejection, then Athlete and Coach registration, completion, edits, persistence, independent login and logout. Each public case requested one registration OTP and one login OTP through real Mailpit. Four public OTP requests were intended and observed through passing cases; no additional public case, retry, counter clearing, policy change or factor bypass was performed. The returning-only follow-up used no public OTP.

The combined run's returning-Admin case began at `2026-11-23T09:35:59.378Z` and reported duration 1769394 ms, although its declared timeout is 75000 ms. The runner reported a timeout and a secondary `page.goto: Target page, context or browser has been closed` from cleanup. The exact original failing stage and the cause of the wall-clock gap are unobserved. Do not replace this failed command with the subsequent passing result. The bounded returning-only run subsequently verified password-only denial, a natural fresh authenticator step, permitted accounts, protected schema/Swagger and logout using the same retained new private material.

## Guide and harness observations

1. The guide says the three files execute recovery, returning Admin, then public journeys. Actual execution was recovery, public Athlete, public Coach, then returning Admin. Filename arguments are filters and did not establish the stated sequence. Recovery still preceded returning Admin in this observed run, so the retained material existed when needed. The guide should describe actual ordering guarantees or explicitly invoke dependent stages separately.
2. The returning test's `finally` navigation can throw after timeout closes the page and obscure the safe-stage error from its catch block. This review made no source change. The original safe stage cannot be inferred from the cleanup error.
3. The documented combined command did not pass unchanged on this run. The separately bounded returning-only command passed; a fully successful combined reproduction remains unestablished by this independent run.

The browser config had tracing off; `PLAYWRIGHT_NO_COPY_PROMPT=1` was set. The path normalization used PowerShell's literal single backslash replacement before the documented provisioning mount. Evidence and screenshots received unique destinations under this directory. The recovery test also wrote three UUID-bound safe command/layout files to its fixed parent directory; copies are retained here without removing the originals.

## Real screenshots and visual inspection

Fifteen screenshots came from the combined run: two safe factor-required states, three recovered read-only Admin widths, and five views for each public role. The follow-up added one permitted-Swagger screenshot. They are under `screenshots/20261123/` and `screenshots/20261123-returning-only/`.

The reviewer visually inspected `screenshots/20261123/chromium/coach-dashboard-360.png` and `screenshots/20261123/chromium/recovered-read-only-360.png`. The former shows the real Persian RTL Coach dashboard, mixed-direction synthetic email, verified email, unverified coach status and profile link. The latter shows the real recovered read-only Admin list and its mobile filters; long emails are clipped within the narrow table region. These observations are distinct from the automated no-document-overflow checks. Other screenshots were captured by the actual runner but are not claimed individually visually reviewed here. Secret-bearing enrollment/password/code presentations were not screenshotted or copied into evidence.

Private credentials, grants, TOTP material and recovery codes remain only in the new private fixture/access files under `.local/professor-demo`. They are excluded from these records. EXT-01 and EXT-02 remain unresolved. This result is evidence input for P1-017; it does not complete P1-018/P1-019 or the phase delivery gate.

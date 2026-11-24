# P1-009 verification

P1-009 and VS-03 are complete within approved scope. Source/backup and restored-origin records identify this uncommitted checkpoint. The approved Q27 Option A remains non-rotating, with PostgreSQL authority, five-minute access maximum and unchanged 24-hour absolute session expiry. D18 route/cookie rules remain unchanged. Phase1 is incomplete; EXT-01/EXT-02 remain unresolved.

## Observed progress

- Cookie refresh endpoint: `red-refresh.json` records two real404 failures; `green-refresh.json` records two passes for both public roles.
- Reload browser: `red-reload-browser.json` records missing restored account; `green-reload-browser.json` passes the real CSRF→refresh→me sequence, persisted profile, unchanged cookie/expiry and empty localStorage/sessionStorage/IndexedDB.
- Unavailable/retry: `red-unavailable-retry-browser.json` fails for the missing retry button; `green-unavailable-retry-browser.json` passes after the Context/reducer and retry UI.
- Anonymous routing: `red-anonymous-browser.json` fails to leave the private route; `green-anonymous-browser.json` passes sign-in navigation without account content.
- Expired access: `red-expired-access-browser.json` and `red-expired-access-observed-browser.json` expose missing refresh. The first used an immediate assertion while navigation could still be in flight; the second waits for the observable request count. `green-expired-access-browser.json` then failed because an unfinished initial dashboard read polluted the reload measurement; awaiting initial account rendering corrected this test timing. `green-expired-access-browser-retry.json` passes two browser cases.
- Bounded retry: `red-bounded-retry-browser.json` fails to navigate to sign-in; `green-bounded-retry-browser.json` passes two cases after mapping terminal401 responses to sign-in.
- CSRF reacquisition: `red-csrf-reacquisition-browser.json` fails; the first green attempt still exceeded the five-second navigation assertion under load. `green-csrf-reacquisition-retry-browser.json` observes two refresh requests and succeeds within the bounded network budget. `browser-restoration-states.json` passes four cases, including repeated CSRF failure stopping after two requests.
- PostgreSQL/security: `refresh-security-initial.json/xml` records12passes and one invalid Administrator fixture rejected by existing constraints. The fixture now uses the valid staff/hash combination. `refresh-security-races.json/xml` passes all16, including cookie-only proof, CSRF, malformed/unknown/missing/expired/revoked/inactive/ineligible state, absolute expiry/JWT cap, no row writes/cookie rotation, dependency outages, D18 isolation and both Session-row lock orders. A JWT minted before replacement cannot authorize afterward.
- Type checking passed in `typecheck-initial.json`, `typecheck-provider.json`, `typecheck-expiry.json`.
- The expanded concurrent read/save browser case timed out in `browser-single-flight.json`; `browser-single-flight-diagnostic.json` passed after changing the response observation to report non401 failure status/network failure instead of waiting indefinitely for200. Final production/Firefox/WebKit runs below all pass the same concurrent behavior. The first timeout remains visible and is not counted as a pass.

Each JSON wrapper retains its exact command, UTC timestamps, working directory, exit code and actual stdout/stderr. Browser fault cases intercept specific responses; normal registration, SMTP delivery, profile persistence and successful refresh use the actual shared-origin Django/PostgreSQL application. They do not prove every live service outage or production deployment.

## Final executed verification

| Verification | Actual result | Evidence |
| --- | --- | --- |
| Full isolated PostgreSQL/backend/security regression | **387 passed**,243.21s;0failed/skipped | `backend-full.json/xml` |
| Focused refresh/security/races (overlaps full suite) | **16 passed**,40.52s | `refresh-security-races.json/xml` |
| Host regression (overlaps backend checks) | **87 passed**,36.83s | `host-regression.json/xml` |
| Frontend unit | **46 passed** | `frontend-unit.json` |
| Type checking | Passed, including final source and review cleanup | `typecheck-final-source.json`, earlier records retained |
| Production frontend build/type check | Passed, Next9static routes | `build-frontend.json` |
| Backend/worker/operations/TLS image builds | Passed | `build-backend.json`, `build-worker-operations.json`, `build-tls-runtime.json` |
| Production Chromium public/restoration regressions | **11 passed,1 skipped** in31.5s. The separate TLS-only test was deliberately not enabled in this HTTP run | `production-browser-regressions.json`, runnerJSON |
| Firefox/WebKit restoration regressions | **12 passed**,50.0s;6per browser | `cross-browser-regressions.json`, runnerJSON |
| Real local TLS Chromium | First failed `ERR_SSL_PROTOCOL_ERROR`; corrected only local Caddy automatic certificate loading; rerun **1 passed**,4.1s | `tls-browser.json`, `tls-gateway-correction.json`, `tls-browser-retry.json`, runnerJSON |
| Returning public Coach and Administrator regression | **2 passed**,57.5s. Actual password+TOTP enrollment/return, read-only Admin/docs/public isolation and public incomplete OTP login | `returning-public-admin-browser.json`, fixture provisioning record |
| OpenAPI host and actual Admin runtime | Both validation/fail-on-warning commands passed | `openapi-host-validation.json`, `openapi-runtime-validation.json`; retained `docs/api/phase-1-openapi.json` |
| Runtime source/isolation | **88 product Python files matched**,0mismatches; operator store absent from web/worker | `runtime-source-and-isolation.json` |
| Fresh independent reviews | Spec0confirmed findings; Standards0hard/1optional duplication cleanup addressed and browser/type reverified | [reviews.md](reviews.md) |

The Chromium and cross-browser cases verify both roles before/after completion, edited profile persistence, real request sequence, empty persistent stores, bounded CSRF/expired-access retries, unavailable/retry display, overlapping read/save single-flight, original D18/held-own-account regressions, and a held refresh discarded after peer replacement. They do not claim complete P1-011 cross-tab/PATCH/logout race coverage. Tests retain credentials only in private process memory; no credential values are assertion output.

TLS uses new guarded `fcp_tls_tests` volumes and a private Caddy CA. Actual HTTPS browser requests delivered the unchanged narrow Secure/HttpOnly/Strict/host-only refresh cookie only to its scoped route, never CSRF/me; missing CSRF was rejected. Credential and expiry remained unchanged after refresh. Browser certificate verification was explicitly disabled only for this test-local private CA; no machine trust root/public production deployment or production SMTP is claimed. Initial Caddy `auto_https off` disabled certificate loading despite the local issuer. It now uses `disable_redirects`; no application cookie/security requirement changed. The new empty database received all existing additive versioned migrations; no new009migration or existing-data reset occurred.

Production screenshots are actual8084Chromium in `screenshots/production`;360/768/1440checks passed with no horizontal overflow. The360Coach capture was visually inspected: readable Persian RTL, persisted identity and unverified credential status, no development widget or secret. Cross-browser screenshot names are shared by the test, so final images in `screenshots/cross-browser` are **WebKit**, overwriting that run's earlier Firefox captures; Firefox test results remain genuine, but no retained Firefox image is claimed. Returning-regression images have a distinct009directory, preserving013/008 evidence. `screenshots/tls/secure-restored-account.png` is the real local HTTPS view; it contains no cookie value, OTP or key.

## Runtime/resource record

Twelve idle application/probe containers and then the development frontend were temporarily stopped, as recorded in `stop-idle-app-processes.json` and `stop-development-frontend.json`, to stay within the1.938GiB Docker VM. All13received successful start commands in `restore-app-processes.json`. Data services and unrelated containers remained untouched.

Restoring all copies while also leaving the extra TLS apps running caused Docker CLI delays, TLS health timeouts and three initial origin probe timeouts in `restored-origins-initial.json`; do not count that probe as a successful restoration. The local TLS apps were stopped successfully (`stop-local-tls-apps-after-verification.json`) without touching data. With development frontend temporarily stopped again, TLS backend/frontend/gateway restarted for diagnosis; the unchanged actual HTTPS wget probe passed (`tls-health-final.json`). This was resource pressure, not evidence of a cookie/authentication failure. Final stop/restoration/origin status is recorded separately before closure. No Docker daemon/VM restart, memory-limit change, data cleanup or rate-limit bypass was used.

Final state: `tls-final-app-shutdown.json` records stopping the three diagnostic TLS apps; its worker was already stopped. `restore-development-frontend-final.json` confirms restart. `restored-origins-final.json` verifies **all five original origins8080–8084 return200/no-store**. Extra local TLS processes remain stopped until needed; every test/development/demo data service and all existing app/probe processes remain preserved. The Docker health status was still starting when inspected; only the actual successful HTTPS probe and browser results are claimed, not an observed healthy container status.

## Documentation, risks and retrospective

[Setup](../../setup/p1-009.md), [architecture/activity and use-case contribution](../../architecture/p1-009-session-restoration.md), actual OpenAPI, ticket and progress/checklist annotations describe this scope. All44approved requirement mappings must remain unchanged; final mapping/source/checkpoint records identify the uncommitted state. Complete academic SRS/diagrams/ERDs/report/demo/manifest remain later delivery tickets.

Independent review suggested a small shared network-budget helper, which removed duplicated cancellation policy without changing authorization lifetimes. The reviewer-identified held-refresh coverage gap was added and passed on the rebuilt runtime; full held-PATCH/logout matrices remain P1-011. Small post-review helper/test/config/documentation corrections were implementer-reviewed; no independent retest/recheck is invented.

Useful lessons: wait for actual initial account rendering before measuring reload requests; assert both successful and failed responses so a test does not hide a real non200 behind an unconditional wait; keep failure history; build/generate schema from the exact runtime; run full DB suites and cold browser/build work sequentially. The resource budget also applies when restoring idle copies: shut down a finished extra TLS test application's processes before restoring the development frontend. Keep persistent data services untouched. Existing type/unit/build checks were used; no speculative CI provider, hooks or generic request framework was added.

Remaining risk: Q27-A copied credentials can be reused until expiry/revocation, with no theft/reuse detection or automatic OAuth conformance. Memory-only tokens still require XSS defenses. Local private-CA TLS does not prove public deployment/provider delivery. Logout010, cross-tab/race011, recovery014/015 and final academic gates remain incomplete; EXT-01/02 are unresolved. No commit/branch/tag/merge/push/publish/deploy was performed.

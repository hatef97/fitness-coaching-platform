# P1-008 verification checkpoint

P1-008 is complete within scope. The interrupted runtime state below is
historical. Reduced-load full regression, sequential builds, production-mode
public/Admin browser regressions and all4WebKit reruns passed. All temporarily
stopped processes were restored; all5origins returned200/no-store.
Phase1 is incomplete; EXT-01/EXT-02 remain unresolved.
Execution UTC2026-11-22, local Tehran2026-11-23. No Git/deployment action or
existing data reset occurred. Baseline is the uncommitted013 source manifest;
review-source-hashes.json identifies the reviewed source snapshot.

| Actual check | Outcome | Retained evidence |
| --- | --- | --- |
| Fresh-login tracer, both roles |2 failed, missing login verification404 | red-fresh-login.json/xml |
| Separate login API implementation |2 passed | green-fresh-login.json/xml |
| First browser invocation |1 failed at missing email field: preexisting development frontend had stopped;3 did not run | red-browser-login.json and runner |
| Restart existing frontend, retry |1 timed out during existing completion navigation;3 did not run | red-browser-login-retry.json and runner |
| Corrected60s browser budget |1 failed at missing login code form;3 did not run | red-browser-login-form.json and runner |
| Integrated login form |4 passed: both roles, complete/incomplete, fresh contexts, original identity/name/status and360/768/1440 screenshots | green-browser-login.json and runner |
| Cookie/revocation browser |1 passed: actual old cookie on new login route and previous JWT401 | login-cookie-browser.json and runner |
| Expanded API/PostgreSQL controls |14 passed | expanded-login-security.json/xml |
| Expanded concurrent/decoy/override checks |19 passed | expanded-login-concurrency.json/xml |
| Host contract/security/configuration/pure |87 passed | host-regression.json/xml |
| Frontend unit |46 passed | frontend-unit.json |
| Initial typecheck |passed | typecheck-initial.json |
| Full backend/PostgreSQL |interrupted under unresponsive engine; no test counts/outcome available; CLI cancelled | final-backend.json |
| Integrated Docker build |cancelled after engine became unresponsive; no successful artifact claimed | build-integrated-runtime.json; build-cancellation.json |
| Host production Next.js build |passed, all9 static pages generated; does not establish Docker/runtime integration | production-build-host.json |
| OpenAPI host generation/validation |passed with fail-on-warning; actual login200/registration201 schema retained | openapi-host-generation.json; ../../api/phase-1-openapi.json |
| Runtime OpenAPI invocation |cancelled while engine unresponsive; host generation above resolved retained documentation gap | openapi-generation.json |
| Docker health and application restoration |engine info timed out12s; restoration timed out25s; all5origins timed out3s each | docker-engine-health.json; restore-app-processes-attempt.json; current-origins-attempt.json |
| Engine recovery after build cancellation |engine info returned20.10.17;13processes started;5origins200/no-store; no prior test_runner remained active | docker-engine-final-check.json; restore-app-processes-recovered.json; recovered-origins.json |
| Full-suite retry with all applications running |369 passed/1failed: existing private mail-worker subprocess did not finish guarded startup within30s | final-backend-retry.json/xml |
| Firefox/WebKit run during full-suite load |5 passed/3 failed:4Firefox+1WebKit passed; WebKit registration navigation/mailwait failures | cross-browser-login.json and runner |
| Reduced-load verification |12idleapp/probe processes stopped successfully; data services remain running; full-suite rerun running alone | stop-idle-for-sequential-verification.json; final-backend-isolated-load.json/xml when settled |
| Reduced-load full backend/PostgreSQL |370 passed,0failures/errors/skips,196.71s, after helper correction | final-backend-isolated-load.json/xml |
| Sequential backend image |passed; image3a38c572c394b16d84fae27fc8a16024eab70083fb05f2424905a429e069901b | build-backend-sequential.json |
| Sequential frontend image |type/build passed; imageb9a9ffcc0f594fdb1c149b56b07c3128be99f866797cc5c09d677a9e67237237 | build-frontend-sequential.json |
| Matching operations/mail-worker image and8084app update |passed; existing data services remained running, no migration/schema change | build-worker-operations-sequential.json; start-integrated-runtime.json |
| Runtime product source/isolation |87Python files matched,0mismatch; no operator store in web/worker | runtime-inspection.json; runtime-source-and-isolation.json |
| Production-mode public Chromium |11 passed: registration/replacement/peer-response/profile plus5login journeys | production-public-browser.json and runner |
| Returning Administrator regression |1 passed using newly provisioned synthetic fixture;013screenshots preserved | provision-regression-administrator.json; administrator-browser-regression.json and runner |
| Runtime OpenAPI generation |passed fail-on-warning, actual8084schema retained | openapi-runtime-generation.json; ../../api/phase-1-openapi.json |
| Final focused login/security |20 passed including1late Secure-cookie response case not in370collection | final-focused-cookie-security.json/xml |
| Final browser-harness typecheck |passed | typecheck-browser-final.json |
| WebKit reduced-load rerun after natural throttle-window expiry |4 passed, including all3previously failing journeys; no limit reset/bypass | webkit-login-retry.json and runner |
| Final process restoration/origins |all12idleapps/probes started; developmentfrontend restored separately; all5origins200/no-store | restore-idle-app-processes-final.json; restore-development-frontend-after-build.json; restored-origins-final.json |
| Known private-fixture plaintext scan |66text evidence files against11unique known synthetic values,0leaks; limited scope/noOCR | private-fixture-secrecy.json |

Counts overlap. JSON records retain exact command/cwd/UTC/stdout/stderr/exit;
JUnit and browser runner JSON retain actual case results. API tests use the
guarded disposable PostgreSQL `test_fcp_identity`; browser runs above used
development8080 and synthetic unique accounts, no demo/production identity.
The HTTPS-forwarded Django API response check verifies Secure/HttpOnly/Strict/
host-only/narrow Path cookies; it is not an actual browser TLS deployment test.
Production-mode8084means the built Next application with the local Administration
settings wrapper, not a live deployed HTTPS service. No migration is introduced.
Never count the two early runtime/time-budget
failures as feature reds; the later missing form is the actual UI red.

## Standards

Fresh independent source review:0 hard violations,1 Low possible Duplicated
Code smell for repeated failure-counter/terminal-invalidation sequence in
registration/login. Implementer extracted a shared private helper; full backend
regression later passed370checks, plus20focusedchecks including the late cookie
case. No independently executed tests or
Git content diff were claimed. The small helper correction is implementer-reviewed.

## Spec

Fresh independent source review:1 Medium completion gap, retained OpenAPI still
missing login verification; ticket/evidence documentation also pending. No wrong
implementation or scope creep confirmed. Host regeneration/validation and
documentation reconciliation resolved the retained schema gap. Review was
source-only, not independent execution; that documentation correction was
implementer-verified, without a claimed independent re-review.

Summary: Standards0 hard/1Low maintainability corrected; Spec1Medium documentation
gap corrected. No unresolved Critical/High finding. The late cookie test,
additional browser assertions/screenshot destinations and single Admin harness
destination change were implementer-reviewed; no independent re-review is claimed.

## Remaining work and risks

There is no remaining008runtime blocker. Recovery, full post-helper370checks,
20focused checks, sequential builds, runtime source comparison, integrated
browser regressions and final process restoration are verified. The interrupted
attempts and earlier worker/WebKit failures remain in the table. Reduced-load
reruns passed without changing security parameters, suppressing checks or
resetting rate limits. Memory/resource contention is the suspected cause, not a
proven kernel-level diagnosis; no daemon/VM restart was performed. All existing
data services/volumes were preserved, and no Git operation occurred.

The8084integrated backend/operations/worker image is
`sha256:3a38c572c394b16d84fae27fc8a16024eab70083fb05f2424905a429e069901b`;
frontend is `sha256:b9a9ffcc0f594fdb1c149b56b07c3128be99f866797cc5c09d677a9e67237237`.
Development8080has live source; other8081/8082/8083stacks retain earlier artifacts
and schemas. No schema migration is needed for008. Runtime-source inspection
excludes tests and identifies87product Python files; the late cookie test is
host/test-runner source, not a production behavior change.

Screenshots under `screenshots/production` are from the final8084Chromium run;
rootChromium/Firefox/WebKit directories are earlier development8080captures.
`screenshots/webkit-retry/webkit` is the final reduced-load development rerun.
Admin regression images use their own008directory, preserving013evidence.
Blank OTP input screenshots contain no code; no secret screen was republished.

Refresh/reload restoration remains009; logout010.
No recovery bypass, rotation or reuse detection is added. Copied active refresh
proof remains usable under approved Q27-A until expiry/revocation; stale revoked
proof always fails closed. Formal phase/academic acceptance remains separate.

## Retrospective and continuation

The real API tracer and later browser form red distinguished a missing feature
from a stopped frontend and a cold-build time-budget failure. Retain those
different failure causes explicitly. Independent review caught retained-schema
drift before closure; fail-on-warning schema generation now records the actual
login contract. The shared failure-counter helper reduces security-policy drift.

On the1.938GiBDocker VM, run full DB suites and Next production builds sequentially;
concurrent runs coincided with Docker unavailability and timing failures. Host-only
type/unit/schema/build checks remained available and provided useful evidence,
but cannot replace PostgreSQL or integrated runtime acceptance. The subsequent
reduced-load suite/build/browser reruns passed.008is complete;VS-03stillrequires009.
No CI/provider/hook was added as a speculative process change. Resume009implementation.

Recovery lesson: stop idle application copies before memory-intensive verification,
and separate cold browser runs from cumulative DB suites as well as Docker builds.
The subsequent reduced-load run passed, including the same worker-startup check,
without increasing security timeouts or suppressing failing checks.
The command recorder currently buffers output until exit; future evidence-tooling
work should consider streaming the same captured output so long runs expose useful
progress without a second log query. Existing type/unit/build commands were used;
no duplicate check framework or CI provider was introduced here.

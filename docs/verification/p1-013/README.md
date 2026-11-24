# P1-013 and VS-05 verification checkpoint

P1-013 and VS-05 are complete within their scopes. Execution records use
UTC2026-11-22 (local Tehran date may be23).
Phase1 remains incomplete; EXT-01/EXT-02 remain unresolved.

| Actual check | Outcome | Retained command/output |
| --- | --- | --- |
| Initial returning tracer |1 failed: test helper incorrectly GETted POST-only logout | red-returning-read-only.json/xml |
| Corrected tracer |1 failed: read-only account route404 | red-returning-read-only-retry.json/xml |
| First model registration |1 failed: AdminSite URL filter assumed all patterns had a name | green-returning-read-only.json/xml |
| First audit red invocation |1 failed at same URLResolver issue before audit behavior | red-login-audit-atomicity.json/xml |
| URLResolver correction |1 read-only return passed/1 audit-failure case failed302 instead503 | green-read-only-and-red-audit.json/xml |
| Atomic TOTP/audit service |2 passed | green-returning-audit.json/xml |
| Missing protected docs |7 passed/1 failed404 | red-auxiliary-docs-and-permissions.json/xml |
| Protected docs/returning/full gate |46 passed | green-auxiliary-docs-and-permissions.json/xml |
| Shared password/device limits and DB outage |50 passed | expanded-admin-security.json/xml |
| Hidden-field filter oracle |3 failed: Django default lookup policy returned200 | red-hidden-field-filter.json/xml |
| Explicit filter allowlist |15 focused passed | green-hidden-field-filter.json/xml |
| Independent reviews |Spec0; Standards0 confirmed findings | review-source-manifest.json; review notes below |
| Real Chromium returning journey |1 passed | returning-browser.json and runner |
| Responsive returning journey |1 passed,360/768/1440 screenshots; no page overflow | responsive-returning-browser.json and runner |
| Public registration/replacement/profile regressions |6 passed | public-browser-regression.json and runner |
| Host contract/security/configuration/pure |87 passed | host-contract-security.json/xml |
| Final backend/PostgreSQL |349 passed,0 failures/errors/skips,308.65s | final-backend.json/xml |
| Final focused security, including two checks added after full-suite collection |17 passed; actual Secure/HttpOnly/Strict scoped cookie response and visible-filter usability verified | final-focused-security.json/xml |
| Typecheck including new browser tests |passed, including responsive update | typecheck.json; final-typecheck.json |
| Runtime build/source/store isolation |build passed;87 product Python files matched/0 mismatches; no operator store in web/worker | build-returning-admin-stack.json; runtime-inspection.json; runtime-source-and-isolation.json |
| OpenAPI generation |validated, zero warnings | openapi-generation.json; ../../api/phase-1-openapi.json |
| Known private-fixture plaintext scan |114 text evidence files checked against9 unique known passwords/operator credentials/grants,0 leaks | private-fixture-secrecy.json |

Counts overlap. Unique JSON records contain command/cwd/UTC/output/exit code;
runner XML/JSON identifies actual cases. Isolated PostgreSQL/Redis tests use
guarded disposable test_fcp_identity; browser tests use fcp_admin_tests at8084.
No other environment database is a pytest target. No data/volume reset,
secret/limiter clearing or Git/deployment operation occurred.

The real browser journey starts with a newly provisioned synthetic identity,
performs controlled password/grant/QR/TOTP enrollment, signs out, signs in again,
rejects replay of the enrollment code, waits for a real fresh timestep, reaches
read-only accounts/protected docs, rejects mutation/public-API cookie fallback,
then signs out and checks that the retained old cookie is rejected. It uses
django-otp through a private stdin/stdout pipe, not custom test cryptography or
an application bypass. Private input errors and automatic failure DOM are suppressed.
Retained account/logout screenshots contain synthetic data and no MFA material.
The012 initial-code screenshots are explicitly masked, not ordinary secret output.

Product Next.js source/lock/image is unchanged from012, whose production build,
46 unit tests and advisory audit passed.013 runs typecheck on its new browser code
and real public frontend regressions; it does not invent a new Next build/unit
execution. The backend runtime was rebuilt for013. No new migration/dependency
was needed; the actual physical schema remains the18-table012 snapshot.

## Review and defect resolution

Fresh independent reviewers `/root/p1013_spec_review` and
`/root/p1013_standards_review` each reported zero confirmed actionable findings.
They reviewed current nine-file source against the approved specification and
retained012 hashes. This was source-level review, not a Git/content diff or
independent test execution. Standards found no actionable smell. Spec identified
the pending evidence/documentation closure separately. Current product hashes
matched the review manifest. Later secure-cookie/visible-filter tests, responsive
browser assertions and configurable evidence utility changes are implementer-reviewed;
no independent review of those small testing changes is claimed.

Implementation-stage source inspection found the inherited Admin hidden-field
lookup oracle. The three real red HTTP tests reproduced it; the narrow whitelist
fix passed before independent review. Only category/activity lookups remain exposed.
The initial audit-failure red and green prove acceptance cannot consume a TOTP
step when its success audit cannot persist. Earlier harness/URLResolver failures
are retained and not mislabeled as that audit regression.

## Remaining work and limits

The late secure-cookie response and visible-filter checks passed in the final
17-test focused run. They were added after the349-test full-suite collection;
no single351-test full run is claimed. All current checks were actually executed.
Existing development/demo/test/gateway origins preserve earlier schemas/artifacts;
only new isolated8084 runs this Administration profile. No live HTTPS deployment
or external authentication provider is claimed. Cookie/CSRF security is exercised
in configured secure-mode HTTP tests; TLS deployment remains outside authorization.

Lost initial recovery presentation still requires controlled015 recovery;014
emergency authentication is not implemented. Neither scoped VS-05 delivery nor
these tests establish all44 scenario sets, academic12-table compliance, complete
release/report/demo gates or professor acceptance.

## VS-05 retrospective contribution

The complete initial/return journey belongs in a real shared-origin browser seam;
private URLConf tests alone can miss routing integration. Django's read-only
form settings do not restrict its default filter lookup surface, so privileged
projections require an explicit lookup policy. Keep TOTP consumption and its
audit in the same transaction. Preserve existing framework session/security
machinery while checking the application's stricter epochs, timeouts and
permissions on auxiliary routes too. Current local verification commands execute
the available infrastructure checks; an external CI service remains unconfigured.
No installed skill, global instruction, Git hook or CI host was modified.

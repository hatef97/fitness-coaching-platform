# P1-012 verification checkpoint

P1-012 is complete within its scope on2026-11-22;
Phase1 remains incomplete. EXT-01/EXT-02 remain unresolved. No Git release or
publication is established.

| Actual check | Outcome | Retained command/output |
| --- | --- | --- |
| Absent provisioning command |1 failed | red-provisioning.json/xml |
| First authorized provisioning |1 passed | green-provisioning.json/xml |
| Generic password-command bypass |1 failed, exposed wrong command precedence | red-password-command-bypass.json/xml |
| Command precedence/operator denials |5 passed | provisioning-authority-and-command-gates.json/xml |
| Missing enrollment route |1 failed | red-enrollment.json/xml |
| First enrollment implementation run |1 failed, test used unsupported django-otp argument | green-enrollment.json/xml |
| Corrected test-library call |1 passed | green-enrollment-retry.json/xml |
| Invalid grants/CSRF/key loss/epochs/concurrent confirmation |17 passed, includes provisioning tests | enrollment-security.json/xml |
| Absent operations overlay |1 failed | red-operations-isolation.json |
| Restricted operations profile |1 passed | green-operations-isolation.json |
| Expanded provisioning failures/preservation |24 passed | provisioning-security-expanded.json/xml |
| Additive PostgreSQL migration rehearsal |passed,18 actual tables | additive-migration-rehearsal.json |
| Schema/runtime rights first invocation |failed before Django setup: missing script PYTHONPATH | schema-and-audit-rights.json |
| Corrected inspection invocation |passed; runtime audit UPDATE/DELETE/TRUNCATE and DDL denied | schema-and-audit-rights-retry.json; schema.json |
| New isolated browser-stack migrations |passed, no existing environment reset | admin-stack-migrations.json |
| Shared-origin browser integration red |1 failed: enabled profile still reached catch-all denial | red-browser.json |
| getpass echo fallback red |1 failed before input guard | red-hidden-terminal.json/xml |
| Hidden-input correction |1 passed | green-hidden-terminal.json/xml |
| Enrollment/privacy/audit rollback and provisioning |28 passed | enrollment-privacy-atomicity.json/xml |
| Deployed wrapper/operations configuration |2 passed | production-wrapper-security.json |
| Real Chromium enrollment |1 passed | green-browser.json |
| Public journeys on new shared-origin stack |6 passed | public-browser-regression.json and runner |
| Broader host checks initial |86 passed/1 failed: stale allowlist omitted approved006 JWT key | host-contract-security.json/xml |
| Updated exact allowlist/isolated profile preservation |87 passed | host-contract-security-retry.json/xml |
| Frontend unit |46 passed (runner) | frontend-unit.json and runner |
| Backend dependency advisory audit |no known vulnerabilities reported, includes segno1.6.6 | dependency-audit.json |
| Runtime source and mount isolation |85 product Python files matched,0 mismatches; operator store absent from web/worker | runtime-inspection.json; runtime-source-and-isolation.json |
| Next production build/typecheck |passed in isolated stack build | build-admin-stack.json |
| Generated OpenAPI |validated, zero warnings | openapi-generation.json; ../../api/phase-1-openapi.json |
| Final backend/PostgreSQL regression |334 passed, zero failures/errors/skips,228.02s | final-backend.json/xml |
| Final uniquely recorded Chromium enrollment and both-role profile regression |3 passed | final-browser.json and runner |
| Restored existing processes/shared origins |all twelve processes restored;8080–8084 CSRF200/no-store | restore-idle-app-processes.json; restored-origins.json |

Counts overlap; they are not additive totals. Unique JSON records contain actual
commands, UTC timestamps, cwd, exit code and raw output. PostgreSQL tests use only
the guarded disposable `test_fcp_identity`; migration rehearsal uses separately
marked `test_fcp_migrations`. No parallel pytest database suites are intended.
Browser integration uses `fcp_admin_tests` through http://localhost:8084, real
Django/Next/PostgreSQL/Redis and local QR generation. Initial browser JSON runner
output was overwritten by the following public run because the config hardcoded
its filename; its exact list output remains in green-browser.json. The reporter
now honors the explicit evidence destination; the fresh final enrollment run is
recorded separately and passed. Public-regression runner was copied from its
actual runner output immediately after that run.

Private synthetic fixture preparation/provisioning is under tests/e2e and mounted
only into a one-shot operations container. It replaces terminal input at the test
boundary, calls the real authorized command, and writes private state under
ignored `.local/admin-tests`. No fixture route enters the application. Actual
browser actions submit password/grant/CSRF and a django-otp authenticator code.
Trace and failure DOM collection are disabled for private enrollment. Errors are
sanitized; QR/manual secrets/recovery lists are masked in retained screenshots.
No plaintext material is copied into this evidence directory.

## Independent review and corrections

Fresh independent Spec reviewer `/root/p1012_spec_review` found:

- High: enabled Administration settings still used config.urls's unconditional
  denial catch-all. Fixed by conditionally including actual Administration routes;
  ordinary profiles retain denial. Real browser red then green retained.
- Medium: bare getpass permits echoed fallback when terminal control is unavailable.
  Added shared hidden_input warning-to-error guard, applied to command and host
  setup. A failed prompt records an unverified claim rather than a verified actor.
  Real operator-boundary red then green retained.

The reviewer found no additional confirmed grant/crypto/locking/recovery-presentation
or scope defects. Read-only review; no independent test execution.

Fresh independent Standards reviewer `/root/p1012_standards_review` reported
zero documented-standard/security breaches and zero actionable smell findings.
It inspected boundaries, audit restrictions, privacy filtering and actual private
Windows ACLs; no database execution. Review-source-manifest.json identifies the
reviewed inventory against retained007 hashes, not a Git content diff. Some
baseline-absent preexisting files appear in that inventory; reviewer briefs
explicitly excluded them. Small corrections and subsequent test/reporting changes
are implementer-reviewed, with affected checks rerun. No fresh independent re-review
of those small corrections is claimed.

## Remaining verification and delivery

Final cumulative backend and uniquely recorded browser checks passed. The twelve
temporarily stopped idle demo/test/gateway-test application/probe containers were
restored and all five origins verified200 with private/no-store responses. All databases,
Redis and mail data services remain preserved. Existing development/demo/test/
gateway databases have not received012 migrations or Administrator settings.
Only the new admin-tests database and isolated rehearsal have the18-table schema.

Initial code presentation cannot be reconstructed after loss; controlled recovery
is P1-015. Returning login is P1-013, emergency-code authentication is P1-014.
Scoped evidence does not establish all44 acceptance sets, complete academic
artifacts, deployed HTTPS, formal professor acceptance or12-table compliance.

## Retrospective contribution

Review and the real shared-origin tracer caught routing that a private URLConf
fixture could conceal. Preserve both seams. Treat getpass echo fallback as an
explicit failure, not a hidden-input guarantee. The existing infrastructure suite
was outside the prior routine host command and held a stale JWT-key allowlist;
it is now included in the broader executed host check. Report paths must be
configurable before rerunning a historical screenshot producer. The reporter
previously ignored its intended environment override; current runner/screenshot
destinations are explicit and checked. No Git hook, installed skill change or
CI-host setup is introduced without its own authorized scope. The local runner
remains reproducible; an external CI service is not configured.

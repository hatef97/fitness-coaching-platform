# P1-003 executed verification

Executed 2026-11-22 Asia/Tehran (UTC records show 2026-11-21). This completes only
the encrypted Device/full MFA-gate feasibility contribution. Phase 1 is incomplete;
no complete Administrator provisioning/enrollment/recovery journey, cumulative
acceptance set or professor acceptance is claimed. Application Admin stays denied.

## Actual results

| Check | Actual outcome | Evidence |
| --- | --- | --- |
| Final isolated PostgreSQL/Redis + backend regression | 131 passed, zero failures/errors/skips | [command/output](final-postgresql.json), [JUnit](final-postgresql.xml) |
| Included P1-003 checks | 38 cases including encrypted persistence, real Django sessions, auxiliary gate, permissions, replay/concurrent consumption, timeouts/versions, key/Redis failure, CSRF and exception-report secrecy | apps/admin_security/tests/test_gate.py; final JUnit |
| Host database-free/configuration regression | 53 passed, zero failures/errors/skips | [command/output](host-tests.json), [JUnit](host-tests.xml); overlaps container checks |
| Reporter fix focused regression | 1 passed after test-harness correction; included in final 131 | [command/output](reporter-regression-retry.json), [JUnit](reporter-regression-retry.xml) |
| Browser regression, isolated E2E | 7 passed, zero unexpected/skipped/flaky | [command](browser-test-command.json), [Playwright JSON](browser-test.json) |
| Browser regression, development and built demo | 7 passed each, zero unexpected/skipped/flaky | browser-development-command.json/browser-development.json and browser-demo-command.json/browser-demo.json |
| Frontend unit regression | 6 passed, zero failures/skips | [runner JSON](frontend-unit-results.json) |
| Explicit frontend type check | Passed | [command/output](frontend-typecheck.json) |
| Backend runtime build | Passed; 155 genuine static assets collected | runtime-build-test.json; development/demo reuse the same image |
| Dependency advisory audit | No known vulnerabilities reported | [audit](backend-audit.json) |
| Migration from preceding isolated rehearsal schema | Five additive framework/Device migrations applied; repeat was no-op | migrate-preceding-schema.json, migrate-repeat.json |
| Clean migrated test schema + drift/preservation | Passed in final PostgreSQL suite | final-postgresql.xml, accounts migration-preservation test |
| Physical schema/runtime authority | 11 tables; runtime DDL denied; rolled-back INSERT/SELECT allowed | [schema](schema.json) |

Browser checks use the real shared-origin shell and denied Admin in each
environment. MFA flows use real Django-rendered HTTP/session integration with
private fixtures, not a browser or an exposed enrollment bypass. No live HTTPS
deployment/provider delivery, manual professor demo or full phase acceptance was
executed. Real responsive shell screenshots are under screenshots/{test,
development,demo}; they contain no passwords/codes/QR material. No MFA-secret
screenshot is retained. Frontend sources/locks are unchanged; no new Next.js build
was necessary for this backend-only ticket.

## Reviews and corrections

Two independent Codex agents conducted source reviews: Standards/security and
Spec. No HEAD exists, so the installed skill's committed three-dot diff mode was
inapplicable; reviews used the current bounded source and baseline file hashes.
Neither reviewer edited files or executed the full suite.

- **Standards/security:** one confirmed High/P1 finding: custom auth views and
  secret-bearing frames lacked Django sensitive-data annotations, allowing
  unexpected exception reports to expose authentication material. Added sensitive
  POST/variable decorators to views, backend, secret helpers and verification.
  Reviewer confirmed POST filtering with a synthetic failure. Parent's real
  post-decryption database-failure reporter check passed in final verification.
  No other confirmed finding or demonstrated privilege/replay/throttle bypass.
- **Spec:** zero confirmed findings. Full operational enrollment/recovery remains
  correctly deferred. All required P1-003 outcomes have scoped evidence.
- No unresolved Critical/High finding remains in this review scope. This does not
  claim later journeys or the cumulative phase have passed review.

Installed implement/tdd/code-review/retro instructions were read and their
compatible practices applied directly. This runtime has no Skill invocation tool;
native Skill invocation is not claimed. User authorization overrides the skill's
automatic commit suggestion. No Git operation, publication or deployment occurred.

## Failed/intermediate checks retained

The first integration test failed because its URLConf did not exist (red-gate.xml).
Adding a model before its migration caused setup errors (green-gate.xml and
red-device.xml); generating the dependency-aware migration corrected them.
The initial Admin render then failed because the inherited template referenced a
removed password-change route; the restricted user-links template corrected it.
green-device-retry.xml records the first two passing integration checks.

The new Redis overlay initially used a nonexistent `8.10.3-bookworm` tag. It now
uses the previously approved/verified `8.10.3-alpine` image; no version downgrade.
Compose 2.7 recreated each backend but reported `no such service: postgres/redis`.
Starting each exact recreated container succeeded; browser runs confirm routing.
No volume or application data was reset, deleted or migrated.

The first reporter regression used a cleared Client exception attribute and
failed in the test harness. It now reads the response's exception tuple and passes.
The initial type-check command itself passed, but the recording helper's console
printing hit Windows cp1256 on a checkmark. Its JSON retained exit 0/output;
UTF-8 output was fixed and the recorded type check reran successfully. Intermediate
results are not counted as final passes.

## Source and reproduction

[Setup](../../setup/p1-003.md), [architecture](../../architecture/p1-003-administrator-gate.md),
[physical ERD](../../database/phase-1-physical-erd.md), baseline-hashes.json,
source-hashes.json and docker-environment.json identify this uncommitted checkpoint.
Command JSON records exact arguments, UTC times, environment working directory,
exit code and meaningful output. Database names are test_fcp_identity (fresh test
DB) and test_fcp_migrations (isolated additive rehearsal), never application DBs.
The marker/credential guards remain enabled. Locks pin Django 5.2.19, Python
3.14.10, django-otp 1.7.5 and cryptography 50.0.2. Redis 8.10.3/PostgreSQL 17.12
image identities are in environment.json. No commit/tag/source revision is invented.

## VS-00 retrospective

The early gate caught two real integration assumptions before enrollment work:
UUID IDs need a narrow django-otp loader, and removing recovery bypass routes also
requires removing their template links. Keep later enrollment/recovery on this
same Device/session path. Add exception-report secrecy checks as authentication
interfaces grow. Use the existing Alpine Redis tag and UTF-8 verification output
to avoid repeat setup failures. No CI/pre-commit execution guardrail is configured;
the reproducible local suites remain the current enforcement mechanism. A future
guardrail can reuse them without changing installed skills or Git history.

Remaining work: P1-004 onward, full provisioning/enrollment/recovery, public
authentication/profile/session journeys, cumulative evidence/academic artifacts.
EXT-01 and EXT-02 remain unresolved; VS-00 completion does not settle either.

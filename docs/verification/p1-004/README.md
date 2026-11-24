# P1-004 executed verification

P1-004 implements request-to-email only. Verification, account/session creation,
returning-user login and full cumulative acceptance remain later work. Phase 1
is incomplete; EXT-01/EXT-02 remain unresolved. Executed on 2026-11-22; exact UTC
timestamps and command output are in each command JSON. No Git action, deployment
or professor acceptance occurred.

## Results on delivered source

| Verification | Actual result | Evidence |
| --- | --- | --- |
| Final PostgreSQL/Redis/SMTP + backend regression | 159 passed, zero failures/errors/skips | [command](final-postgresql.json), [JUnit](final-postgresql.xml) |
| Host database-free/configuration regression | 55 passed, zero failures/errors/skips; overlaps container checks | [command](host-final-tests.json), [JUnit](host-final-tests.xml) |
| Focused final contract/CSRF correction | 5 passed; later included in final suites | green-contract.json/xml |
| Chromium integration, built isolated app | 14 passed | browser-test-command.json, browser-test.json |
| Chromium integration, development and built demo | 14 passed in each | browser-development-command.json/browser-development.json; browser-demo-command.json/browser-demo.json |
| Frontend unit regression | 6 passed, zero failures/skips | frontend-unit-command.json, frontend-unit.json |
| Type/build | Explicit host type check and real Node 24.22.3 Next production type/build passed; development served-page/browser checks passed | frontend-typecheck.json, build-local-test.json, build-development.json |
| Backend runtime/dependencies | Locked backend/worker builds passed; no known dependency vulnerabilities reported | rebuild-final-test.json, build-demo.json, backend-audit.json |
| Additive/repeated isolated migration and schema | New challenge migration applied; repeat no-op; actual schema/runtime DDL-denial probe passed | schema-migrate.json, schema-migrate-repeat.json, schema.json |
| OpenAPI | Generated OpenAPI 3.1 validation passed; actual Swagger/sidecar assets loaded through Caddy | openapi-generation.json, docs/api/phase-1-openapi.json, browser checks |
| Local application migration safety | Empty public-schema metadata preflight, external custom-format backups, additive migration in test/dev/demo | pre-migration-backups.json; initialize-*/migrate-*-application.json |
| Running isolated application observation | Zero Users, five sent challenges, zero retained mail ciphertext at observation time | e2e-no-user-observation.txt; scoped automated tests also assert no premature User |

The final container suite includes 26 P1-004 request/outbox cases. It uses real
isolated PostgreSQL, Redis and Mailpit, including both public roles, account-state
response matrix, Unicode/invalid input, role immutability, actual sixty-second
resend cooldown, expiry, bounded SMTP retries, encrypted payload erasure, leading
zeros, concurrent workers, CSRF/body limits and required dependency failures.
The real-time resend case waits 61 seconds rather than replacing Redis with a fake.
No full OTP verification or sign-in is claimed by these tests.

Browser checks exercise the real frontend/backend/worker/inbox through the shared
origin. Responsive form/shell screenshots at 360/768/1440 pixels are under
screenshots/{test,development,demo}. The mobile registration screenshot was also
visually inspected: Persian RTL labels, readable guidance and no horizontal
overflow. This is manual artifact inspection, separate from runner counts. Codes,
email bodies and secret enrollment material are not screenshot evidence.

## Independent review

Two fresh Codex agents independently reviewed bounded current source. No HEAD
exists; all repository files remain untracked, so this was source review using
baseline-hashes.json, not the skill's committed three-dot diff mode. Neither
reviewer edited code or ran the full suite.

- **Standards/security:** zero confirmed actionable findings. Accepted Admin,
  account and shared-secret/limiter sources were unchanged in P1-004.
- **Spec:** one confirmed Medium/P2 error-contract finding: malformed JSON parser
  exception detail was exposed under field_errors and promoted by the frontend.
  The parent reproduced it (red-parser-review-finding.json/xml), restricted field
  errors to serializer validation, and verified the Persian generic response.
  The regression passed in green-contract and both final suites.
- No unresolved Critical/High finding remains in this bounded review. Deeper
  forwarding-header/timing/delivery-fault work is P1-005, not a passed claim here.

Installed implement/tdd/code-review/retro practices were applied directly after
reading their files. The runtime has no Skill invocation tool; no native Skill
invocation or skill-authorized Git action is claimed.

## Intermediate failures and evidence limits

- Initial endpoint/form checks failed at the expected 404/missing label
  (red-request.json/xml and red-browser.json/red-browser-results.json).
- Initial mail checks failed before the worker command existed (red-mail). A
  subsequent check found no SMTP messages because Django's test harness changes
  the backend to locmem. Explicit real SMTP fixtures corrected that; green-mail-smtp
  and final integration runs observe real Mailpit receipt.
- Unknown-field validation initially raised a serializer shape error; the
  request-security run caught it. Returning a proper field-error mapping fixed it
  and the focused/final suites passed.
- Schema coverage initially omitted CSRF bootstrap (red-schema). It is now a
  documented real DRF operation with preserved explicit CSRF behavior.
- The first full browser run observed 13 passes and one failed test locator:
  Next's route announcer and the form both have role=alert. Restricting the locator
  to main corrected the test. Its raw failure JSON was accidentally overwritten
  when a preservation move used the wrong working-directory-relative path; this
  paragraph is an observation transcript, not fabricated raw runner output. The
  final full 14-pass raw command/runner records are retained. Future attempts use
  unique filenames.
- Compose 2.7 recreated services then returned no-such-service failures; Docker
  also intermittently returned i/o timeout. Exact retries/fallbacks are retained.
  Actual image IDs were inspected before final browser checks; old running images
  were not counted as final-source evidence. No volume/data reset was used.

## Reproduction and source identity

Use [setup](../../setup/p1-004.md),
[architecture/activity](../../architecture/p1-004-registration-request.md) and
[actual physical ERD](../../database/phase-1-physical-erd.md).
Command JSON retains arguments, timestamps, output, exit code and working directory.
source-hashes.json and image-identities.txt identify the uncommitted sources/builds;
baseline-hashes.json identifies the preceding checkpoint. Fresh test DB is
test_fcp_identity; additive rehearsal is test_fcp_migrations. Local application DBs
are fcp_test/fcp_development/fcp_demo and are not test-runner targets.

Pre-migration dumps are outside the repository under the recorded user-profile
backup directory. Archive listings/hashes were checked; no restoration or backup
encryption claim is made. Existing data/volumes/secret files were preserved.
Application Admin remains denied. No real external-provider delivery, public
deployment, live HTTPS, professor demonstration or complete acceptance set is
claimed. Local/report infrastructure verification does not establish those checks.

## Retrospective contribution

Real SMTP evidence caught a test-framework substitution that an in-memory outbox
assertion would have missed. Retain explicit transport configuration in integration
fixtures. Keep parser errors separate from supported field validation so raw
exception details never become product copy. Include CSRF bootstrap in API docs
as interfaces expand. Refresh generated static volumes additively after dependency
changes, inspect actual running image IDs after Docker errors, and allocate unique
evidence filenames before reruns. P1-005 completes VS-01; this ticket alone is not
a vertical-slice or academic phase acceptance.

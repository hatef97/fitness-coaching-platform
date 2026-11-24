# P1-005 / VS-01 executed checkpoint

Executed 2026-11-22 on local Windows/Docker, with synthetic identities only.
P1-005 is complete within its request/delivery/security scope. Public verification,
account creation and sessions are later tickets. Phase 1 remains incomplete.

## Actual verification

| Check | Observed result | Raw evidence |
| --- | --- | --- |
| Final PostgreSQL/container suite, including real Redis and SMTP | 190 passed; no failure/error/skip | final-postgresql.json / .xml |
| Database-independent host checks (overlap with container suite) | 62 passed | host-final-retention-tests.json / .xml |
| Frontend unit checks | 6 passed | frontend-unit-final-command.json, frontend-unit-final.json |
| Gateway Chromium journeys, including real eligible login email for both roles and delayed JavaScript | 22 passed | browser-gateway-final-command.json, browser-gateway-final.json |
| Development, demo, ordinary test Chromium regressions | 17 passed in each environment | browser-{development,demo,test}-final-command.json and corresponding runner JSON |
| Type checking and production frontend builds | passed | hydration-typecheck.json, hydration-build-{gateway,demo,test}.json |
| Current backend/worker image builds | passed | retention-build-{gateway,development,demo,test}.json |
| OpenAPI generation/validation | passed | openapi-generation.json; ../../api/phase-1-openapi.json (later working schema may include partial P1-006) |

The isolated integration database is test_fcp_identity in the guarded fcp-p1002-tests
cluster. No development/demo application data is reset. Host/container counts
overlap and are not summed. No dependency changed after P1-004's locked audits.
Each command JSON retains executable arguments, cwd, UTC timestamps, exit status
and captured output. XML and Playwright JSON are actual runner output.

The final real-gateway run is
[8b204eed050b4014819be2733fa2be8f](gateway/8b204eed050b4014819be2733fa2be8f/summary.json),
with backend image sha256:2df8220ed6e703e66e3aa0f89e3e98a4dc0ab32ae78cea28ede2157ebaef4f05.
Its command is gateway-current-source-command.json. It observed 36 generic 202
responses across six account states and two purposes; 30 synchronized calls gave
20 accepted/10 limited; six forged/conflicting header followups stayed limited;
another network peer was accepted and could not reach the private backend.
These network observations are separate from pytest/browser counts.

Three timing samples per state/purpose include a baseline and paused SMTP.
Raw distributions include a 234ms cold request; there is no constant-time or
invented latency-threshold claim. Mailpit is unpaused in the harness's finally
cleanup. Old limiter namespaces, inbox data and volumes are preserved.

Real TCP SMTP fault tests show no DB row lock is held across slow delivery,
HTTP issuance stays independent, and an interrupted worker's lease can be
reclaimed. The controlled receiver accepted duplicate mail after interruption;
delivery is not exactly once. Retry/expiry/payload-erasure and configurable
retention checks passed. Production provider credentials, sender/host/TLS/cookie
configuration and local-route exclusion were tested without a live provider.
No production delivery, deployment or HTTPS-hosting claim is made.

## Review and corrections

Independent fresh-context Codex reviews: Standards/security **0 confirmed**;
Spec **0 confirmed**. Reviewers examined source, not independently rerun tests.
An unborn Git HEAD prevents a committed diff; bounded source/hash baselines are
used. No Git mutation was performed.

Implementation tests exposed IPv4-mapped address buckets that differed from
IPv4 buckets; canonicalization now shares identity. A later development browser
run had 13 passes/one startup timeout. Delaying JavaScript then produced three
reproducible failures: enabled controls before handlers loaded. Controls now wait
for hydration; final browser runs above passed. Plan reconciliation also found
retention needed an operator setting: 0–86400 seconds, default 86400, applied only
to expired challenges. Two red/green cleanup cases and configuration-bound checks
passed. These late hydration/retention corrections received implementer source
review and executed regression tests, not an independent re-review.

Initial red tests, intermediate failed runs and earlier passing checkpoints remain
in this folder. The first spawned SMTP worker failed import/setup before Django
initialization; its import-safe target corrected the harness. One PowerShell
argument-construction attempt failed before Docker started; it is not an
application-test failure. Inline runtime-hash quoting also failed before source
inspection, then a streamed Python helper succeeded. Final raw results are not
replacements for those historical failures.

## Documentation, screenshots and retrospective

[Setup](../../setup/p1-005.md), [architecture/activity/security](../../architecture/p1-005-login-request-safeguards.md),
the actual OpenAPI, physical ERD, ticket and cumulative checklist are updated.
Safe real application images are in screenshots/gateway-final. No OTP/token or
private identity fixture is included in screenshots/evidence.

VS-01 lesson: compare actual container source/image identities after Compose
recreation; test startup before handlers load; use separate gateway peers and
namespaces instead of clearing rate state; exercise worker process interruption
against real SMTP rather than claiming exactly-once delivery. Configuration
retention must be checked against the approved plan before the checkpoint.

Remaining risks: small local timing sample; Redis restart persistence limits;
worker outage delays cleanup; duplicate SMTP acceptance remains possible; live
provider delivery is untested. EXT-01 and EXT-02 remain unresolved. Installed
implement/tdd/code-review/retro instructions were applied directly because this
runtime has no Skill invocation tool; native skill invocation is not claimed.

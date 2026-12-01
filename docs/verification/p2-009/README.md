# P2-009 ? response, frozen invoice and unpaid expiration

2026-12-01. Branch phase-2; source baseline50c4a0e5f4d6a4294b324b7f1d01ee161756545b plus reviewed P2-009 changes. P2-009 is complete after implementation, independent review/corrections, affected verification and durable reconciliation. All98 final Phase2 acceptance sets remain unverified. This is an S02 increment, not Phase2 completion or professor acceptance.

## Delivered scope

Associated Coach acceptance/rejection, Athlete withdrawal, reasoned accepted-unpaid cancellation, frozen Invoice projection and party-only financial history are integrated with real RTL detail pages. Acceptance commits one reserved slot/invoice/48h deadline; no charge or activation is claimed. Optional reason text is AEAD-encrypted and excluded from immutable audit. Same-key retry returns current authorized state without repeating effects.

The existing72h/48h policy and PostgreSQL clock remain authoritative after waits and at the guarded write. Equality expires permission. Effective reads/private authorization deny immediately; durable worker materialization uses the actual cutoff for closure/retention. Rejected-command rollback is followed by an idempotent separately committed expiration. Capacity reads exclude overdue reservations, and request/acceptance/capacity reduction share ordered unpaid materialization. Closed relationships revoke sharing and release reserved capacity once. A matching invoice is required by a deferred SQL constraint at acceptance commit.

Accepted eligibility loss is verified for Athlete/Coach deactivation, demo eligibility revocation and underage discovery; financial history survives. A new forward guard correction allows the existing nested eligibility transition to release occupancy at trigger depth3 while direct counter assignment/identity reassignment and runtime privilege bypass remain denied. No paid closure, checkout, ledger, provider, successful fulfillment, Coach release or file-storage adoption is implied. Primary confirmed-charge binding arrives in P2-010 after ProviderEvent exists.

## Executed verification

Counts below overlap; never sum them into a synthetic suite result.

| Evidence | Actual outcome and scope |
| --- | --- |
| [Restart invoice green](restart-invoice-green.json), [JUnit](restart-invoice-green.xml) |2 passed: acceptance/replay and SQL invoice immutability after runtime recovery |
| [Closure green](closure-green.json) |5 passed after3 observed missing-route failures in [closure red](closure-red.json) |
| [Expiry green](expiry-green.json) |8 passed after delayed-expiry materialization and worker failures reproduced in [expiry red](expiry-red.json) |
| [Contract corrected green](contract-corrected-green.json) |18 passed: deferred invoice association and existing SQL/concurrent capacity constraints. Earlier [contract green](contract-green.json) retained3 fixture failures caused by pending deferred events during test-only historical-time setup; flush constraints before restoring the fixture triggers |
| [Response boundaries](response-boundaries-corrected.json) |19 passed, including exact before/equality/after deadline policy, real gate wait, last-slot concurrent API acceptance and effective capacity reduction. Earlier [targeted run](s02-targeted-backend.json) had122 passes/2 fixture failures from plain Client omitting the existing gateway boundary; corrected with gateway_client, no security requirement weakened |
| [Broad runner XML](s02-backend-regressions.xml), [reconciliation](s02-backend-report-reconciliation.json), [wrapper limitation](s02-backend-cli-timeout.json) |703 tests,0failures,0errors,0skips in the actual runner report. CLI wrapper timed out at240s; XML records256.263s and the runner subsequently removed itself. CLI exit is unknown. This predates optional helper extraction and the later nested-eligibility correction; affected current-source tests are separate below |
| [Review-corrected domain tests](review-corrected-backend.json), [JUnit](review-corrected-backend.xml) |124 passed after the shared-expiry helper extraction |
| [Final response/S02/API schema](s02-final-response-contract.json), [JUnit](s02-final-response-contract.xml) |27 passed, including public renewal after each unpaid closure, multiple Coaches without cross-access, exact boundaries/concurrent acceptance and all four accepted eligibility-loss paths |
| [Accepted eligibility red, sanitized](accepted-eligibility-and-schema-sanitized.json), [sanitized JUnit](accepted-eligibility-and-schema-sanitized.xml) |4 failures/22passes exposed nested counter-guard rejection. [Sanitization provenance](evidence-sanitization.json) preserves original hashes; originals remain private/ignored because long pytest tracebacks contained transient test credentials |
| [Nested eligibility corrected](nested-eligibility-corrected.json), [JUnit](nested-eligibility-corrected.xml) |164 passed including all four accepted eligibility-loss cases, domain tests, Phase1 security and actual OpenAPI regressions |
| [Initial populated upgrade](populated-upgrade.json), [corrected populated upgrade](nested-eligibility-populated-upgrade.json) |Finance0001-0003 and forward coaching0004 applied to the marked synthetic target; repeat no-op,26actual tables, Phase1 identity/profile/session/MFA/private fixture preserved and runtime counter restrictions verified |
| [Corrected shared-origin browser](review-ui-corrected.json), [machine report](review-ui-corrected-results.json) |10 Chromium tests passed: existing directory/profile/package/capacity and integrated request/Coach acceptance/invoice/confirmed unpaid cancellation/focus access revocation; same-key transport retry; independent nutrition journey |
| [Delayed private response and withdrawal](delayed-private-read.json), [machine report](delayed-private-read-results.json) |2 actual shared-origin browser tests passed after adding deliberately delayed transport of an already-authorized real assessment response. Following cancellation/focus, its late arrival cannot redisclose the old assessment. No fabricated API body or backend result. Nutrition withdrawal and mobile overflow checks included |
| [Typecheck](corrected-typecheck.json), [frontend unit](corrected-unit.json) |Typecheck passed;89unit tests passed |
| [Production build](corrected-production-build.json), [serialization](corrected-resource-serialization.json) |Linux build passed with current readonly source, matching package/lock hashes, network disabled; owned stateless frontend stopped/restored, no data services/unrelated workloads stopped |
| [Host infrastructure tooling](host-node-infrastructure.json) |3 passed using real installed host Node rather than pretending the Python test image includes Node |

The original [acceptance red](acceptance-red.json), [acceptance green](acceptance-green.json), [invoice integrity red](invoice-integrity-red.json), [contract red](contract-red.json), [effective capacity red](expired-capacity-red.json) and [UI correction red](review-ui-red.json) remain scoped historical evidence. A failed assertion is never counted as a pass; no unstarted container command is a test outcome.

Use explicit host FCP_PHASE2_EVIDENCE_DIR pointing here with the existing compose.test + p1003 + p1004 + phase2-core-test overlays. Tests use fresh guarded real PostgreSQL and isolated Redis/Mailpit. No SQLite, nomigrations or reused disposable database. Historical deadline fixtures are aged only by the test-owner role in its isolated database; production clock and all tested transition guards are restored before operations under test.

## Independent review and S02 integration

[Independent Standards, Spec and focused rechecks](independent-review.md) record0confirmed Standards violations/1optional duplication smell,2Spec findings corrected, and cleared fresh UI plus nested-SQL reviews. No reviewer executed the parent agent's tests. Current source hashes and final reconciliation are recorded separately. Source review is not application acceptance.

S02 now connects real initial assessment/consent and request submission to Coach response, immutable terms/invoice, deadlines/capacity and unpaid closure. The actual browser screenshots in [unique run folders](screenshots/) use synthetic data only; a current mobile cancellation capture was visually inspected, preserving Hamghadam RTL layout. Fresh per-run private fixture credentials stay ignored and are never embedded in screenshots or reports. Incremental actual architecture/API documentation is updated; SRS/report/release consolidation remains the approved later delivery work.

Short slice retrospective: keep effective permission checks independent from worker timeliness; preserve expiry when rejecting a command transaction; exercise accepted as well as requested eligibility paths to detect nested trigger assumptions. Keep the existing gateway-aware API fixture in threaded tests. Serialize heavy tests/builds on the2GiB VM, and retain actual runner XML if a CLI wrapper expires before it finishes. Use short failure traces and scan publishable evidence for credentials before any commit.

## Historical Docker blocker and authorized recovery

Before recovery, new-container start and existing-container exec timed out, even a no-volume/network-none Python probe stayed Created/PID0; metadata and the old public app still answered. Precise underlying cause was not established, and no global OOM is claimed. [Original diagnosis](container-start-diagnostic.json), [owned cleanup](abandoned-test-container-cleanup.json) and [failed retry](container-start-retry.json) are preserved. Unstarted commands do not have test pass/fail results.

Owner explicitly authorized Docker Desktop restart. Graceful DockerCli Shutdown stopped the engine; reopening found its existing Desktop instance. After verifying engine shutdown, installation-scoped Desktop/backend processes were stopped and Desktop relaunched. [Before](desktop-restart-before.json), [process scope](desktop-restart-processes.json), [readiness](desktop-restart-readiness.json), [new-container health](desktop-restart-health.json) and [exec health](desktop-restart-exec-health.json) record recovery. No host/WSL restart, resource change, prune, volume/data deletion or storage evaluation occurred. Only required owned test services were manually restored; unrelated workload was not manually altered. Browser services resumed after marked Invoice migration rehearsal.

## Next boundary

Continue P2-010 under the existing consolidated implementation authorization. P2-004 remains separately blocked by unapproved storage qualification. All98 final acceptance sets remain unverified; no tag, merge, push, deployment, academic artifact approval or release operation is authorized here.

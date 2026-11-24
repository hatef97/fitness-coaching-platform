# P1-006 complete within ticket scope

D18 approved and implemented on2026-11-22. Original High resolved:245 backend/PostgreSQL tests,42 overlapping host checks,4 targeted Chromium and20 broader Chromium passed;6 frontend units, type/build and generated OpenAPI passed. See [D18 exact evidence, review and limits](d18.md). Historical blocked checkpoint and failures below are retained as provenance. Profile editing/login/refresh/logout remain007/008/009/010; Phase1 remains incomplete. EXT-01/EXT-02 unresolved. No Git/deployment/data reset.

# P1-006 executed checkpoint — blocked/incomplete

Observed 2026-11-22, Windows/Docker local synthetic environments. P1-005/VS-01
is complete. P1-006 and VS-02 are **not complete**. No phase/professor acceptance,
Git action or deployment is claimed. EXT-01 and EXT-02 remain unresolved.

## Blocking result and review

The independent Spec reviewer found one **High**: successful authentication
replaces the browser cookie but does not revoke the previous session. The approved
refresh-cookie Path excludes the approved verification URLs, so verification
cannot receive the prior proof after reload. A real Chromium test retained the
cookie, registered a second email after navigation/reload and replayed the prior
JWT: **expected 401; observed 200**. The cookie was not sent on verification.
This is not waived, skipped or marked passing.

[Concrete proposed contract amendment](../../architecture/p1-006-session-contract-decision.md)
and [independent review findings/resolutions](review.md) are preserved. Approval
is required under the owner's explicit prohibition on changing the approved
architecture. Recommendation: move both verification POSTs under the existing
`/api/v1/auth/session/` cookie scope. No amendment has been applied. After approval,
implement transactional previous-session replacement and peer-tab behavior,
rerun this failing test and remaining acceptance/regression checks, then finish
P1-006 and continue P1-007.

Spec's two Medium findings (authentication metadata and current-account shape)
are fixed; Standards' Medium/P2 post-authentication bootstrap failure is fixed.
Red/green evidence is retained. Small fixes were source-reviewed by the
implementer; no independent re-review is claimed. Reviewers did not run tests.

## Actual verification and limits

| Check | Observed result | Raw artifact |
| --- | --- | --- |
| Initial role-specific PostgreSQL/API red | 2 failed: verification absent | red-atomic-registration.json/xml |
| Initial browser red | 2 failed: verification form absent | red-browser-registration-retry.json and runner JSON |
| Atomic first-account creation | 2 passed | green-atomic-registration.json/xml |
| Rollback, counters, existing-account preservation, concurrency and malformed-IP limits | 10 passed | atomic-fault-concurrency-tests.json/xml |
| Purpose/context/terminal/privilege/race expansion | 21 passed | verification-security-matrix.json/xml |
| JWT/live-session/state/outage expansion | 41 passed | session-authority-matrix.json/xml |
| Post-review focused PostgreSQL/API suite | **42 passed**, no failures/errors/skips | post-review-registration-tests.json/xml |
| Contract representation red | 1 failed, 41 deselected | red-approved-representation.json/xml |
| Post-authentication bootstrap outage red | 2 failed | red-post-auth-bootstrap.json and runner JSON |
| Post-review Chromium | **2 passed, 1 failed** (High replacement case) | post-review-browser.json, post-review-browser-runner.json |
| Frontend unit | 6 passed | frontend-unit.json, frontend-unit-runner.json |
| Type checking and real Next production build | passed | frontend-typecheck-final.json, frontend-build.json |
| Locked backend dependency advisory audit | no known vulnerabilities reported | dependency-audit-retry.json |
| Isolated additive migrations and runtime DDL-denial probe | passed; 15 actual tables | isolated-migration-rehearsal-retry.json, schema-inspection.json, schema.json |
| Generated OpenAPI after actual Bearer extension | validation passed, zero warnings | openapi-generation-final.json; ../../api/phase-1-openapi.json |
| Initial broader backend regression | **229 passed, 3 failed** | broad-post-review-tests.json/xml |
| Recheck after obsolete schema/route assertions corrected | **3 passed, 1 failed** (spawned-worker startup/receipt timeout) | regression-failure-recheck-retry.json/xml |
| Separated guarded worker startup/SMTP observation | 1 passed; real interrupted-worker recovery/duplicate acceptance still checked | worker-startup-observation.json/xml |
| Public 401 Bearer challenge regression | 1 red failure, then all 3 public-contract checks passed | red-bearer-challenge.json/xml; green-bearer-challenge.json/xml |
| Overlapping host configuration/identity/contract checks | 52 passed (before the extra Bearer-header check); 3 contract checks above cover the subsequent handler correction | host-contract-checks.json/xml |
| Development runtime source comparison | 66 backend Python files match host hashes; zero mismatch | development-runtime-source.json |
| Final broader backend regression after corrections | **233 passed**, zero failures/errors/skips | final-backend-regression.json/xml |
| Restored shared-origin CSRF smoke | 200 for development/demo/test/gateway after cold-start 502s | restored-*-csrf-smoke-retry.json; restore-local-application-processes.json and restored-runtime-final-status.txt |

Counts above overlap and must not be summed. Isolated PostgreSQL tests use guarded
`test_fcp_identity`; schema rehearsal uses `test_fcp_migrations`. Real PostgreSQL
failure triggers test profile/session creation rollback. SMTP uses actual private
Mailpit or controlled TCP receiver; Redis limits remain enabled. JWT/cookie values
and OTPs are retained only in private test memory, never evidence output.

The broader run initially had two obsolete assertions that profiles and the
verification route must be absent; these now assert the actual approved additions
and Bearer contract. Its third failure was SMTP receipt not reached before the
spawned worker's combined 10s interpreter/setup/delivery wait. A recheck retained
that failure. The harness now separately observes bounded guarded startup and
retains the existing 10s SMTP wait. The actual interrupted-worker/duplicate-mail
check then passed in 26.92s overall. Product SMTP timeout/security is unchanged.

One interrupted recheck lost its command-wrapper result, but its runner XML was
later found: 3 passed/1 failed. Its outcome is not invented or counted as passing.
Initial npm executable launch, unsafe-environment migration generation,
read-only migration-output mount, unsupported audit option and unsupported Compose
`run --build` attempts failed before their intended operation. Corrected commands
and actual outcomes are retained separately. The first green browser run had one
pass/one Coach navigation timeout while development sources were changing; an
unchanged-source retry passed both. The controlled bootstrap-outage red then
reproduced the independent finding and the post-review run passed both role flows.

The Docker VM reports 1.938GiB RAM. Reversible idle-service stop attempts had
partial Docker i/o timeouts; do not assume all targets stopped. No volume, data,
secret or limiter-state deletion/reset occurred. Final runtime/status notes are
in the durable checkpoint.

The final full backend run passed 233 after correcting the obsolete assertions,
worker-startup observation, Bearer schema registration and public 401 header.
The run took 409.42s under local resource contention. Temporarily stopping this
project's idle application processes freed memory; the PostgreSQL/Redis/Mailpit
test services and data stayed intact. Application services are restored with the
explicit command/status evidence. Passing backend checks do not erase the separate
failing browser replacement criterion or permit acceptance of the High finding.

All temporarily stopped application/probe processes were successfully restarted.
The first cold-start probes returned 502 while initialization was incomplete;
the separate retry records returned 200 in all four environments. Current source
identity is checkpoint-source-hashes.json (153 code/lock/infra/ticket/contract
artifacts, excluding runtime secret/state directories) and
development-runtime-source.json. No Git revision is invented. Remaining ticket
authorization headers reflect the owner's existing approval without changing
requirements, dependency edges or not-started implementation statuses.

## Preserved implementation and documentation

Three additive model tables, atomic registration service, required JWT/live DB
authorization, guarded secret setup, actual Persian verification/restricted
account UI and OpenAPI are present in the working tree. Only development was
upgraded among ordinary application environments, protected by an external
custom-format dump indexed in development-backup.json. Other environments retain
P1-005 code/schema. These are local changes, not an established release.

[Partial architecture/activity](../../architecture/p1-006-registration-partial.md),
[physical ERD](../../database/phase-1-physical-erd.md), [setup](../../setup/p1-006.md),
ticket, decision register and cumulative checklist describe the incomplete boundary.
Installed implement/tdd/code-review/retro practices were applied directly; this
runtime has no Skill invocation tool and native invocation is not claimed.

Retrospective: verify cookie-path proof delivery against mutation URLs before
building an authentication transition; validate response shape against the full
approved contract; keep post-commit navigation independent of optional bootstrap
work; keep schema-evolution assertions current; distinguish worker startup from
SMTP deadlines. A blocked ticket must retain failing acceptance evidence and a
concrete next decision rather than being promoted to complete.

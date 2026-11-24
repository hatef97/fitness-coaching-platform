# P1-002 executed verification

P1-002 implements the custom identity and isolated PostgreSQL foundation only.
Phase 1 remains incomplete; no complete acceptance scenario set, professor
acceptance, release or deployment is claimed. Final execution occurred on
2026-11-22 Asia/Tehran; UTC timestamps in runner output may show 2026-11-21.

## Focused post-review correction

The independent combined review identified one Medium email-validation defect.
The [verified correction](email-validation-fix/README.md) aligns application
validation with the existing visible-ASCII constraint. Latest scoped runs passed
93 isolated PostgreSQL/container tests and 53 overlapping host tests, with no
failures/errors/skips and no migration changes. That record contains the current
source identities; the results below remain the original P1-002 evidence.

## Original P1-002 results before the focused correction

| Verification | Result | Evidence |
| --- | --- | --- |
| Isolated PostgreSQL/container suite | 87 passed, 0 failed, 0 errors, 0 skipped | [JUnit](postgresql-tests.xml), [commands](commands.json) |
| Host pure/configuration/regression suite | 49 passed, 0 failed, 0 errors, 0 skipped | [JUnit](native-tests.xml) |
| Database-backed cases within container suite | 41 passed: initial schema, direct constraints, UUIDs, category/activity/password state, concurrent uniqueness, repeat/drift checks | apps/accounts/tests/test_postgresql.py; PostgreSQL JUnit |
| Frontend pure behavior | 6 passed, 0 failed/skipped | [Vitest JSON](frontend-unit.json) |
| Browser regression: development | 7 passed, 0 unexpected/skipped/flaky | [JSON](development-e2e.json) |
| Browser regression: built demo | 7 passed, 0 unexpected/skipped/flaky | [JSON](demo-e2e.json) |
| Browser regression: isolated E2E | 7 passed, 0 unexpected/skipped/flaky | [JSON](test-e2e.json) |
| Explicit frontend type check | Passed; no type suppression | commands.json |
| Locked backend runtime build | Passed; 154 genuine Admin static assets collected | commands.json |
| Running Django check | No issues, 0 silenced | commands.json |
| Fresh migration | 17 migration records: contenttypes 2, auth 12, accounts 3; custom User only | PostgreSQL run output; [schema snapshot](schema.json) |
| Repeated migration / model drift | No migrations to apply / No changes detected | commands.json; automated preservation check |
| Runtime privilege probe | Non-superuser/non-createdb/non-createrole; CREATE/ALTER denied; INSERT/SELECT succeeded and rolled back | schema.json runtime_probe |
| Dependency advisory audit | No known Python dependency vulnerabilities reported | [audit](backend-audit.json) |

Host and container suites overlap: do not add 49 and 87 as distinct test cases.
The host additionally runs the three Node-dependent infrastructure checks. No
SQLite was substituted. The backend adds locked argon2-cffi 25.1.0 and explicit
idna 3.20, with transitive dependencies captured in uv.lock. Existing framework
pins were retained; no security/build/type error was bypassed or downgraded.
The frontend application source/dependency graph was unchanged. Its existing
Next.js production build evidence remains historical P1-001 evidence; this task
reran type checking, unit tests and real built-frontend browser regressions.

## Database isolation and migration evidence

- A separate Compose project, private internal network, PostgreSQL service,
  volume and generated secrets isolate database tests from all application
  stacks. It has no published host ports.
- Test settings validate the explicit test environment/mode and exact dedicated
  host, port, role, control database and test database. Runtime database variables
  are rejected. A read-only live marker/role handshake runs before destructive
  test setup. The test role is non-superuser with CREATEDB only in this cluster.
- Automated controlled probes verify rejection of non-test configurations, pure
  settings attempting database access, --reuse-db, --nomigrations and unsafe
  native Django test setup. Negative probes are passing safety assertions, not
  real operations on development/demo/production databases.
- The final suite created test_fcp_identity from empty PostgreSQL, applied all
  migrations and dropped only that database after execution. The final cluster
  inventory contains fcp_test_control and test_fcp_migrations; the control schema
  has zero public tables. The rehearsal has exactly eight physical tables.
- The rehearsal uses the actual infrastructure SQL and separate fcp_migrator /
  fcp_app credentials. Repeated migration and model/migration drift checks passed.
  A synthetic existing identity survived the repeated-migration automated test.
- Read-only application probes confirmed development, demo and E2E application
  databases still each have zero public tables. No application data or volumes
  were deleted, reset or silently migrated.

## Identity and constraint coverage

Direct bulk writes bypass model clean/save and test canonical lowercase visible
ASCII storage, exact cross-category uniqueness, allowed categories, public flag
restrictions, staff Administrator consistency, verified public email, public
unusable/Admin Argon2 password envelopes, non-null activity, nonnegative security
versions and name length. UUID tests reject duplicate and invalid identifiers.
Three synchronized independent-connection races (Athlete/Coach, Athlete/Admin,
Coach/Admin) each yielded one committed identity and one unique violation
(23505), preserving the winner. No frontend/API precheck supplied uniqueness.

Pure tests cover normalization, aliases, malformed/oversized addresses,
ASCII/punycode, embedded whitespace and Unicode case-mapping rejection. Model
lookup normalizes consistently. No OTP, profile, session or permission/MFA
workflow is inferred from these persistence primitives.

## P1-001 regression and preserved boundaries

The 28 applicable original backend foundation checks remain covered, with the
three schema-related expectations advanced to the approved custom-User state
and explicit runtime migration denial. CSRF, private responses, proxy/Host
rejection, Admin denial, static assets and deployed-configuration rejection were
preserved. All three latest backend runtime images passed real browser tests
with the existing development and built frontends. PostgreSQL/Redis/SMTP probes
passed in all three application stacks. Captured inspection found 19 healthy
containers, only loopback gateway publication, and no migration/bootstrap secret
mounted in ordinary backends; see [environment](environment.json).

The browser suite retains actual shell screenshots at
[360px](screenshots/foundation-360.png), [768px](screenshots/foundation-768.png)
and [1440px](screenshots/foundation-1440.png). These show the unchanged foundation
shell, not account-management pages. P1-001 historical screenshots/evidence were
preserved by a configurable output directory. No new product UI was appropriate
for this database/operator ticket.

## Observed failures and resolutions

- The first pure email test failed on a missing validator module; the first
  identity test failed because the custom User did not exist. Both passed after
  their implementations.
- Django's standalone email validator accepted the 255-character fixture;
  explicit approved 254-character application validation fixed the failing test.
- Initial PostgreSQL setup hit the deliberate P1-001 migration guard. Replacing
  that unconditional block with explicit migration-owner/isolated-test authority
  allowed the custom schema. An interrupted setup left only a disposable test
  database; pytest recreated that target, never an ordinary application DB.
- Migration generation against the protected source mount failed read-only.
  Only the authorized migration directory was temporarily mounted writable;
  ordinary test source mounts remain read-only.
- Before CHECK constraints, six direct noncanonical email cases failed and 14
  category/state cases failed (three pre-existing type/field checks passed).
  The versioned constraints made all those checks pass.
- Both review axes found Unicode Kelvin-sign lowercasing could turn unsupported
  input into ASCII. Regression tests reproduced the failure. The validator now
  checks the trimmed identity for ASCII before lowercasing; outer-whitespace
  trimming remains consistent with the approved policy.
- Compose 2.7 returned no such service: postgres/redis after recreating backends
  with --no-deps. Starting the exact recreated containers directly succeeded.
  Final health and browser checks passed; no data service was reset. Failed
  command exits remain visible in commands.json rather than relabeled passed.

## Standards

The installed code-review workflow's Standards reviewer reported one P2
documented-policy finding: Unicode input accepted after case conversion, against
approved G2. It reported zero baseline-smell findings. The issue was fixed with a
failing-then-passing test. No independent re-review is claimed.

## Spec

The separate Spec reviewer reported one P2 incorrect implementation finding for
the same Unicode case-mapping issue, zero missing scope items and zero scope-creep
findings. It was fixed as described above. Standards: 1 finding addressed; Spec:
1 finding addressed; the most severe issue in each axis was the G2 Unicode-input
policy violation.

The repository has no HEAD/initial commit. Reviews used the pre-P1-002 local
source snapshot and bounded diff instead of claiming a normal committed
merge-base review. No commit was created to manufacture a baseline.

## Reproduction, scope and remaining work

Follow [setup](../../setup/p1-002.md), [database notes](../../database/phase-1-identity.md)
and the [physical ERD](../../database/phase-1-physical-erd.md). [commands.json](commands.json)
contains retained final commands/outputs and failed runtime-recreation commands;
it is not exhaustive shell history. [source-hashes.json](source-hashes.json) and
[files-changed.json](files-changed.json) identify this task's source/artifacts.
Protected inputs and other tickets are reconciled in
[protected-input-check.json](protected-input-check.json). These are verification
records, not a release or Git checkpoint.

Profile tables, registration APIs, OTPs, public JWT/session flows, MFA, Admin
provisioning/recovery and security auditing remain their later tickets. Admin
remains denied; no password-only privileged entry point is enabled. Full name
validation and public account/profile atomic creation are not claimed here.
No production TLS/email delivery, container OS scan or other-host startup was
verified. The existing synthetic deployed-mode HSTS-preload warning remains
unsuppressed; no real deployment is implied.

EXT-01 (12-table interpretation) and EXT-02 (deadline) remain unresolved. All 44
approved requirement/acceptance mappings remain unchanged. P1-003's P1-002
dependency is satisfied when this ticket's evidence is accepted, but its
implementation is not authorized or started. No commit/tag/push/deployment,
phase completion or professor acceptance is claimed.

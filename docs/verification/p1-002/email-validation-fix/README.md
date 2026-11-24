# P1-002 Medium finding: email validation correction

The independent P1-001/P1-002 review identified one Medium defect: quoted email
local parts containing U+0001 or DEL passed application validation while the
existing PostgreSQL visible-ASCII constraint correctly rejected them.

## Correction and regression coverage

Only three code/test files changed:

- `backend/apps/accounts/validation.py`: after approved outer-whitespace trimming,
  reject every character outside U+0021–U+007E before lowercasing. This matches the
  existing database policy and rejects embedded spaces, controls, DEL and Unicode
  identity characters. Existing length, Django syntax and punycode validation,
  whole-address lowercase, dots and plus tags remain intact.
- `backend/apps/accounts/tests/test_email.py`: add both quoted control/DEL cases
  to validation rejection tests and add two database-free model-save tests.
  These require the Persian Django ValidationError before any persistence; the
  pytest database blocker catches an unintended attempt to execute SQL.
- `backend/apps/accounts/tests/test_postgresql.py`: add the same two values to
  direct bulk-write tests, deliberately bypassing save/clean to verify the
  unchanged PostgreSQL constraint still rejects them.

No model, constraint, migration, dependency, API or frontend implementation was
changed. The focused change was self-reviewed against the confirmed finding;
no new independent review or broader autonomous workflow is claimed.

## Executed results

| Run | Actual result | Evidence |
| --- | --- | --- |
| Before correction: email tests | 15 passed, 4 failed as expected | [Commands and output](commands.json) |
| After correction: email + identity tests | 20 passed | commands.json |
| Final host pure/configuration/foundation suite | 53 passed; 0 failures/errors/skips | [JUnit](native-tests.xml) |
| Final isolated PostgreSQL/account/security suite | 93 passed; 0 failures/errors/skips | [JUnit](postgresql-tests.xml) |
| Direct PostgreSQL constraint coverage within that suite | 43 database-backed cases passed, including both new direct-write regressions | PostgreSQL JUnit |
| Model/migration consistency | No changes detected; exit 0 | commands.json |

The two final suites overlap; do not sum them as distinct cases. The initial
four failures reproduced acceptance of invalid input and unintended progression
to the blocked database boundary. Those failures were corrected, not suppressed.

Commands use the existing locked Python environment and dedicated private
PostgreSQL test runner. The latter creates and tears down only its guarded test
database. Development/demo databases were not targets. Fresh/repeated migrations,
identity/category constraints, concurrency, test-target guards, genuine CSRF,
proxy/cache safeguards and denied Admin are covered by the executed suites.

Execution environment: Windows host Python 3.14.10 and Linux container Python
3.14.10, Django 5.2.19, pytest 9.2.0, pytest-django 4.14.0, PostgreSQL 17.12. Runner
timestamps in the artifacts identify actual execution dates. No dependencies were
installed or upgraded for this correction.

No frontend build, browser E2E rerun, live deployed verification or runtime-image
rebuild was needed or claimed for this validator-only correction. The previous
frontend evidence remains historical. The new source is verified through the
bind-mounted isolated test runner; existing built demo images have not been
refreshed by this action.

## Reproduction and source identity

Run from the repository root, using the existing prepared environment:

```powershell
uv run --project backend --frozen pytest backend/apps/accounts/tests/test_email.py backend/apps/accounts/tests/test_identity.py
uv run --project backend --frozen pytest backend/tests backend/apps/accounts/tests/test_email.py backend/apps/accounts/tests/test_identity.py --junitxml=docs/verification/p1-002/email-validation-fix/native-tests.xml
docker compose -f infra/compose.test.yaml run --rm test_runner pytest apps/accounts/tests tests/test_bootstrap.py tests/test_security.py tests/test_database_safety.py -v -o cache_dir=/tmp/pytest-cache --junitxml=/evidence/email-validation-fix/postgresql-tests.xml
docker compose -f infra/compose.test.yaml run --rm test_runner python manage.py makemigrations --check --dry-run
```

See [verification.json](verification.json) for current code hashes, exact changed
files, schema preservation and protected-input reconciliation. Earlier P1-002
hashes/results remain historical; this correction record supersedes their three
changed source paths. See [parent record](../README.md) and
[safe PostgreSQL setup](../../../setup/p1-002.md) for prerequisites.

The confirmed Medium finding is resolved by executed regressions. P1-001 and
P1-002 can remain accepted within their ticket scope. P1-003's prerequisite is
satisfied, but autonomous implementation still needs separate owner authorization
and has not started. All 44 mappings and approved decisions remain unchanged;
EXT-01/EXT-02 stay unresolved. Phase 1 completion, professor acceptance, commits,
tags, pushes and deployment are not claimed.

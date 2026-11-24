# Phase 1 versioned migrations and safe schema verification

CP1-01/P1-023 update,2026-11-23. Django migrations are the only application schema history; no speculative later-phase tables or corrective data reset. Current catalog is the separate phone-demo candidate; historical P1-016/P1-017 evidence remains separately identified. EXT-01/EXT-02 remain unresolved: this history does not establish twelve-table compliance or a confirmed academic deadline.

| App | Versioned migration | Delivered responsibility |
| --- | --- | --- |
| accounts | 0001_initial | Custom UUID User and Django permission integration |
| accounts | 0002_user_user_email_lowercase_and_more | Canonical email/database integrity |
| accounts | 0003_user_user_category_valid_user_user_category_flags_and_more | Category/password/flag/verification/name checks |
| accounts | 0004_athleteprofile_coachprofile | Matching basic Athlete/Coach profiles |
| accounts | 0005_expand_phone_identity | Nullable retained-unique email, unique canonical phone, EMAIL SQL/ORM default, distinct PHONE_DEMO proof and contact/category checks; no invented contacts |
| admin_security | 0001_initial | Encrypted custom django-otp Device and replay/backoff state |
| admin_security | 0002_recoverycode_enrollmentgrant | Protected recovery digests and single-use enrollment grants |
| public_auth | 0001_initial | Purpose-bound pending OTP and encrypted bounded delivery state |
| public_auth | 0002_publicsession | PostgreSQL public-session authority and opaque refresh digest |
| public_auth | 0003_expand_phone_challenge | Preserved EMAIL channel/default/history plus phone/channel context and no-SMTP-payload guards |
| security_audit | 0001_initial | Bounded secret-free security event records |
| security_audit | 0002_runtime_append_only | Runtime role audit UPDATE/DELETE/TRUNCATE restrictions |

Framework auth/contenttypes/admin/sessions history is also applied. Current names/timestamps/constraints/defaults/columns/indexes are retained in [phone-schema.json](../verification/cp1-01/cumulative/phone-schema.json); earlier [schema.json](../verification/p1-016/schema.json) is historical evidence. The [physical catalog](phase-1-physical-erd.md) now renders actual phone-demo metadata; No SQL default means no DEFAULT expression. Do not infer SQL defaults from ORM declarations. Identity/channel EMAILdefaults deliberately exist in both layers for old-writer compatibility. Framework integer keys are not replaced with fictitious UUIDs.

CP1-01 forward/populated rehearsal proves preserved old UUID/email/profile/Admin factor/recovery/session/challenge values and relations in the guarded disposable DB. The new separate phone-demo volume had zero public tables observed before full migrations. No pre-existing environment was migrated or cut over for this amendment, and no reverse/reset was used to simplify it. Once new phone rows exist, an automatic down-migration is not an approved rollback. See [expansion/legacy gates](cp1-01-expansion.md). Actual current runtime inspection is SELECT-only and shows no DDL/audit-mutation rights; earlier rolled-back write probes are separately identified.

## Authority and environment separation

`fcp_app` is the serving role, without superuser/createdb/createrole or DDL authority. Schema migration uses an explicitly invoked one-shot `fcp_migrator`; its secret never belongs in an HTTP-serving process. The runtime audit interface allows INSERT/SELECT only; the current guarded probe observes forbidden DDL and audit modifications with rolled-back writes. Retention maintenance requires separate privileged operational authority and is not a public/Admin editor.

Current rehearsal `test_fcp_migrations`, synthetic Admin/TLS stacks and the new professor-demo have the complete18-table schema. P1-017 observed zero tables in fresh professor PostgreSQL before applying the complete migration history, then matched its actual catalog/constraints with this documentation. The isolated gateway-test database received backed-up compatible pending migrations and current public runtime images, preserving prior records. Original development/demo8081/test databases remain at their historical migration levels and must not be presented as the complete candidate. No down/reset/flush/drop/TRUNCATE or deleting volumes is a setup prerequisite. Use the explicit migration profile and preserve existing records/secrets; pending migrations can be inspected first.

## Historical P1-016 guarded reproduction

The following commands document their original target/evidence. Choose new destinations and review target state before repeating; they are not phone-demo deployment commands and must not overwrite the preserved original schema artifact. Current phone metadata comes from scripts/inspect-phone-demo.py; the structural checker and renderers use that explicitly versioned current catalog.

From the root, prepare the existing isolated test credentials using the earlier002 setup only if absent; preserve existing files. Docker must be running. These commands use an explicitly marked test database, not a development/demo target:

```powershell
uv run --project backend --frozen python scripts/record-verification.py docs/verification/p1-016/repeat-migration-state.json -- docker compose -f infra/compose.test.yaml -f infra/compose.p1016-test.yaml run --rm schema_migrate
uv run --project backend --frozen python scripts/record-verification.py docs/verification/p1-016/repeat-schema.json -- docker compose -f infra/compose.test.yaml -f infra/compose.p1016-test.yaml run --rm -e PYTHONPATH=/app schema_migrate python /checks/inspect-identity-schema.py
uv run --project backend --frozen python scripts/record-verification.py docs/verification/p1-016/repeat-model-check.json -- docker compose -f infra/compose.test.yaml -f infra/compose.p1003-test.yaml -f infra/compose.p1004-test.yaml -f infra/compose.p1016-test.yaml run --rm test_runner python manage.py makemigrations --check --dry-run
```

Select unused verification filenames. The schema inspector's `/evidence/schema.json` output is a generated metadata artifact, never a credential or user-data dump; retain prior evidence before rerunning if its identity matters. Its database/cluster marker checks refuse other targets; test data writes are rolled back. `makemigrations` deliberately requires `config.settings.test_database` and the isolated cluster guard, even for a dry run. A first P1-016 attempt through the migration settings was correctly denied and is retained as `model-migration-drift.json`; the corrected isolated command is separate. Do not bypass that guard or run schema generation against a serving environment.

`scripts/render-phase1-physical-erd.py` regenerates only the physical Markdown artifact from the fresh schema snapshot. `scripts/verify-phase1-documentation.py` then independently parses table/column declarations and actual constraint names/definitions, checks all44approved mappings, SRS trace and the operation matrix against OpenAPI. These structural checks supplement source/manual diagram review; they cannot establish all business semantics or academic acceptance.

Successful repeated migration-state verification says no pending migrations in that rehearsal; it is not a new clean-install rehearsal. Original clean/reverse/additive evidence remains in002/003/006/012. Actual P1-017 fresh professor initialization is separately retained in fresh-professor-schema-empty.json and fresh-professor-migrations.json. Do not relabel a no-op migration command as a newly executed empty-database migration. EXT-01/EXT-02 remain unresolved despite technical migration success.

# P1-002 identity database

## Delivered boundary

The shared `accounts.User` is implemented with UUIDv4 application-generated primary
keys and email as `USERNAME_FIELD`. It subclasses Django AbstractBaseUser and
PermissionsMixin, retaining native password/permission integration without a
username or default `auth_user` table. AUTH_USER_MODEL was set before the first
authentication migration. The physical schema was applied and inspected only in
the isolated PostgreSQL rehearsal, not development/demo databases.

The [physical ERD](phase-1-physical-erd.md) lists every actual field, relationship
and constraint from [PostgreSQL introspection](../verification/p1-002/schema.json).
There is one business table, `accounts_user`, and seven framework integration
tables: two custom-User permission joins, groups, permissions, their join, content
types and migration history. Framework integer keys retain their actual types.
These counts do not resolve EXT-01 or establish the university's 12-table rule.

## Identity and integrity

| Boundary | Actual behavior |
| --- | --- |
| Canonical email | Trim outer whitespace, reject non-ASCII identity characters before case conversion, lowercase the entire address, then validate syntax and a maximum of 254 characters. Preserve dots and plus tags. Django EmailValidator handles address syntax; idna validates punycode A-labels without rewriting the stored address. Persian errors explain the supported input. |
| Persistent email | Ordinary UNIQUE plus CHECK constraints require nonempty visible ASCII and whole-address lowercase. Spaces, control characters and Unicode cannot persist. Direct noncanonical writes fail; they are not silently rewritten by PostgreSQL. Full email syntax validation belongs to the authoritative model/module, not a claim that the SQL checks implement an RFC email parser. |
| Categories | Exactly ATHLETE, COACH or ADMINISTRATOR. Public categories require non-staff/non-superuser flags and non-null email verification. Administrators require staff status; superuser remains an explicit flag. |
| Activity | Boolean, non-null, defaults true in Django. Inactive public and Administrator identities remain representable with their category invariants intact. An inactive Administrator retains its category/staff identity; this does not confer access. |
| Passwords | Public identities default to Django unusable passwords. Public password assignment is rejected; synchronous/asynchronous public password checks deny access. SQL requires an unusable marker for public accounts and an Argon2 hash envelope for Administrators. An envelope check does not prove password strength or a valid cryptographic hash. |
| Administrator boundary | Argon2 hashing is configured. Controlled provisioning, password-strength policy enforcement, password authentication and MFA are later-ticket workflows. Generic create_superuser is blocked. No authentication backend, SessionMiddleware, AdminSite or privileged route is enabled here; /admin/ continues to deny access. |
| Names | Empty during incomplete onboarding, or 2–80 PostgreSQL characters; VARCHAR(80) upper bound. Exact approved Unicode name validation and profile completion are later-ticket work. No profile API is exposed. |
| Security versions | Nonnegative BIGINT counters, initially zero. Their reset/session/MFA behavior is not implemented by P1-002. |
| Time | Nullable last_login/email_verified_at; created_at/updated_at are timezone-aware UTC values maintained by Django. No invented SQL timestamp/UUID defaults are claimed. |

`UserManager.create_user` is a trusted persistence primitive, not a public
registration or operator authorization flow. Public writes without a verification
timestamp fail the database check. No production API exposes this primitive.
Role/category changes and identity reassignment are not self-service features.
Canonical natural-key lookup uses the same policy in sync and async forms.

## Migrations and authority

1. `accounts.0001_initial` creates the custom identity and required permission
   joins, depending on the swappable Django auth/content-type history. The auth
   migrations do not physically create their swapped default User.
2. `accounts.0002_user_user_email_lowercase_and_more` adds canonical email checks.
3. `accounts.0003_user_user_category_valid_user_user_category_flags_and_more`
   adds category, flag, verified-public-email, password-envelope and name-length
   checks. Positive BIGINT checks originate in the field definitions.

These incremental migrations arose during test-first schema development. They
were tested on fresh isolated PostgreSQL and repeated without changes; no
existing development/demo application schema was reset or migrated.

Runtime `fcp_app` is non-superuser/non-createdb/non-createrole and receives DML
through migration-owner default privileges. It cannot create or alter schema.
`fcp_migrator` is a distinct non-superuser/non-createdb/non-createrole role with
schema creation authority. Its password is absent from ordinary backend mounts.
The operator-only migration overlay runs a one-shot command, never HTTP. ASGI
explicitly rejects migration settings. Existing-volume initialization is not
automatic; it must preserve data and use the documented reviewed operator path.

Tests have a third identity, `fcp_test_runner`, with CREATEDB only in a separate
test PostgreSQL service. Guards validate settings and a read-only cluster/role
marker before pytest-django may create/drop `test_fcp_identity`. Native Django
tests have the same preflight guard. Pure tests have no database authority.
The test runner is trusted engineering tooling, not a sandbox for hostile code.

## Deferred structures and academic status

AthleteProfile/CoachProfile creation and exactly-one matching profile are P1-006;
no cross-table CHECK enforcement is claimed. OTP, public sessions, encrypted MFA,
recovery codes and audit tables remain Planned for later authorized tickets.
Django sessions/Admin logs are not introduced prematurely. The eventual nine
application-owned Phase 1 tables are not all implemented here.

All 44 approved requirement/acceptance mappings remain unchanged. This ticket
contributes to AC-01/02/03/35/36/37 without establishing all their journeys or
phase acceptance. EXT-01 and EXT-02 remain unresolved. Follow
[setup](../setup/p1-002.md) and [actual verification](../verification/p1-002/README.md).

Implementation references: [Django custom identity/migration guidance](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/),
[pytest-django database setup hooks](https://pytest-django.readthedocs.io/en/latest/database.html),
[PostgreSQL CHECK/UNIQUE constraints](https://www.postgresql.org/docs/17/ddl-constraints.html).

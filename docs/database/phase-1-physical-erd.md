# Phase 1 actual physical ERD and PostgreSQL catalog

CP1-01/P1-023 current SELECT-only introspection, PostgreSQL17.12, isolated `fcp_phone_demo`; source: [phone-schema.json](../verification/cp1-01/cumulative/phone-schema.json). This is the actual migrated candidate, not the semester conceptual model.

**18 physical tables: 3 business-domain, 6 application-owned security-support, 9 framework/integration.** Custom User is business; its permission joins are framework integration. EXT-01 (12-table interpretation) and EXT-02 (deadline) remain unresolved. No padding, academic-compliance or professor-acceptance claim. Planned later-phase entities are in the separate [conceptual ERD](phase-1-planned-conceptual-erd.md).

The diagram includes every introspected column. PK/FK/UK identify single-column keys; complete composite/partial indexes and all actual constraints appear below. Nullability, SQL defaults and exact lengths are in the catalog. Django ORM defaults and deletion behavior are distinct from SQL defaults/foreign-key rules.

```mermaid
erDiagram
  accounts_athleteprofile {
    uuid id PK
    timestamptz created_at
    uuid user_id FK,UK
  }
  accounts_coachprofile {
    uuid id PK
    bool credential_verified
    timestamptz created_at
    uuid user_id FK,UK
  }
  accounts_user {
    timestamptz last_login
    bool is_superuser
    uuid id PK
    varchar email UK
    varchar account_category
    varchar display_name
    varchar password
    bool is_active
    bool is_staff
    timestamptz email_verified_at
    int8 admin_security_version
    int8 mfa_version
    timestamptz created_at
    timestamptz updated_at
    timestamptz demo_otp_confirmed_at
    varchar identity_kind
    varchar phone UK
    timestamptz phone_verified_at
  }
  accounts_user_groups {
    int8 id PK
    uuid user_id FK
    int4 group_id FK
  }
  accounts_user_user_permissions {
    int8 id PK
    uuid user_id FK
    int4 permission_id FK
  }
  admin_security_admintotpdevice {
    varchar name
    timestamptz throttling_failure_timestamp
    int4 throttling_failure_count
    timestamptz created_at
    timestamptz last_used_at
    uuid id PK
    bool confirmed
    int8 issued_mfa_version
    text secret_ciphertext
    varchar key_id
    int8 last_accepted_step
    uuid user_id FK,UK
  }
  admin_security_enrollmentgrant {
    uuid id PK
    varchar token_digest UK
    int8 issued_mfa_version
    timestamptz expires_at
    timestamptz used_at
    timestamptz revoked_at
    varchar operator_id
    timestamptz created_at
    uuid user_id FK
  }
  admin_security_recoverycode {
    uuid id PK
    int8 issued_mfa_version
    varchar code_digest UK
    timestamptz created_at
    timestamptz consumed_at
    timestamptz revoked_at
    uuid user_id FK
  }
  auth_group {
    int4 id PK
    varchar name UK
  }
  auth_group_permissions {
    int8 id PK
    int4 group_id FK
    int4 permission_id FK
  }
  auth_permission {
    int4 id PK
    varchar name
    int4 content_type_id FK
    varchar codename
  }
  django_admin_log {
    int4 id PK
    timestamptz action_time
    text object_id
    varchar object_repr
    int2 action_flag
    text change_message
    int4 content_type_id FK
    uuid user_id FK
  }
  django_content_type {
    int4 id PK
    varchar app_label
    varchar model
  }
  django_migrations {
    int8 id PK
    varchar app
    varchar name
    timestamptz applied
  }
  django_session {
    varchar session_key PK
    text session_data
    timestamptz expire_date
  }
  public_auth_otpchallenge {
    uuid id PK
    varchar purpose
    varchar email
    varchar selected_category
    bool eligible
    varchar code_digest
    text mail_payload_ciphertext
    timestamptz created_at
    timestamptz expires_at
    timestamptz consumed_at
    timestamptz invalidated_at
    int2 failed_attempts
    varchar delivery_status
    int2 delivery_attempts
    timestamptz next_attempt_at
    timestamptz lease_until
    uuid subject_user_id FK
    varchar channel
    varchar phone
  }
  public_auth_publicsession {
    uuid id PK
    varchar refresh_digest UK
    timestamptz created_at
    timestamptz expires_at
    timestamptz revoked_at
    uuid user_id FK
  }
  security_audit_event {
    uuid id PK
    varchar action
    varchar outcome
    timestamptz occurred_at
    uuid target_reference
    varchar operator_id
    varchar unverified_operator_claim
    uuid correlation_id
    varchar reason
    uuid administrator_actor_id FK
    uuid target_id FK
  }
  accounts_user ||--o| accounts_athleteprofile : user_id
  accounts_user ||--o| accounts_coachprofile : user_id
  auth_group ||--o{ accounts_user_groups : group_id
  accounts_user ||--o{ accounts_user_groups : user_id
  auth_permission ||--o{ accounts_user_user_permissions : permission_id
  accounts_user ||--o{ accounts_user_user_permissions : user_id
  accounts_user ||--o| admin_security_admintotpdevice : user_id
  accounts_user ||--o{ admin_security_enrollmentgrant : user_id
  accounts_user ||--o{ admin_security_recoverycode : user_id
  auth_permission ||--o{ auth_group_permissions : permission_id
  auth_group ||--o{ auth_group_permissions : group_id
  django_content_type ||--o{ auth_permission : content_type_id
  django_content_type |o--o{ django_admin_log : content_type_id
  accounts_user ||--o{ django_admin_log : user_id
  accounts_user |o--o{ public_auth_otpchallenge : subject_user_id
  accounts_user ||--o{ public_auth_publicsession : user_id
  accounts_user |o--o{ security_audit_event : administrator_actor_id
  accounts_user |o--o{ security_audit_event : target_id
```

## Table classification

| Table | Classification |
| --- | --- |
| `accounts_athleteprofile` | Business domain |
| `accounts_coachprofile` | Business domain |
| `accounts_user` | Business domain |
| `accounts_user_groups` | Framework/integration |
| `accounts_user_user_permissions` | Framework/integration |
| `admin_security_admintotpdevice` | Application security-support |
| `admin_security_enrollmentgrant` | Application security-support |
| `admin_security_recoverycode` | Application security-support |
| `auth_group` | Framework/integration |
| `auth_group_permissions` | Framework/integration |
| `auth_permission` | Framework/integration |
| `django_admin_log` | Framework/integration |
| `django_content_type` | Framework/integration |
| `django_migrations` | Framework/integration |
| `django_session` | Framework/integration |
| `public_auth_otpchallenge` | Application security-support |
| `public_auth_publicsession` | Application security-support |
| `security_audit_event` | Application security-support |

## Physical fields, constraints and indexes

### accounts_athleteprofile

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `uuid` | NO | `No SQL default` |
| `created_at` | `timestamp with time zone` | NO | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |

```sql
-- accounts_athleteprofile_pkey
PRIMARY KEY (id);
-- accounts_athleteprofile_user_id_46c5cd53_fk_accounts_user_id
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_athleteprofile_user_id_key
UNIQUE (user_id);
CREATE UNIQUE INDEX accounts_athleteprofile_pkey ON public.accounts_athleteprofile USING btree (id);
CREATE UNIQUE INDEX accounts_athleteprofile_user_id_key ON public.accounts_athleteprofile USING btree (user_id);
```

### accounts_coachprofile

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `uuid` | NO | `No SQL default` |
| `credential_verified` | `boolean` | NO | `No SQL default` |
| `created_at` | `timestamp with time zone` | NO | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |

```sql
-- accounts_coachprofile_pkey
PRIMARY KEY (id);
-- accounts_coachprofile_user_id_9eec5bec_fk_accounts_user_id
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_coachprofile_user_id_key
UNIQUE (user_id);
CREATE UNIQUE INDEX accounts_coachprofile_pkey ON public.accounts_coachprofile USING btree (id);
CREATE UNIQUE INDEX accounts_coachprofile_user_id_key ON public.accounts_coachprofile USING btree (user_id);
```

### accounts_user

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `last_login` | `timestamp with time zone` | YES | `No SQL default` |
| `is_superuser` | `boolean` | NO | `No SQL default` |
| `id` | `uuid` | NO | `No SQL default` |
| `email` | `character varying(254)` | YES | `No SQL default` |
| `account_category` | `character varying(16)` | NO | `No SQL default` |
| `display_name` | `character varying(80)` | NO | `No SQL default` |
| `password` | `character varying(128)` | NO | `No SQL default` |
| `is_active` | `boolean` | NO | `No SQL default` |
| `is_staff` | `boolean` | NO | `No SQL default` |
| `email_verified_at` | `timestamp with time zone` | YES | `No SQL default` |
| `admin_security_version` | `bigint` | NO | `No SQL default` |
| `mfa_version` | `bigint` | NO | `No SQL default` |
| `created_at` | `timestamp with time zone` | NO | `No SQL default` |
| `updated_at` | `timestamp with time zone` | NO | `No SQL default` |
| `demo_otp_confirmed_at` | `timestamp with time zone` | YES | `No SQL default` |
| `identity_kind` | `character varying(16)` | NO | `'EMAIL'::character varying` |
| `phone` | `character varying(13)` | YES | `No SQL default` |
| `phone_verified_at` | `timestamp with time zone` | YES | `No SQL default` |

```sql
-- accounts_user_admin_security_version_check
CHECK ((admin_security_version >= 0));
-- accounts_user_email_key
UNIQUE (email);
-- accounts_user_mfa_version_check
CHECK ((mfa_version >= 0));
-- accounts_user_phone_key
UNIQUE (phone);
-- accounts_user_pkey
PRIMARY KEY (id);
-- user_category_flags
CHECK (((((account_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying])::text[])) AND (NOT is_staff) AND (NOT is_superuser)) OR (((account_category)::text = 'ADMINISTRATOR'::text) AND is_staff)));
-- user_category_password
CHECK (((((account_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying])::text[])) AND ((password)::text ~~ '!%'::text)) OR (((account_category)::text = 'ADMINISTRATOR'::text) AND ((password)::text ~~ 'argon2$%'::text))));
-- user_category_valid
CHECK (((account_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying, 'ADMINISTRATOR'::character varying])::text[])));
-- user_display_name_length
CHECK ((((display_name)::text = ''::text) OR ((length((display_name)::text) >= 2) AND (length((display_name)::text) <= 80))));
-- user_email_ascii_visible
CHECK ((((email)::text ~ '^[!-~]+$'::text) AND (NOT ((email)::text ~ '[^!-~]'::text))));
-- user_email_lowercase
CHECK (((email)::text = lower((email)::text)));
-- user_identity_proof_context
CHECK ((((demo_otp_confirmed_at IS NULL) AND (email IS NOT NULL) AND ((identity_kind)::text = 'EMAIL'::text) AND (phone IS NULL) AND (phone_verified_at IS NULL) AND (((account_category)::text = 'ADMINISTRATOR'::text) OR (email_verified_at IS NOT NULL))) OR (((account_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying])::text[])) AND (demo_otp_confirmed_at IS NOT NULL) AND (email IS NULL) AND (email_verified_at IS NULL) AND ((identity_kind)::text = 'PHONE_DEMO'::text) AND (phone IS NOT NULL) AND (phone_verified_at IS NULL))));
-- user_phone_canonical
CHECK (((phone IS NULL) OR (((phone)::text ~ '^\+989[0-9]{9}$'::text) AND (NOT (((phone)::text ~ '[^+0-9]'::text) AND (phone IS NOT NULL))))));
CREATE INDEX accounts_user_email_b2644a56_like ON public.accounts_user USING btree (email varchar_pattern_ops);
CREATE UNIQUE INDEX accounts_user_email_key ON public.accounts_user USING btree (email);
CREATE INDEX accounts_user_phone_c603acdd_like ON public.accounts_user USING btree (phone varchar_pattern_ops);
CREATE UNIQUE INDEX accounts_user_phone_key ON public.accounts_user USING btree (phone);
CREATE UNIQUE INDEX accounts_user_pkey ON public.accounts_user USING btree (id);
```

### accounts_user_groups

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `bigint` | NO | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |
| `group_id` | `integer` | NO | `No SQL default` |

```sql
-- accounts_user_groups_group_id_bd11a704_fk_auth_group_id
FOREIGN KEY (group_id) REFERENCES auth_group(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_user_groups_pkey
PRIMARY KEY (id);
-- accounts_user_groups_user_id_52b62117_fk_accounts_user_id
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_user_groups_user_id_group_id_59c0b32f_uniq
UNIQUE (user_id, group_id);
CREATE INDEX accounts_user_groups_group_id_bd11a704 ON public.accounts_user_groups USING btree (group_id);
CREATE UNIQUE INDEX accounts_user_groups_pkey ON public.accounts_user_groups USING btree (id);
CREATE INDEX accounts_user_groups_user_id_52b62117 ON public.accounts_user_groups USING btree (user_id);
CREATE UNIQUE INDEX accounts_user_groups_user_id_group_id_59c0b32f_uniq ON public.accounts_user_groups USING btree (user_id, group_id);
```

### accounts_user_user_permissions

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `bigint` | NO | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |
| `permission_id` | `integer` | NO | `No SQL default` |

```sql
-- accounts_user_user_p_permission_id_113bb443_fk_auth_perm
FOREIGN KEY (permission_id) REFERENCES auth_permission(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_user_user_p_user_id_e4f0a161_fk_accounts_
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq
UNIQUE (user_id, permission_id);
-- accounts_user_user_permissions_pkey
PRIMARY KEY (id);
CREATE UNIQUE INDEX accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq ON public.accounts_user_user_permissions USING btree (user_id, permission_id);
CREATE INDEX accounts_user_user_permissions_permission_id_113bb443 ON public.accounts_user_user_permissions USING btree (permission_id);
CREATE UNIQUE INDEX accounts_user_user_permissions_pkey ON public.accounts_user_user_permissions USING btree (id);
CREATE INDEX accounts_user_user_permissions_user_id_e4f0a161 ON public.accounts_user_user_permissions USING btree (user_id);
```

### admin_security_admintotpdevice

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `name` | `character varying(64)` | NO | `No SQL default` |
| `throttling_failure_timestamp` | `timestamp with time zone` | YES | `No SQL default` |
| `throttling_failure_count` | `integer` | NO | `No SQL default` |
| `created_at` | `timestamp with time zone` | YES | `No SQL default` |
| `last_used_at` | `timestamp with time zone` | YES | `No SQL default` |
| `id` | `uuid` | NO | `No SQL default` |
| `confirmed` | `boolean` | NO | `No SQL default` |
| `issued_mfa_version` | `bigint` | NO | `No SQL default` |
| `secret_ciphertext` | `text` | NO | `No SQL default` |
| `key_id` | `character varying(32)` | NO | `No SQL default` |
| `last_accepted_step` | `bigint` | NO | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |

```sql
-- admin_one_totp_device
UNIQUE (user_id);
-- admin_security_admin_user_id_6b1741ff_fk_accounts_
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- admin_security_admintotpdevice_issued_mfa_version_check
CHECK ((issued_mfa_version >= 0));
-- admin_security_admintotpdevice_pkey
PRIMARY KEY (id);
-- admin_security_admintotpdevice_throttling_failure_count_check
CHECK ((throttling_failure_count >= 0));
CREATE UNIQUE INDEX admin_one_totp_device ON public.admin_security_admintotpdevice USING btree (user_id);
CREATE UNIQUE INDEX admin_security_admintotpdevice_pkey ON public.admin_security_admintotpdevice USING btree (id);
CREATE INDEX admin_security_admintotpdevice_user_id_6b1741ff ON public.admin_security_admintotpdevice USING btree (user_id);
```

### admin_security_enrollmentgrant

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `uuid` | NO | `No SQL default` |
| `token_digest` | `character varying(64)` | NO | `No SQL default` |
| `issued_mfa_version` | `bigint` | NO | `No SQL default` |
| `expires_at` | `timestamp with time zone` | NO | `No SQL default` |
| `used_at` | `timestamp with time zone` | YES | `No SQL default` |
| `revoked_at` | `timestamp with time zone` | YES | `No SQL default` |
| `operator_id` | `character varying(64)` | NO | `No SQL default` |
| `created_at` | `timestamp with time zone` | NO | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |

```sql
-- admin_security_enrol_user_id_f98ab26d_fk_accounts_
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- admin_security_enrollmentgrant_issued_mfa_version_check
CHECK ((issued_mfa_version >= 0));
-- admin_security_enrollmentgrant_pkey
PRIMARY KEY (id);
-- admin_security_enrollmentgrant_token_digest_key
UNIQUE (token_digest);
CREATE UNIQUE INDEX admin_one_pending_grant ON public.admin_security_enrollmentgrant USING btree (user_id) WHERE ((revoked_at IS NULL) AND (used_at IS NULL));
CREATE UNIQUE INDEX admin_security_enrollmentgrant_pkey ON public.admin_security_enrollmentgrant USING btree (id);
CREATE INDEX admin_security_enrollmentgrant_token_digest_2dffe5f0_like ON public.admin_security_enrollmentgrant USING btree (token_digest varchar_pattern_ops);
CREATE UNIQUE INDEX admin_security_enrollmentgrant_token_digest_key ON public.admin_security_enrollmentgrant USING btree (token_digest);
CREATE INDEX admin_security_enrollmentgrant_user_id_f98ab26d ON public.admin_security_enrollmentgrant USING btree (user_id);
```

### admin_security_recoverycode

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `uuid` | NO | `No SQL default` |
| `issued_mfa_version` | `bigint` | NO | `No SQL default` |
| `code_digest` | `character varying(64)` | NO | `No SQL default` |
| `created_at` | `timestamp with time zone` | NO | `No SQL default` |
| `consumed_at` | `timestamp with time zone` | YES | `No SQL default` |
| `revoked_at` | `timestamp with time zone` | YES | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |

```sql
-- admin_security_recov_user_id_d4ab88fb_fk_accounts_
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- admin_security_recoverycode_code_digest_key
UNIQUE (code_digest);
-- admin_security_recoverycode_issued_mfa_version_check
CHECK ((issued_mfa_version >= 0));
-- admin_security_recoverycode_pkey
PRIMARY KEY (id);
CREATE INDEX admin_security_recoverycode_code_digest_01d315c9_like ON public.admin_security_recoverycode USING btree (code_digest varchar_pattern_ops);
CREATE UNIQUE INDEX admin_security_recoverycode_code_digest_key ON public.admin_security_recoverycode USING btree (code_digest);
CREATE UNIQUE INDEX admin_security_recoverycode_pkey ON public.admin_security_recoverycode USING btree (id);
CREATE INDEX admin_security_recoverycode_user_id_d4ab88fb ON public.admin_security_recoverycode USING btree (user_id);
```

### auth_group

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `integer` | NO | `No SQL default` |
| `name` | `character varying(150)` | NO | `No SQL default` |

```sql
-- auth_group_name_key
UNIQUE (name);
-- auth_group_pkey
PRIMARY KEY (id);
CREATE INDEX auth_group_name_a6ea08ec_like ON public.auth_group USING btree (name varchar_pattern_ops);
CREATE UNIQUE INDEX auth_group_name_key ON public.auth_group USING btree (name);
CREATE UNIQUE INDEX auth_group_pkey ON public.auth_group USING btree (id);
```

### auth_group_permissions

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `bigint` | NO | `No SQL default` |
| `group_id` | `integer` | NO | `No SQL default` |
| `permission_id` | `integer` | NO | `No SQL default` |

```sql
-- auth_group_permissio_permission_id_84c5c92e_fk_auth_perm
FOREIGN KEY (permission_id) REFERENCES auth_permission(id) DEFERRABLE INITIALLY DEFERRED;
-- auth_group_permissions_group_id_b120cbf9_fk_auth_group_id
FOREIGN KEY (group_id) REFERENCES auth_group(id) DEFERRABLE INITIALLY DEFERRED;
-- auth_group_permissions_group_id_permission_id_0cd325b0_uniq
UNIQUE (group_id, permission_id);
-- auth_group_permissions_pkey
PRIMARY KEY (id);
CREATE INDEX auth_group_permissions_group_id_b120cbf9 ON public.auth_group_permissions USING btree (group_id);
CREATE UNIQUE INDEX auth_group_permissions_group_id_permission_id_0cd325b0_uniq ON public.auth_group_permissions USING btree (group_id, permission_id);
CREATE INDEX auth_group_permissions_permission_id_84c5c92e ON public.auth_group_permissions USING btree (permission_id);
CREATE UNIQUE INDEX auth_group_permissions_pkey ON public.auth_group_permissions USING btree (id);
```

### auth_permission

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `integer` | NO | `No SQL default` |
| `name` | `character varying(255)` | NO | `No SQL default` |
| `content_type_id` | `integer` | NO | `No SQL default` |
| `codename` | `character varying(100)` | NO | `No SQL default` |

```sql
-- auth_permission_content_type_id_2f476e4b_fk_django_co
FOREIGN KEY (content_type_id) REFERENCES django_content_type(id) DEFERRABLE INITIALLY DEFERRED;
-- auth_permission_content_type_id_codename_01ab375a_uniq
UNIQUE (content_type_id, codename);
-- auth_permission_pkey
PRIMARY KEY (id);
CREATE INDEX auth_permission_content_type_id_2f476e4b ON public.auth_permission USING btree (content_type_id);
CREATE UNIQUE INDEX auth_permission_content_type_id_codename_01ab375a_uniq ON public.auth_permission USING btree (content_type_id, codename);
CREATE UNIQUE INDEX auth_permission_pkey ON public.auth_permission USING btree (id);
```

### django_admin_log

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `integer` | NO | `No SQL default` |
| `action_time` | `timestamp with time zone` | NO | `No SQL default` |
| `object_id` | `text` | YES | `No SQL default` |
| `object_repr` | `character varying(200)` | NO | `No SQL default` |
| `action_flag` | `smallint` | NO | `No SQL default` |
| `change_message` | `text` | NO | `No SQL default` |
| `content_type_id` | `integer` | YES | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |

```sql
-- django_admin_log_action_flag_check
CHECK ((action_flag >= 0));
-- django_admin_log_content_type_id_c4bce8eb_fk_django_co
FOREIGN KEY (content_type_id) REFERENCES django_content_type(id) DEFERRABLE INITIALLY DEFERRED;
-- django_admin_log_pkey
PRIMARY KEY (id);
-- django_admin_log_user_id_c564eba6_fk_accounts_user_id
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
CREATE INDEX django_admin_log_content_type_id_c4bce8eb ON public.django_admin_log USING btree (content_type_id);
CREATE UNIQUE INDEX django_admin_log_pkey ON public.django_admin_log USING btree (id);
CREATE INDEX django_admin_log_user_id_c564eba6 ON public.django_admin_log USING btree (user_id);
```

### django_content_type

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `integer` | NO | `No SQL default` |
| `app_label` | `character varying(100)` | NO | `No SQL default` |
| `model` | `character varying(100)` | NO | `No SQL default` |

```sql
-- django_content_type_app_label_model_76bd3d3b_uniq
UNIQUE (app_label, model);
-- django_content_type_pkey
PRIMARY KEY (id);
CREATE UNIQUE INDEX django_content_type_app_label_model_76bd3d3b_uniq ON public.django_content_type USING btree (app_label, model);
CREATE UNIQUE INDEX django_content_type_pkey ON public.django_content_type USING btree (id);
```

### django_migrations

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `bigint` | NO | `No SQL default` |
| `app` | `character varying(255)` | NO | `No SQL default` |
| `name` | `character varying(255)` | NO | `No SQL default` |
| `applied` | `timestamp with time zone` | NO | `No SQL default` |

```sql
-- django_migrations_pkey
PRIMARY KEY (id);
CREATE UNIQUE INDEX django_migrations_pkey ON public.django_migrations USING btree (id);
```

### django_session

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `session_key` | `character varying(40)` | NO | `No SQL default` |
| `session_data` | `text` | NO | `No SQL default` |
| `expire_date` | `timestamp with time zone` | NO | `No SQL default` |

```sql
-- django_session_pkey
PRIMARY KEY (session_key);
CREATE INDEX django_session_expire_date_a5c62663 ON public.django_session USING btree (expire_date);
CREATE UNIQUE INDEX django_session_pkey ON public.django_session USING btree (session_key);
CREATE INDEX django_session_session_key_c0390e0f_like ON public.django_session USING btree (session_key varchar_pattern_ops);
```

### public_auth_otpchallenge

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `uuid` | NO | `No SQL default` |
| `purpose` | `character varying(16)` | NO | `No SQL default` |
| `email` | `character varying(254)` | YES | `No SQL default` |
| `selected_category` | `character varying(16)` | YES | `No SQL default` |
| `eligible` | `boolean` | NO | `No SQL default` |
| `code_digest` | `character varying(64)` | NO | `No SQL default` |
| `mail_payload_ciphertext` | `text` | YES | `No SQL default` |
| `created_at` | `timestamp with time zone` | NO | `No SQL default` |
| `expires_at` | `timestamp with time zone` | NO | `No SQL default` |
| `consumed_at` | `timestamp with time zone` | YES | `No SQL default` |
| `invalidated_at` | `timestamp with time zone` | YES | `No SQL default` |
| `failed_attempts` | `smallint` | NO | `No SQL default` |
| `delivery_status` | `character varying(16)` | NO | `No SQL default` |
| `delivery_attempts` | `smallint` | NO | `No SQL default` |
| `next_attempt_at` | `timestamp with time zone` | NO | `No SQL default` |
| `lease_until` | `timestamp with time zone` | YES | `No SQL default` |
| `subject_user_id` | `uuid` | YES | `No SQL default` |
| `channel` | `character varying(16)` | NO | `'EMAIL'::character varying` |
| `phone` | `character varying(13)` | YES | `No SQL default` |

```sql
-- otp_channel_contact_delivery
CHECK (((((channel)::text = 'EMAIL'::text) AND (email IS NOT NULL) AND (phone IS NULL)) OR (((channel)::text = 'PHONE_DEMO'::text) AND (delivery_attempts = 0) AND ((delivery_status)::text = ANY ((ARRAY['SUPPRESSED'::character varying, 'INVALIDATED'::character varying, 'EXPIRED'::character varying])::text[])) AND (email IS NULL) AND (lease_until IS NULL) AND (mail_payload_ciphertext IS NULL) AND (phone IS NOT NULL) AND ((phone)::text ~ '^\+989[0-9]{9}$'::text) AND (NOT (((phone)::text ~ '[^+0-9]'::text) AND (phone IS NOT NULL))))));
-- otp_delivery_state
CHECK (((delivery_status)::text = ANY ((ARRAY['PENDING'::character varying, 'LEASED'::character varying, 'SENT'::character varying, 'SUPPRESSED'::character varying, 'FAILED'::character varying, 'EXPIRED'::character varying, 'INVALIDATED'::character varying])::text[])));
-- otp_expiry_after_creation
CHECK ((expires_at > created_at));
-- otp_max_delivery_attempts
CHECK ((delivery_attempts <= 3));
-- otp_max_failures
CHECK ((failed_attempts <= 5));
-- otp_purpose_context
CHECK (((((purpose)::text = 'REGISTRATION'::text) AND ((selected_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying])::text[])) AND (selected_category IS NOT NULL) AND (subject_user_id IS NULL)) OR (((purpose)::text = 'LOGIN'::text) AND (selected_category IS NULL))));
-- public_auth_otpchall_subject_user_id_b30577d3_fk_accounts_
FOREIGN KEY (subject_user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- public_auth_otpchallenge_delivery_attempts_check
CHECK ((delivery_attempts >= 0));
-- public_auth_otpchallenge_failed_attempts_check
CHECK ((failed_attempts >= 0));
-- public_auth_otpchallenge_pkey
PRIMARY KEY (id);
CREATE INDEX otp_due_delivery ON public.public_auth_otpchallenge USING btree (next_attempt_at) WHERE ((delivery_status)::text = ANY ((ARRAY['PENDING'::character varying, 'LEASED'::character varying])::text[]));
CREATE INDEX otp_email_purpose_created ON public.public_auth_otpchallenge USING btree (email, purpose, created_at);
CREATE INDEX otp_phone_purpose_created ON public.public_auth_otpchallenge USING btree (phone, purpose, created_at);
CREATE UNIQUE INDEX public_auth_otpchallenge_pkey ON public.public_auth_otpchallenge USING btree (id);
CREATE INDEX public_auth_otpchallenge_subject_user_id_b30577d3 ON public.public_auth_otpchallenge USING btree (subject_user_id);
```

### public_auth_publicsession

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `uuid` | NO | `No SQL default` |
| `refresh_digest` | `character varying(64)` | NO | `No SQL default` |
| `created_at` | `timestamp with time zone` | NO | `No SQL default` |
| `expires_at` | `timestamp with time zone` | NO | `No SQL default` |
| `revoked_at` | `timestamp with time zone` | YES | `No SQL default` |
| `user_id` | `uuid` | NO | `No SQL default` |

```sql
-- public_auth_publicsession_pkey
PRIMARY KEY (id);
-- public_auth_publicsession_refresh_digest_key
UNIQUE (refresh_digest);
-- public_auth_publicsession_user_id_194608ff_fk_accounts_user_id
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- public_session_expiry_after_creation
CHECK ((expires_at > created_at));
CREATE UNIQUE INDEX public_auth_publicsession_pkey ON public.public_auth_publicsession USING btree (id);
CREATE INDEX public_auth_publicsession_refresh_digest_2acd8520_like ON public.public_auth_publicsession USING btree (refresh_digest varchar_pattern_ops);
CREATE UNIQUE INDEX public_auth_publicsession_refresh_digest_key ON public.public_auth_publicsession USING btree (refresh_digest);
CREATE INDEX public_auth_publicsession_user_id_194608ff ON public.public_auth_publicsession USING btree (user_id);
CREATE INDEX public_session_active_expiry ON public.public_auth_publicsession USING btree (expires_at) WHERE (revoked_at IS NULL);
CREATE INDEX public_session_user_expiry ON public.public_auth_publicsession USING btree (user_id, expires_at);
```

### security_audit_event

| Column | PostgreSQL type | Nullable | SQL default |
| --- | --- | --- | --- |
| `id` | `uuid` | NO | `No SQL default` |
| `action` | `character varying(48)` | NO | `No SQL default` |
| `outcome` | `character varying(16)` | NO | `No SQL default` |
| `occurred_at` | `timestamp with time zone` | NO | `No SQL default` |
| `target_reference` | `uuid` | YES | `No SQL default` |
| `operator_id` | `character varying(64)` | NO | `No SQL default` |
| `unverified_operator_claim` | `character varying(64)` | NO | `No SQL default` |
| `correlation_id` | `uuid` | NO | `No SQL default` |
| `reason` | `character varying(240)` | NO | `No SQL default` |
| `administrator_actor_id` | `uuid` | YES | `No SQL default` |
| `target_id` | `uuid` | YES | `No SQL default` |

```sql
-- security_audit_event_administrator_actor__5859d454_fk_accounts_
FOREIGN KEY (administrator_actor_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- security_audit_event_pkey
PRIMARY KEY (id);
-- security_audit_event_target_id_2bfff1c9_fk_accounts_user_id
FOREIGN KEY (target_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
CREATE INDEX audit_occurred_idx ON public.security_audit_event USING btree (occurred_at);
CREATE INDEX audit_target_time_idx ON public.security_audit_event USING btree (target_reference, occurred_at);
CREATE INDEX security_audit_event_administrator_actor_id_5859d454 ON public.security_audit_event USING btree (administrator_actor_id);
CREATE UNIQUE INDEX security_audit_event_pkey ON public.security_audit_event USING btree (id);
CREATE INDEX security_audit_event_target_id_2bfff1c9 ON public.security_audit_event USING btree (target_id);
```

## Enforcement and scope

Exactly-one matching public profile is enforced through atomic account creation and current eligibility interfaces; no cross-table CHECK is claimed. Public session validity is PostgreSQL-authoritative; JWT expiry alone is insufficient. OTP/refresh/grant/recovery plaintext is absent from these columns. TOTP and temporary outbox secrets are encrypted; fixed high-entropy credentials and OTP contexts use the documented digests.

Current read-only PostgreSQL privilege inspection denies audit UPDATE/DELETE/TRUNCATE and schema CREATE. Earlier guarded-rehearsal rolled-back writes are separate evidence. Framework Admin logs are not a replacement for the security event interface. Password reset preserves MFA material; MFA reset revokes it. CP1-01 adds accounts0005/public_auth0003, nullable unique phone and separate demo proof without adding tables. New phone accounts have no fabricated email or ownership timestamp. Old environments were not cut over. Safe expansion and legacy gates are in [CP1-01 notes](cp1-01-expansion.md) and [migration notes](phase-1-migrations.md).

![Actual physical relationship overview](../architecture/diagrams/phase-1-physical-overview.svg)

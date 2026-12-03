# Phase2 actual cumulative physical ERD and catalog

Observed `2026-12-03T18:46:13.950169+00:00` on the marked isolated `fcp_phase2_test` using SELECT-only catalog inspection. Source baseline `3de1347bd3cb4456346102cbce83d85496ccc3a2`; no application row was exported. [Metadata evidence](../verification/p2-024/current-schema-catalog.json).

**32 actual physical tables; 305 columns, 206 constraints, 150 indexes and 30 noninternal triggers.** Phase1 supplied18; Phase2 adds14. Counts are observed engineering inventory, not an academic minimum. EXT-01/02/03 remain disclosed owner/professor qualifications; no professor acceptance is claimed.

The ERD contains every observed column. Normalized diagram type aliases are expanded exactly in the catalog. PK/FK and unconditional single-column UK are marked; composite/partial/function indexes and SQL constraints remain authoritative below. SQL defaults/foreign-key actions are distinct from Django ORM defaults/on_delete policies in the linked models.

## Inventory

| Table | Origin | Responsibility |
| --- | --- | --- |
| `accounts_athleteprofile` | Existing Phase1 | Business domain |
| `accounts_coachprofile` | Existing Phase1 | Business domain |
| `accounts_user` | Existing Phase1 | Business domain |
| `accounts_user_groups` | Existing Phase1 | Framework/permission join |
| `accounts_user_user_permissions` | Existing Phase1 | Framework/permission join |
| `admin_security_admintotpdevice` | Existing Phase1 | Security/operational support |
| `admin_security_enrollmentgrant` | Existing Phase1 | Security/operational support |
| `admin_security_recoverycode` | Existing Phase1 | Security/operational support |
| `assessments_assessmentsection` | New Phase2 | Business domain |
| `assessments_attachment` | New Phase2 | Business domain |
| `assessments_consentgrant` | New Phase2 | Business domain |
| `auth_group` | Existing Phase1 | Framework/permission join |
| `auth_group_permissions` | Existing Phase1 | Framework/permission join |
| `auth_permission` | Existing Phase1 | Framework/permission join |
| `coaching_coachoffering` | New Phase2 | Business domain |
| `coaching_servicepackage` | New Phase2 | Business domain |
| `django_admin_log` | Existing Phase1 | Framework/permission join |
| `django_content_type` | Existing Phase1 | Framework/permission join |
| `django_migrations` | Existing Phase1 | Framework/permission join |
| `django_session` | Existing Phase1 | Framework/permission join |
| `engagements_commandreceipt` | New Phase2 | Security/operational support |
| `engagements_engagement` | New Phase2 | Business domain |
| `engagements_workitem` | New Phase2 | Security/operational support |
| `finance_invoice` | New Phase2 | Business domain |
| `finance_ledgerposting` | New Phase2 | Business domain |
| `finance_mocktransaction` | New Phase2 | Security/operational support |
| `finance_paymentattempt` | New Phase2 | Business domain |
| `finance_providerevent` | New Phase2 | Business domain |
| `finance_refundobligation` | New Phase2 | Business domain |
| `public_auth_otpchallenge` | Existing Phase1 | Security/operational support |
| `public_auth_publicsession` | Existing Phase1 | Security/operational support |
| `security_audit_event` | Existing Phase1 | Security/operational support |

## Cumulative physical ERD

```mermaid
erDiagram
  accounts_athleteprofile {
    uuid id PK
    timestamptz created_at
    uuid user_id FK,UK
    int8 participation_epoch
    varchar participation_status
    timestamptz participation_updated_at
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
  assessments_assessmentsection {
    uuid id PK
    varchar kind
    int4 schema_version
    jsonb draft_payload
    jsonb shared_payload
    int8 draft_revision
    int8 shared_revision
    int8 access_epoch
    timestamptz deletion_effective_at
    timestamptz purge_due_at
    timestamptz updated_at
    uuid engagement_id FK
  }
  assessments_attachment {
    uuid id PK
    int8 content_revision
    int8 shared_revision
    varchar state
    varchar media_type
    int4 reserved_bytes
    varchar io_state
    int4 plaintext_bytes
    varchar object_key UK
    uuid object_generation
    varchar encryption_kid
    varchar nonce
    varchar ciphertext_sha256
    int8 access_epoch
    varchar upload_digest
    timestamptz reservation_due_at
    timestamptz deleted_at
    timestamptz physical_verified_at
    timestamptz created_at
    timestamptz updated_at
    uuid section_id FK
  }
  assessments_consentgrant {
    uuid id PK
    int8 shared_revision
    varchar purpose
    int4 notice_version
    varchar scope_code
    timestamptz granted_at
    timestamptz revoked_at
    varchar revocation_reason
    uuid recipient_offering_id FK
    uuid section_id FK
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
  coaching_coachoffering {
    uuid id PK
    text introduction
    jsonb specialties
    text collaboration_conditions
    varchar eligibility
    varchar provenance_code
    varchar provisioned_by
    timestamptz provisioned_at
    int4 capacity_limit
    int4 occupied_count
    int8 revision
    timestamptz created_at
    timestamptz updated_at
    uuid coach_profile_id FK,UK
  }
  coaching_servicepackage {
    uuid id PK
    varchar service_type
    varchar title
    text description
    int4 duration_days
    int8 price_irr
    int4 revision_count
    bool is_available
    int8 revision
    timestamptz created_at
    timestamptz updated_at
    uuid offering_id FK
  }
  django_admin_log {
    int4 id PK
    timestamptz action_time
    text object_id
    varchar object_repr
    smallint action_flag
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
  engagements_commandreceipt {
    uuid id PK
    varchar operation
    uuid request_key
    varchar request_hmac
    varchar resource_type
    uuid resource_id
    smallint status_code
    timestamptz created_at
    uuid actor_user_id FK
  }
  engagements_engagement {
    uuid id PK
    varchar service_type
    varchar state
    varchar closure_reason
    jsonb commercial_snapshot
    int8 price_irr
    int4 duration_days
    int4 revision_count
    timestamptz requested_at
    timestamptz response_due_at
    timestamptz accepted_at
    timestamptz payment_due_at
    timestamptz activated_at
    timestamptz ends_at
    timestamptz closed_at
    int8 access_epoch
    jsonb private_reason
    int8 version
    timestamptz created_at
    timestamptz updated_at
    uuid athlete_profile_id FK
    uuid offering_id FK
    uuid package_id FK
  }
  engagements_workitem {
    uuid id PK
    varchar kind
    varchar dedupe_key UK
    varchar resource_type
    uuid resource_id
    jsonb scope
    varchar state
    timestamptz due_at
    int4 attempts
    varchar last_error_code
    timestamptz created_at
    timestamptz updated_at
    timestamptz completed_at
  }
  finance_invoice {
    uuid id PK
    int8 amount_irr
    varchar currency
    timestamptz created_at
    uuid engagement_id FK,UK
    uuid primary_charge_event_id FK,UK
  }
  finance_ledgerposting {
    uuid id PK
    varchar business_key UK
    varchar kind
    varchar from_bucket
    varchar to_bucket
    int8 amount_irr
    timestamptz occurred_at
    uuid closure_reference
    uuid invoice_id FK
    uuid provider_event_id FK
    uuid source_charge_event_id FK
  }
  finance_mocktransaction {
    uuid id PK
    varchar kind
    varchar merchant_request_key
    uuid invoice_reference
    int8 amount_irr
    varchar currency
    varchar status
    varchar scenario
    timestamptz resolve_after
    timestamptz confirmed_at
    timestamptz created_at
    timestamptz updated_at
    uuid parent_charge_id FK
  }
  finance_paymentattempt {
    uuid id PK
    uuid request_key
    varchar provider_request_key UK
    varchar status
    uuid provider_charge_id
    timestamptz last_checked_at
    timestamptz next_check_at
    timestamptz created_at
    timestamptz updated_at
    uuid invoice_id FK
    varchar mock_scenario
  }
  finance_providerevent {
    uuid id PK
    uuid provider_transaction_id UK
    varchar event_kind
    varchar disposition
    int8 amount_irr
    varchar currency
    timestamptz provider_confirmed_at
    timestamptz observed_at
    uuid attempt_id FK
    uuid charge_event_id FK
    uuid invoice_id FK
  }
  finance_refundobligation {
    uuid id PK
    int8 amount_irr
    varchar provider_request_key UK
    varchar state
    varchar last_error_code
    timestamptz created_at
    timestamptz updated_at
    uuid charge_event_id FK,UK
    uuid confirmed_event_id FK,UK
    uuid invoice_id FK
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
    smallint failed_attempts
    varchar delivery_status
    smallint delivery_attempts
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
    uuid actor_user_id FK
    jsonb metadata
    varchar resource_kind
    uuid resource_reference
  }
  accounts_user ||--o| accounts_athleteprofile : "user_id"
  accounts_user ||--o| accounts_coachprofile : "user_id"
  auth_group ||--o{ accounts_user_groups : "group_id"
  accounts_user ||--o{ accounts_user_groups : "user_id"
  auth_permission ||--o{ accounts_user_user_permissions : "permission_id"
  accounts_user ||--o{ accounts_user_user_permissions : "user_id"
  accounts_user ||--o| admin_security_admintotpdevice : "user_id"
  accounts_user ||--o{ admin_security_enrollmentgrant : "user_id"
  accounts_user ||--o{ admin_security_recoverycode : "user_id"
  engagements_engagement ||--o{ assessments_assessmentsection : "engagement_id"
  assessments_assessmentsection ||--o{ assessments_attachment : "section_id"
  coaching_coachoffering ||--o{ assessments_consentgrant : "recipient_offering_id"
  assessments_assessmentsection ||--o{ assessments_consentgrant : "section_id"
  auth_permission ||--o{ auth_group_permissions : "permission_id"
  auth_group ||--o{ auth_group_permissions : "group_id"
  django_content_type ||--o{ auth_permission : "content_type_id"
  accounts_coachprofile ||--o| coaching_coachoffering : "coach_profile_id"
  coaching_coachoffering ||--o{ coaching_servicepackage : "offering_id"
  django_content_type o|--o{ django_admin_log : "content_type_id"
  accounts_user ||--o{ django_admin_log : "user_id"
  accounts_user o|--o{ engagements_commandreceipt : "actor_user_id"
  accounts_athleteprofile ||--o{ engagements_engagement : "athlete_profile_id"
  coaching_coachoffering ||--o{ engagements_engagement : "offering_id"
  coaching_servicepackage ||--o{ engagements_engagement : "package_id"
  engagements_engagement ||--o| finance_invoice : "engagement_id"
  finance_providerevent o|--o| finance_invoice : "primary_charge_event_id"
  finance_providerevent o|--o{ finance_ledgerposting : "provider_event_id"
  finance_providerevent ||--o{ finance_ledgerposting : "source_charge_event_id"
  finance_invoice ||--o{ finance_ledgerposting : "invoice_id"
  finance_mocktransaction o|--o{ finance_mocktransaction : "parent_charge_id"
  finance_invoice ||--o{ finance_paymentattempt : "invoice_id"
  finance_paymentattempt o|--o{ finance_providerevent : "attempt_id"
  finance_providerevent o|--o{ finance_providerevent : "charge_event_id"
  finance_invoice ||--o{ finance_providerevent : "invoice_id"
  finance_providerevent ||--o| finance_refundobligation : "charge_event_id"
  finance_providerevent o|--o| finance_refundobligation : "confirmed_event_id"
  finance_invoice ||--o{ finance_refundobligation : "invoice_id"
  accounts_user o|--o{ public_auth_otpchallenge : "subject_user_id"
  accounts_user ||--o{ public_auth_publicsession : "user_id"
  accounts_user o|--o{ security_audit_event : "actor_user_id"
  accounts_user o|--o{ security_audit_event : "administrator_actor_id"
  accounts_user o|--o{ security_audit_event : "target_id"
```

## Exact columns and SQL integrity

Only metadata follows. No credential, ciphertext instance, assessment value, private filename or access link is included. A dash means no SQL default; application defaults are not invented. Identity sequences are stated separately. Immutable business snapshots, financial/provider/audit records and deletion-work scope also use the actual SQL triggers listed per table. Runtime ACL/ordinary authorization evidence is in [023](../verification/p2-023/README.md); DDL alone is not proof of a passed user journey or of protection from infrastructure operators.

### accounts_athleteprofile

Application model authority: [accounts/models.py](../../backend/apps/accounts/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `—` |
| `user_id` | `uuid` | No | `—` |
| `participation_epoch` | `bigint` | No | `0` |
| `participation_status` | `character varying(20)` | No | `'UNKNOWN'::character varying` |
| `participation_updated_at` | `timestamp with time zone` | Yes | `—` |

```sql
-- accounts_athleteprofile_participation_epoch_check (validated=True)
CHECK ((participation_epoch >= 0));
-- accounts_athleteprofile_pkey (validated=True)
PRIMARY KEY (id);
-- accounts_athleteprofile_user_id_46c5cd53_fk_accounts_user_id (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_athleteprofile_user_id_key (validated=True)
UNIQUE (user_id);
-- athlete_participation_valid (validated=True)
CHECK (((participation_status)::text = ANY ((ARRAY['UNKNOWN'::character varying, 'ADULT_DECLARED'::character varying, 'UNDERAGE_DECLARED'::character varying])::text[])));
CREATE UNIQUE INDEX accounts_athleteprofile_pkey ON public.accounts_athleteprofile USING btree (id);
CREATE UNIQUE INDEX accounts_athleteprofile_user_id_key ON public.accounts_athleteprofile USING btree (user_id);
-- enabled=O
CREATE TRIGGER phase2_unpaid_age_eligibility AFTER UPDATE ON public.accounts_athleteprofile FOR EACH ROW EXECUTE FUNCTION fcp_unpaid_eligibility_trigger();
```

### accounts_coachprofile

Application model authority: [accounts/models.py](../../backend/apps/accounts/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `credential_verified` | `boolean` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `—` |
| `user_id` | `uuid` | No | `—` |

```sql
-- accounts_coachprofile_pkey (validated=True)
PRIMARY KEY (id);
-- accounts_coachprofile_user_id_9eec5bec_fk_accounts_user_id (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_coachprofile_user_id_key (validated=True)
UNIQUE (user_id);
CREATE UNIQUE INDEX accounts_coachprofile_pkey ON public.accounts_coachprofile USING btree (id);
CREATE UNIQUE INDEX accounts_coachprofile_user_id_key ON public.accounts_coachprofile USING btree (user_id);
```

### accounts_user

Application model authority: [accounts/models.py](../../backend/apps/accounts/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `last_login` | `timestamp with time zone` | Yes | `—` |
| `is_superuser` | `boolean` | No | `—` |
| `id` | `uuid` | No | `—` |
| `email` | `character varying(254)` | Yes | `—` |
| `account_category` | `character varying(16)` | No | `—` |
| `display_name` | `character varying(80)` | No | `—` |
| `password` | `character varying(128)` | No | `—` |
| `is_active` | `boolean` | No | `—` |
| `is_staff` | `boolean` | No | `—` |
| `email_verified_at` | `timestamp with time zone` | Yes | `—` |
| `admin_security_version` | `bigint` | No | `—` |
| `mfa_version` | `bigint` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `—` |
| `updated_at` | `timestamp with time zone` | No | `—` |
| `demo_otp_confirmed_at` | `timestamp with time zone` | Yes | `—` |
| `identity_kind` | `character varying(16)` | No | `'EMAIL'::character varying` |
| `phone` | `character varying(13)` | Yes | `—` |
| `phone_verified_at` | `timestamp with time zone` | Yes | `—` |

```sql
-- accounts_user_admin_security_version_check (validated=True)
CHECK ((admin_security_version >= 0));
-- accounts_user_email_key (validated=True)
UNIQUE (email);
-- accounts_user_mfa_version_check (validated=True)
CHECK ((mfa_version >= 0));
-- accounts_user_phone_key (validated=True)
UNIQUE (phone);
-- accounts_user_pkey (validated=True)
PRIMARY KEY (id);
-- user_category_flags (validated=True)
CHECK (((((account_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying])::text[])) AND (NOT is_staff) AND (NOT is_superuser)) OR (((account_category)::text = 'ADMINISTRATOR'::text) AND is_staff)));
-- user_category_password (validated=True)
CHECK (((((account_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying])::text[])) AND ((password)::text ~~ '!%'::text)) OR (((account_category)::text = 'ADMINISTRATOR'::text) AND ((password)::text ~~ 'argon2$%'::text))));
-- user_category_valid (validated=True)
CHECK (((account_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying, 'ADMINISTRATOR'::character varying])::text[])));
-- user_display_name_length (validated=True)
CHECK ((((display_name)::text = ''::text) OR ((length((display_name)::text) >= 2) AND (length((display_name)::text) <= 80))));
-- user_email_ascii_visible (validated=True)
CHECK ((((email)::text ~ '^[!-~]+$'::text) AND (NOT ((email)::text ~ '[^!-~]'::text))));
-- user_email_lowercase (validated=True)
CHECK (((email)::text = lower((email)::text)));
-- user_identity_proof_context (validated=True)
CHECK ((((demo_otp_confirmed_at IS NULL) AND (email IS NOT NULL) AND ((identity_kind)::text = 'EMAIL'::text) AND (phone IS NULL) AND (phone_verified_at IS NULL) AND (((account_category)::text = 'ADMINISTRATOR'::text) OR (email_verified_at IS NOT NULL))) OR (((account_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying])::text[])) AND (demo_otp_confirmed_at IS NOT NULL) AND (email IS NULL) AND (email_verified_at IS NULL) AND ((identity_kind)::text = 'PHONE_DEMO'::text) AND (phone IS NOT NULL) AND (phone_verified_at IS NULL))));
-- user_phone_canonical (validated=True)
CHECK (((phone IS NULL) OR (((phone)::text ~ '^\+989[0-9]{9}$'::text) AND (NOT (((phone)::text ~ '[^+0-9]'::text) AND (phone IS NOT NULL))))));
CREATE INDEX accounts_user_email_b2644a56_like ON public.accounts_user USING btree (email varchar_pattern_ops);
CREATE UNIQUE INDEX accounts_user_email_key ON public.accounts_user USING btree (email);
CREATE INDEX accounts_user_phone_c603acdd_like ON public.accounts_user USING btree (phone varchar_pattern_ops);
CREATE UNIQUE INDEX accounts_user_phone_key ON public.accounts_user USING btree (phone);
CREATE UNIQUE INDEX accounts_user_pkey ON public.accounts_user USING btree (id);
-- enabled=O
CREATE TRIGGER phase2_unpaid_user_eligibility AFTER UPDATE ON public.accounts_user FOR EACH ROW EXECUTE FUNCTION fcp_unpaid_eligibility_trigger();
```

### accounts_user_groups

Application model authority: [accounts/models.py](../../backend/apps/accounts/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `bigint` | No | `GENERATED BY DEFAULT AS IDENTITY` |
| `user_id` | `uuid` | No | `—` |
| `group_id` | `integer` | No | `—` |

```sql
-- accounts_user_groups_group_id_bd11a704_fk_auth_group_id (validated=True)
FOREIGN KEY (group_id) REFERENCES auth_group(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_user_groups_pkey (validated=True)
PRIMARY KEY (id);
-- accounts_user_groups_user_id_52b62117_fk_accounts_user_id (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_user_groups_user_id_group_id_59c0b32f_uniq (validated=True)
UNIQUE (user_id, group_id);
CREATE INDEX accounts_user_groups_group_id_bd11a704 ON public.accounts_user_groups USING btree (group_id);
CREATE UNIQUE INDEX accounts_user_groups_pkey ON public.accounts_user_groups USING btree (id);
CREATE INDEX accounts_user_groups_user_id_52b62117 ON public.accounts_user_groups USING btree (user_id);
CREATE UNIQUE INDEX accounts_user_groups_user_id_group_id_59c0b32f_uniq ON public.accounts_user_groups USING btree (user_id, group_id);
```

### accounts_user_user_permissions

Application model authority: [accounts/models.py](../../backend/apps/accounts/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `bigint` | No | `GENERATED BY DEFAULT AS IDENTITY` |
| `user_id` | `uuid` | No | `—` |
| `permission_id` | `integer` | No | `—` |

```sql
-- accounts_user_user_p_permission_id_113bb443_fk_auth_perm (validated=True)
FOREIGN KEY (permission_id) REFERENCES auth_permission(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_user_user_p_user_id_e4f0a161_fk_accounts_ (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq (validated=True)
UNIQUE (user_id, permission_id);
-- accounts_user_user_permissions_pkey (validated=True)
PRIMARY KEY (id);
CREATE UNIQUE INDEX accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq ON public.accounts_user_user_permissions USING btree (user_id, permission_id);
CREATE INDEX accounts_user_user_permissions_permission_id_113bb443 ON public.accounts_user_user_permissions USING btree (permission_id);
CREATE UNIQUE INDEX accounts_user_user_permissions_pkey ON public.accounts_user_user_permissions USING btree (id);
CREATE INDEX accounts_user_user_permissions_user_id_e4f0a161 ON public.accounts_user_user_permissions USING btree (user_id);
```

### admin_security_admintotpdevice

Application model authority: [admin_security/models.py](../../backend/apps/admin_security/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `name` | `character varying(64)` | No | `—` |
| `throttling_failure_timestamp` | `timestamp with time zone` | Yes | `—` |
| `throttling_failure_count` | `integer` | No | `—` |
| `created_at` | `timestamp with time zone` | Yes | `—` |
| `last_used_at` | `timestamp with time zone` | Yes | `—` |
| `id` | `uuid` | No | `—` |
| `confirmed` | `boolean` | No | `—` |
| `issued_mfa_version` | `bigint` | No | `—` |
| `secret_ciphertext` | `text` | No | `—` |
| `key_id` | `character varying(32)` | No | `—` |
| `last_accepted_step` | `bigint` | No | `—` |
| `user_id` | `uuid` | No | `—` |

```sql
-- admin_one_totp_device (validated=True)
UNIQUE (user_id);
-- admin_security_admin_user_id_6b1741ff_fk_accounts_ (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- admin_security_admintotpdevice_issued_mfa_version_check (validated=True)
CHECK ((issued_mfa_version >= 0));
-- admin_security_admintotpdevice_pkey (validated=True)
PRIMARY KEY (id);
-- admin_security_admintotpdevice_throttling_failure_count_check (validated=True)
CHECK ((throttling_failure_count >= 0));
CREATE UNIQUE INDEX admin_one_totp_device ON public.admin_security_admintotpdevice USING btree (user_id);
CREATE UNIQUE INDEX admin_security_admintotpdevice_pkey ON public.admin_security_admintotpdevice USING btree (id);
CREATE INDEX admin_security_admintotpdevice_user_id_6b1741ff ON public.admin_security_admintotpdevice USING btree (user_id);
```

### admin_security_enrollmentgrant

Application model authority: [admin_security/models.py](../../backend/apps/admin_security/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `token_digest` | `character varying(64)` | No | `—` |
| `issued_mfa_version` | `bigint` | No | `—` |
| `expires_at` | `timestamp with time zone` | No | `—` |
| `used_at` | `timestamp with time zone` | Yes | `—` |
| `revoked_at` | `timestamp with time zone` | Yes | `—` |
| `operator_id` | `character varying(64)` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `—` |
| `user_id` | `uuid` | No | `—` |

```sql
-- admin_security_enrol_user_id_f98ab26d_fk_accounts_ (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- admin_security_enrollmentgrant_issued_mfa_version_check (validated=True)
CHECK ((issued_mfa_version >= 0));
-- admin_security_enrollmentgrant_pkey (validated=True)
PRIMARY KEY (id);
-- admin_security_enrollmentgrant_token_digest_key (validated=True)
UNIQUE (token_digest);
CREATE UNIQUE INDEX admin_one_pending_grant ON public.admin_security_enrollmentgrant USING btree (user_id) WHERE ((revoked_at IS NULL) AND (used_at IS NULL));
CREATE UNIQUE INDEX admin_security_enrollmentgrant_pkey ON public.admin_security_enrollmentgrant USING btree (id);
CREATE INDEX admin_security_enrollmentgrant_token_digest_2dffe5f0_like ON public.admin_security_enrollmentgrant USING btree (token_digest varchar_pattern_ops);
CREATE UNIQUE INDEX admin_security_enrollmentgrant_token_digest_key ON public.admin_security_enrollmentgrant USING btree (token_digest);
CREATE INDEX admin_security_enrollmentgrant_user_id_f98ab26d ON public.admin_security_enrollmentgrant USING btree (user_id);
```

### admin_security_recoverycode

Application model authority: [admin_security/models.py](../../backend/apps/admin_security/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `issued_mfa_version` | `bigint` | No | `—` |
| `code_digest` | `character varying(64)` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `—` |
| `consumed_at` | `timestamp with time zone` | Yes | `—` |
| `revoked_at` | `timestamp with time zone` | Yes | `—` |
| `user_id` | `uuid` | No | `—` |

```sql
-- admin_security_recov_user_id_d4ab88fb_fk_accounts_ (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- admin_security_recoverycode_code_digest_key (validated=True)
UNIQUE (code_digest);
-- admin_security_recoverycode_issued_mfa_version_check (validated=True)
CHECK ((issued_mfa_version >= 0));
-- admin_security_recoverycode_pkey (validated=True)
PRIMARY KEY (id);
CREATE INDEX admin_security_recoverycode_code_digest_01d315c9_like ON public.admin_security_recoverycode USING btree (code_digest varchar_pattern_ops);
CREATE UNIQUE INDEX admin_security_recoverycode_code_digest_key ON public.admin_security_recoverycode USING btree (code_digest);
CREATE UNIQUE INDEX admin_security_recoverycode_pkey ON public.admin_security_recoverycode USING btree (id);
CREATE INDEX admin_security_recoverycode_user_id_d4ab88fb ON public.admin_security_recoverycode USING btree (user_id);
```

### assessments_assessmentsection

Application model authority: [assessments/models.py](../../backend/apps/assessments/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `kind` | `character varying(12)` | No | `—` |
| `schema_version` | `integer` | No | `—` |
| `draft_payload` | `jsonb` | Yes | `—` |
| `shared_payload` | `jsonb` | Yes | `—` |
| `draft_revision` | `bigint` | No | `—` |
| `shared_revision` | `bigint` | No | `—` |
| `access_epoch` | `bigint` | No | `—` |
| `deletion_effective_at` | `timestamp with time zone` | Yes | `—` |
| `purge_due_at` | `timestamp with time zone` | Yes | `—` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `engagement_id` | `uuid` | No | `—` |

```sql
-- assessment_deleted_payload_absent (validated=True)
CHECK (((deletion_effective_at IS NULL) OR ((draft_payload IS NULL) AND (shared_payload IS NULL))));
-- assessment_encrypted_envelopes (validated=True)
CHECK (((fcp_assessment_envelope_valid(draft_payload) IS TRUE) AND (fcp_assessment_envelope_valid(shared_payload) IS TRUE)));
-- assessment_kind_valid (validated=True)
CHECK (((kind)::text = ANY ((ARRAY['INITIAL'::character varying, 'SENSITIVE'::character varying])::text[])));
-- assessment_one_section_kind (validated=True)
UNIQUE (engagement_id, kind);
-- assessment_schema_v1 (validated=True)
CHECK ((schema_version = 1));
-- assessments_assessme_engagement_id_ab707087_fk_engagemen (validated=True)
FOREIGN KEY (engagement_id) REFERENCES engagements_engagement(id) DEFERRABLE INITIALLY DEFERRED;
-- assessments_assessmentsection_access_epoch_check (validated=True)
CHECK ((access_epoch >= 0));
-- assessments_assessmentsection_draft_revision_check (validated=True)
CHECK ((draft_revision >= 0));
-- assessments_assessmentsection_pkey (validated=True)
PRIMARY KEY (id);
-- assessments_assessmentsection_schema_version_check (validated=True)
CHECK ((schema_version >= 0));
-- assessments_assessmentsection_shared_revision_check (validated=True)
CHECK ((shared_revision >= 0));
-- section_consent_association_guard (validated=True)
TRIGGER DEFERRABLE INITIALLY DEFERRED;
CREATE UNIQUE INDEX assessment_one_section_kind ON public.assessments_assessmentsection USING btree (engagement_id, kind);
CREATE INDEX assessment_purge_due_idx ON public.assessments_assessmentsection USING btree (purge_due_at) WHERE (purge_due_at IS NOT NULL);
CREATE INDEX assessments_assessmentsection_engagement_id_ab707087 ON public.assessments_assessmentsection USING btree (engagement_id);
CREATE UNIQUE INDEX assessments_assessmentsection_pkey ON public.assessments_assessmentsection USING btree (id);
-- enabled=O
CREATE TRIGGER assessment_section_guard BEFORE INSERT OR DELETE OR UPDATE ON public.assessments_assessmentsection FOR EACH ROW EXECUTE FUNCTION fcp_assessment_section_guard();
-- enabled=O
CREATE CONSTRAINT TRIGGER section_consent_association_guard AFTER INSERT OR UPDATE ON public.assessments_assessmentsection DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_consent_association_guard();
```

### assessments_attachment

Application model authority: [assessments/models.py](../../backend/apps/assessments/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `content_revision` | `bigint` | No | `—` |
| `shared_revision` | `bigint` | Yes | `—` |
| `state` | `character varying(24)` | No | `—` |
| `media_type` | `character varying(32)` | No | `—` |
| `reserved_bytes` | `integer` | No | `—` |
| `io_state` | `character varying(16)` | No | `—` |
| `plaintext_bytes` | `integer` | Yes | `—` |
| `object_key` | `character varying(200)` | No | `—` |
| `object_generation` | `uuid` | No | `—` |
| `encryption_kid` | `character varying(32)` | Yes | `—` |
| `nonce` | `character varying(24)` | Yes | `—` |
| `ciphertext_sha256` | `character varying(64)` | Yes | `—` |
| `access_epoch` | `bigint` | No | `—` |
| `upload_digest` | `character varying(64)` | Yes | `—` |
| `reservation_due_at` | `timestamp with time zone` | No | `—` |
| `deleted_at` | `timestamp with time zone` | Yes | `—` |
| `physical_verified_at` | `timestamp with time zone` | Yes | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `section_id` | `uuid` | No | `—` |

```sql
-- assessments_attachme_section_id_bf8d5ea3_fk_assessmen (validated=True)
FOREIGN KEY (section_id) REFERENCES assessments_assessmentsection(id) DEFERRABLE INITIALLY DEFERRED;
-- assessments_attachment_access_epoch_check (validated=True)
CHECK ((access_epoch >= 0));
-- assessments_attachment_content_revision_check (validated=True)
CHECK ((content_revision >= 0));
-- assessments_attachment_object_key_key (validated=True)
UNIQUE (object_key);
-- assessments_attachment_pkey (validated=True)
PRIMARY KEY (id);
-- assessments_attachment_plaintext_bytes_check (validated=True)
CHECK ((plaintext_bytes >= 0));
-- assessments_attachment_reserved_bytes_check (validated=True)
CHECK ((reserved_bytes >= 0));
-- assessments_attachment_shared_revision_check (validated=True)
CHECK ((shared_revision >= 0));
-- attachment_io_valid (validated=True)
CHECK (((io_state)::text = ANY ((ARRAY['STAGED'::character varying, 'UPLOADING'::character varying, 'UNCERTAIN'::character varying, 'SETTLED'::character varying])::text[])));
-- attachment_media_valid (validated=True)
CHECK (((media_type)::text = ANY ((ARRAY['image/jpeg'::character varying, 'image/png'::character varying, 'application/pdf'::character varying])::text[])));
-- attachment_ready_encrypted (validated=True)
CHECK (((NOT ((state)::text = ANY ((ARRAY['READY'::character varying, 'SHARED'::character varying, 'SUPERSEDED'::character varying])::text[]))) OR ((ciphertext_sha256 IS NOT NULL) AND ((encryption_kid)::text = 'data-v1'::text) AND (encryption_kid IS NOT NULL) AND ((io_state)::text = 'SETTLED'::text) AND (nonce IS NOT NULL))));
-- attachment_retained_budget (validated=True)
CHECK ((((ciphertext_sha256 IS NULL) AND (deleted_at IS NOT NULL) AND (encryption_kid IS NULL) AND ((io_state)::text = 'SETTLED'::text) AND (nonce IS NULL) AND (physical_verified_at IS NOT NULL) AND (plaintext_bytes IS NULL) AND (reserved_bytes = 0) AND (shared_revision IS NULL) AND ((state)::text = 'DELETED'::text) AND (upload_digest IS NULL)) OR ((NOT ((state)::text = 'DELETED'::text)) AND (physical_verified_at IS NULL) AND (plaintext_bytes = reserved_bytes) AND (plaintext_bytes IS NOT NULL) AND (reserved_bytes > 0))));
-- attachment_revision_positive (validated=True)
CHECK ((content_revision > 0));
-- attachment_shared_binding (validated=True)
CHECK (((NOT ((state)::text = 'SHARED'::text)) OR (shared_revision IS NOT NULL)));
-- attachment_shared_revision (validated=True)
CHECK (((shared_revision IS NULL) OR (shared_revision > 0)));
-- attachment_size_max (validated=True)
CHECK ((reserved_bytes <= 10485760));
-- attachment_state_valid (validated=True)
CHECK (((state)::text = ANY ((ARRAY['STAGED'::character varying, 'READY'::character varying, 'SHARED'::character varying, 'SUPERSEDED'::character varying, 'DELETE_PENDING'::character varying, 'DELETED'::character varying, 'FAILED'::character varying])::text[])));
CREATE INDEX assessments_attachment_object_key_b5f125b3_like ON public.assessments_attachment USING btree (object_key varchar_pattern_ops);
CREATE UNIQUE INDEX assessments_attachment_object_key_key ON public.assessments_attachment USING btree (object_key);
CREATE UNIQUE INDEX assessments_attachment_pkey ON public.assessments_attachment USING btree (id);
CREATE INDEX assessments_attachment_section_id_bf8d5ea3 ON public.assessments_attachment USING btree (section_id);
CREATE INDEX attachment_delete_due ON public.assessments_attachment USING btree (state, deleted_at, id);
CREATE INDEX attachment_recovery_due ON public.assessments_attachment USING btree (state, reservation_due_at, id);
CREATE INDEX attachment_section_revision ON public.assessments_attachment USING btree (section_id, content_revision, state);
-- enabled=O
CREATE TRIGGER attachment_integrity BEFORE INSERT OR DELETE OR UPDATE ON public.assessments_attachment FOR EACH ROW EXECUTE FUNCTION fcp_attachment_guard();
```

### assessments_consentgrant

Application model authority: [assessments/models.py](../../backend/apps/assessments/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `shared_revision` | `bigint` | No | `—` |
| `purpose` | `character varying(32)` | No | `—` |
| `notice_version` | `integer` | No | `—` |
| `scope_code` | `character varying(32)` | No | `—` |
| `granted_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `revoked_at` | `timestamp with time zone` | Yes | `—` |
| `revocation_reason` | `character varying(32)` | No | `—` |
| `recipient_offering_id` | `uuid` | No | `—` |
| `section_id` | `uuid` | No | `—` |

```sql
-- assessments_consentg_recipient_offering_i_99a36a03_fk_coaching_ (validated=True)
FOREIGN KEY (recipient_offering_id) REFERENCES coaching_coachoffering(id) DEFERRABLE INITIALLY DEFERRED;
-- assessments_consentg_section_id_5b387980_fk_assessmen (validated=True)
FOREIGN KEY (section_id) REFERENCES assessments_assessmentsection(id) DEFERRABLE INITIALLY DEFERRED;
-- assessments_consentgrant_notice_version_check (validated=True)
CHECK ((notice_version >= 0));
-- assessments_consentgrant_pkey (validated=True)
PRIMARY KEY (id);
-- assessments_consentgrant_shared_revision_check (validated=True)
CHECK ((shared_revision >= 0));
-- consent_association_guard (validated=True)
TRIGGER DEFERRABLE INITIALLY DEFERRED;
-- consent_revocation_consistent (validated=True)
CHECK (((((revocation_reason)::text = ''::text) AND (revoked_at IS NULL)) OR ((revoked_at IS NOT NULL) AND (NOT ((revocation_reason)::text = ''::text)))));
-- consent_version_scope_valid (validated=True)
CHECK (((notice_version = 1) AND ((scope_code)::text = 'ENGAGEMENT_CURRENT_SECTION'::text) AND (shared_revision > 0)));
CREATE UNIQUE INDEX assessments_consentgrant_pkey ON public.assessments_consentgrant USING btree (id);
CREATE INDEX assessments_consentgrant_recipient_offering_id_99a36a03 ON public.assessments_consentgrant USING btree (recipient_offering_id);
CREATE INDEX assessments_consentgrant_section_id_5b387980 ON public.assessments_consentgrant USING btree (section_id);
CREATE UNIQUE INDEX consent_one_current_grant ON public.assessments_consentgrant USING btree (section_id) WHERE (revoked_at IS NULL);
CREATE INDEX consent_recipient_idx ON public.assessments_consentgrant USING btree (recipient_offering_id, granted_at, id);
CREATE INDEX consent_section_revision_idx ON public.assessments_consentgrant USING btree (section_id, shared_revision);
-- enabled=O
CREATE CONSTRAINT TRIGGER consent_association_guard AFTER INSERT OR UPDATE ON public.assessments_consentgrant DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_consent_association_guard();
-- enabled=O
CREATE TRIGGER consent_guard BEFORE INSERT OR DELETE OR UPDATE ON public.assessments_consentgrant FOR EACH ROW EXECUTE FUNCTION fcp_consent_guard();
```

### auth_group

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `integer` | No | `GENERATED BY DEFAULT AS IDENTITY` |
| `name` | `character varying(150)` | No | `—` |

```sql
-- auth_group_name_key (validated=True)
UNIQUE (name);
-- auth_group_pkey (validated=True)
PRIMARY KEY (id);
CREATE INDEX auth_group_name_a6ea08ec_like ON public.auth_group USING btree (name varchar_pattern_ops);
CREATE UNIQUE INDEX auth_group_name_key ON public.auth_group USING btree (name);
CREATE UNIQUE INDEX auth_group_pkey ON public.auth_group USING btree (id);
```

### auth_group_permissions

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `bigint` | No | `GENERATED BY DEFAULT AS IDENTITY` |
| `group_id` | `integer` | No | `—` |
| `permission_id` | `integer` | No | `—` |

```sql
-- auth_group_permissio_permission_id_84c5c92e_fk_auth_perm (validated=True)
FOREIGN KEY (permission_id) REFERENCES auth_permission(id) DEFERRABLE INITIALLY DEFERRED;
-- auth_group_permissions_group_id_b120cbf9_fk_auth_group_id (validated=True)
FOREIGN KEY (group_id) REFERENCES auth_group(id) DEFERRABLE INITIALLY DEFERRED;
-- auth_group_permissions_group_id_permission_id_0cd325b0_uniq (validated=True)
UNIQUE (group_id, permission_id);
-- auth_group_permissions_pkey (validated=True)
PRIMARY KEY (id);
CREATE INDEX auth_group_permissions_group_id_b120cbf9 ON public.auth_group_permissions USING btree (group_id);
CREATE UNIQUE INDEX auth_group_permissions_group_id_permission_id_0cd325b0_uniq ON public.auth_group_permissions USING btree (group_id, permission_id);
CREATE INDEX auth_group_permissions_permission_id_84c5c92e ON public.auth_group_permissions USING btree (permission_id);
CREATE UNIQUE INDEX auth_group_permissions_pkey ON public.auth_group_permissions USING btree (id);
```

### auth_permission

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `integer` | No | `GENERATED BY DEFAULT AS IDENTITY` |
| `name` | `character varying(255)` | No | `—` |
| `content_type_id` | `integer` | No | `—` |
| `codename` | `character varying(100)` | No | `—` |

```sql
-- auth_permission_content_type_id_2f476e4b_fk_django_co (validated=True)
FOREIGN KEY (content_type_id) REFERENCES django_content_type(id) DEFERRABLE INITIALLY DEFERRED;
-- auth_permission_content_type_id_codename_01ab375a_uniq (validated=True)
UNIQUE (content_type_id, codename);
-- auth_permission_pkey (validated=True)
PRIMARY KEY (id);
CREATE INDEX auth_permission_content_type_id_2f476e4b ON public.auth_permission USING btree (content_type_id);
CREATE UNIQUE INDEX auth_permission_content_type_id_codename_01ab375a_uniq ON public.auth_permission USING btree (content_type_id, codename);
CREATE UNIQUE INDEX auth_permission_pkey ON public.auth_permission USING btree (id);
```

### coaching_coachoffering

Application model authority: [coaching/models.py](../../backend/apps/coaching/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `introduction` | `text` | No | `—` |
| `specialties` | `jsonb` | No | `—` |
| `collaboration_conditions` | `text` | No | `—` |
| `eligibility` | `character varying(20)` | No | `—` |
| `provenance_code` | `character varying(32)` | No | `—` |
| `provisioned_by` | `character varying(64)` | No | `—` |
| `provisioned_at` | `timestamp with time zone` | Yes | `—` |
| `capacity_limit` | `integer` | No | `—` |
| `occupied_count` | `integer` | No | `—` |
| `revision` | `bigint` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `coach_profile_id` | `uuid` | No | `—` |

```sql
-- coaching_coachofferi_coach_profile_id_a795b7ae_fk_accounts_ (validated=True)
FOREIGN KEY (coach_profile_id) REFERENCES accounts_coachprofile(id) DEFERRABLE INITIALLY DEFERRED;
-- coaching_coachoffering_capacity_limit_check (validated=True)
CHECK ((capacity_limit >= 0));
-- coaching_coachoffering_coach_profile_id_key (validated=True)
UNIQUE (coach_profile_id);
-- coaching_coachoffering_occupied_count_check (validated=True)
CHECK ((occupied_count >= 0));
-- coaching_coachoffering_pkey (validated=True)
PRIMARY KEY (id);
-- coaching_coachoffering_revision_check (validated=True)
CHECK ((revision >= 0));
-- offering_demo_provenance_present (validated=True)
CHECK (((NOT ((eligibility)::text = 'DEMO_ELIGIBLE'::text)) OR (((provenance_code)::text = 'DEMO_CONTROLLED'::text) AND (provisioned_at IS NOT NULL) AND (NOT ((provisioned_by)::text = ''::text)))));
-- offering_eligibility_valid (validated=True)
CHECK (((eligibility)::text = ANY ((ARRAY['UNVERIFIED'::character varying, 'DEMO_ELIGIBLE'::character varying, 'REVOKED'::character varying])::text[])));
-- offering_occupancy_bounded (validated=True)
CHECK ((occupied_count <= capacity_limit));
CREATE UNIQUE INDEX coaching_coachoffering_coach_profile_id_key ON public.coaching_coachoffering USING btree (coach_profile_id);
CREATE UNIQUE INDEX coaching_coachoffering_pkey ON public.coaching_coachoffering USING btree (id);
CREATE INDEX offering_directory_idx ON public.coaching_coachoffering USING btree (eligibility, updated_at, id);
-- enabled=O
CREATE TRIGGER offering_capacity_guard BEFORE INSERT OR UPDATE ON public.coaching_coachoffering FOR EACH ROW EXECUTE FUNCTION fcp_offering_capacity_guard();
-- enabled=O
CREATE TRIGGER phase2_unpaid_coach_eligibility AFTER UPDATE ON public.coaching_coachoffering FOR EACH ROW EXECUTE FUNCTION fcp_unpaid_eligibility_trigger();
```

### coaching_servicepackage

Application model authority: [coaching/models.py](../../backend/apps/coaching/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `service_type` | `character varying(12)` | No | `—` |
| `title` | `character varying(160)` | No | `—` |
| `description` | `text` | No | `—` |
| `duration_days` | `integer` | No | `—` |
| `price_irr` | `bigint` | No | `—` |
| `revision_count` | `integer` | No | `—` |
| `is_available` | `boolean` | No | `—` |
| `revision` | `bigint` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `offering_id` | `uuid` | No | `—` |

```sql
-- coaching_servicepack_offering_id_dc14a958_fk_coaching_ (validated=True)
FOREIGN KEY (offering_id) REFERENCES coaching_coachoffering(id) DEFERRABLE INITIALLY DEFERRED;
-- coaching_servicepackage_duration_days_check (validated=True)
CHECK ((duration_days >= 0));
-- coaching_servicepackage_pkey (validated=True)
PRIMARY KEY (id);
-- coaching_servicepackage_revision_check (validated=True)
CHECK ((revision >= 0));
-- coaching_servicepackage_revision_count_check (validated=True)
CHECK ((revision_count >= 0));
-- package_duration_positive (validated=True)
CHECK ((duration_days > 0));
-- package_service_valid (validated=True)
CHECK (((service_type)::text = ANY ((ARRAY['TRAINING'::character varying, 'NUTRITION'::character varying])::text[])));
-- package_whole_toman_irr (validated=True)
CHECK (((price_irr > 0) AND (mod(price_irr, (10)::bigint) = 0)));
CREATE INDEX coaching_servicepackage_offering_id_dc14a958 ON public.coaching_servicepackage USING btree (offering_id);
CREATE UNIQUE INDEX coaching_servicepackage_pkey ON public.coaching_servicepackage USING btree (id);
CREATE INDEX package_available_idx ON public.coaching_servicepackage USING btree (offering_id, is_available, service_type, id);
-- enabled=O
CREATE TRIGGER package_identity_guard BEFORE UPDATE ON public.coaching_servicepackage FOR EACH ROW EXECUTE FUNCTION fcp_package_identity_guard();
```

### django_admin_log

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `integer` | No | `GENERATED BY DEFAULT AS IDENTITY` |
| `action_time` | `timestamp with time zone` | No | `—` |
| `object_id` | `text` | Yes | `—` |
| `object_repr` | `character varying(200)` | No | `—` |
| `action_flag` | `smallint` | No | `—` |
| `change_message` | `text` | No | `—` |
| `content_type_id` | `integer` | Yes | `—` |
| `user_id` | `uuid` | No | `—` |

```sql
-- django_admin_log_action_flag_check (validated=True)
CHECK ((action_flag >= 0));
-- django_admin_log_content_type_id_c4bce8eb_fk_django_co (validated=True)
FOREIGN KEY (content_type_id) REFERENCES django_content_type(id) DEFERRABLE INITIALLY DEFERRED;
-- django_admin_log_pkey (validated=True)
PRIMARY KEY (id);
-- django_admin_log_user_id_c564eba6_fk_accounts_user_id (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
CREATE INDEX django_admin_log_content_type_id_c4bce8eb ON public.django_admin_log USING btree (content_type_id);
CREATE UNIQUE INDEX django_admin_log_pkey ON public.django_admin_log USING btree (id);
CREATE INDEX django_admin_log_user_id_c564eba6 ON public.django_admin_log USING btree (user_id);
```

### django_content_type

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `integer` | No | `GENERATED BY DEFAULT AS IDENTITY` |
| `app_label` | `character varying(100)` | No | `—` |
| `model` | `character varying(100)` | No | `—` |

```sql
-- django_content_type_app_label_model_76bd3d3b_uniq (validated=True)
UNIQUE (app_label, model);
-- django_content_type_pkey (validated=True)
PRIMARY KEY (id);
CREATE UNIQUE INDEX django_content_type_app_label_model_76bd3d3b_uniq ON public.django_content_type USING btree (app_label, model);
CREATE UNIQUE INDEX django_content_type_pkey ON public.django_content_type USING btree (id);
```

### django_migrations

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `bigint` | No | `GENERATED BY DEFAULT AS IDENTITY` |
| `app` | `character varying(255)` | No | `—` |
| `name` | `character varying(255)` | No | `—` |
| `applied` | `timestamp with time zone` | No | `—` |

```sql
-- django_migrations_pkey (validated=True)
PRIMARY KEY (id);
CREATE UNIQUE INDEX django_migrations_pkey ON public.django_migrations USING btree (id);
```

### django_session

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `session_key` | `character varying(40)` | No | `—` |
| `session_data` | `text` | No | `—` |
| `expire_date` | `timestamp with time zone` | No | `—` |

```sql
-- django_session_pkey (validated=True)
PRIMARY KEY (session_key);
CREATE INDEX django_session_expire_date_a5c62663 ON public.django_session USING btree (expire_date);
CREATE UNIQUE INDEX django_session_pkey ON public.django_session USING btree (session_key);
CREATE INDEX django_session_session_key_c0390e0f_like ON public.django_session USING btree (session_key varchar_pattern_ops);
```

### engagements_commandreceipt

Application model authority: [engagements/models.py](../../backend/apps/engagements/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `operation` | `character varying(48)` | No | `—` |
| `request_key` | `uuid` | No | `—` |
| `request_hmac` | `character varying(64)` | Yes | `—` |
| `resource_type` | `character varying(32)` | No | `—` |
| `resource_id` | `uuid` | No | `—` |
| `status_code` | `smallint` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `actor_user_id` | `uuid` | Yes | `—` |

```sql
-- command_actor_operation_key_unique (validated=True)
UNIQUE NULLS NOT DISTINCT (actor_user_id, operation, request_key);
-- command_operation_valid (validated=True)
CHECK (((operation)::text = ANY ((ARRAY['UPDATE_COACH_PROFILE'::character varying, 'PROVISION_COACH'::character varying, 'REVOKE_COACH'::character varying, 'CREATE_PACKAGE'::character varying, 'UPDATE_PACKAGE'::character varying, 'UPDATE_CAPACITY'::character varying, 'SUBMIT_REQUEST'::character varying, 'ACCEPT_REQUEST'::character varying, 'REJECT_REQUEST'::character varying, 'WITHDRAW_REQUEST'::character varying, 'CANCEL_ENGAGEMENT'::character varying, 'EXPIRE_ENGAGEMENT'::character varying, 'UPDATE_ASSESSMENT'::character varying, 'SHARE_ASSESSMENT'::character varying, 'WITHDRAW_CONSENT'::character varying, 'DELETE_ASSESSMENT'::character varying, 'CREATE_PAYMENT'::character varying, 'VERIFY_PAYMENT'::character varying, 'VERIFY_REFUND'::character varying, 'CHANGE_ELIGIBILITY'::character varying, 'UPLOAD_ATTACHMENT'::character varying, 'DELETE_ATTACHMENT'::character varying])::text[])));
-- command_success_status (validated=True)
CHECK (((status_code >= 200) AND (status_code <= 299)));
-- engagements_commandr_actor_user_id_afc7067c_fk_accounts_ (validated=True)
FOREIGN KEY (actor_user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- engagements_commandreceipt_pkey (validated=True)
PRIMARY KEY (id);
-- engagements_commandreceipt_status_code_check (validated=True)
CHECK ((status_code >= 0));
CREATE UNIQUE INDEX command_actor_operation_key_unique ON public.engagements_commandreceipt USING btree (actor_user_id, operation, request_key) NULLS NOT DISTINCT;
CREATE INDEX command_created_idx ON public.engagements_commandreceipt USING btree (created_at);
CREATE INDEX command_resource_idx ON public.engagements_commandreceipt USING btree (resource_type, resource_id);
CREATE INDEX engagements_commandreceipt_actor_user_id_afc7067c ON public.engagements_commandreceipt USING btree (actor_user_id);
CREATE UNIQUE INDEX engagements_commandreceipt_pkey ON public.engagements_commandreceipt USING btree (id);
-- enabled=O
CREATE TRIGGER phase2_receipt_guard BEFORE INSERT OR DELETE OR UPDATE ON public.engagements_commandreceipt FOR EACH ROW EXECUTE FUNCTION fcp_phase2_receipt_guard();
```

### engagements_engagement

Application model authority: [engagements/models.py](../../backend/apps/engagements/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `service_type` | `character varying(12)` | No | `—` |
| `state` | `character varying(24)` | No | `—` |
| `closure_reason` | `character varying(40)` | No | `—` |
| `commercial_snapshot` | `jsonb` | No | `—` |
| `price_irr` | `bigint` | No | `—` |
| `duration_days` | `integer` | No | `—` |
| `revision_count` | `integer` | No | `—` |
| `requested_at` | `timestamp with time zone` | No | `—` |
| `response_due_at` | `timestamp with time zone` | No | `—` |
| `accepted_at` | `timestamp with time zone` | Yes | `—` |
| `payment_due_at` | `timestamp with time zone` | Yes | `—` |
| `activated_at` | `timestamp with time zone` | Yes | `—` |
| `ends_at` | `timestamp with time zone` | Yes | `—` |
| `closed_at` | `timestamp with time zone` | Yes | `—` |
| `access_epoch` | `bigint` | No | `—` |
| `private_reason` | `jsonb` | Yes | `—` |
| `version` | `bigint` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `athlete_profile_id` | `uuid` | No | `—` |
| `offering_id` | `uuid` | No | `—` |
| `package_id` | `uuid` | No | `—` |

```sql
-- accepted_invoice_guard (validated=True)
TRIGGER DEFERRABLE INITIALLY DEFERRED;
-- engagement_closure_coherent (validated=True)
CHECK ((((closed_at IS NOT NULL) AND ((closure_reason)::text = ANY ((ARRAY['ATHLETE_WITHDRAWAL'::character varying, 'COACH_REJECTION'::character varying, 'PARTY_CANCELLATION'::character varying, 'ESSENTIAL_CONSENT_WITHDRAWN'::character varying, 'ATHLETE_INACTIVE'::character varying, 'COACH_INACTIVE'::character varying, 'COACH_ELIGIBILITY_REVOKED'::character varying, 'UNDERAGE_DISCOVERED'::character varying, 'RESPONSE_DEADLINE'::character varying, 'PAYMENT_DEADLINE'::character varying, 'TERM_UNFULFILLED'::character varying])::text[])) AND ((state)::text = ANY ((ARRAY['REJECTED'::character varying, 'RESPONSE_EXPIRED'::character varying, 'PAYMENT_EXPIRED'::character varying, 'CANCELLED'::character varying, 'UNFULFILLED'::character varying])::text[]))) OR ((closed_at IS NULL) AND ((closure_reason)::text = ''::text) AND ((state)::text = ANY ((ARRAY['REQUESTED'::character varying, 'ACCEPTED'::character varying, 'ACTIVE'::character varying])::text[])))));
-- engagement_financial_guard (validated=True)
TRIGGER DEFERRABLE INITIALLY DEFERRED;
-- engagement_package_guard (validated=True)
TRIGGER DEFERRABLE;
-- engagement_service_valid (validated=True)
CHECK (((service_type)::text = ANY ((ARRAY['TRAINING'::character varying, 'NUTRITION'::character varying])::text[])));
-- engagement_state_valid (validated=True)
CHECK (((state)::text = ANY ((ARRAY['REQUESTED'::character varying, 'ACCEPTED'::character varying, 'ACTIVE'::character varying, 'REJECTED'::character varying, 'RESPONSE_EXPIRED'::character varying, 'PAYMENT_EXPIRED'::character varying, 'CANCELLED'::character varying, 'UNFULFILLED'::character varying])::text[])));
-- engagement_terms_positive (validated=True)
CHECK (((duration_days > 0) AND (price_irr > 0)));
-- engagements_engageme_athlete_profile_id_e2bc68a4_fk_accounts_ (validated=True)
FOREIGN KEY (athlete_profile_id) REFERENCES accounts_athleteprofile(id) DEFERRABLE INITIALLY DEFERRED;
-- engagements_engageme_offering_id_e1fb8d2b_fk_coaching_ (validated=True)
FOREIGN KEY (offering_id) REFERENCES coaching_coachoffering(id) DEFERRABLE INITIALLY DEFERRED;
-- engagements_engageme_package_id_58813f30_fk_coaching_ (validated=True)
FOREIGN KEY (package_id) REFERENCES coaching_servicepackage(id) DEFERRABLE INITIALLY DEFERRED;
-- engagements_engagement_access_epoch_check (validated=True)
CHECK ((access_epoch >= 0));
-- engagements_engagement_duration_days_check (validated=True)
CHECK ((duration_days >= 0));
-- engagements_engagement_pkey (validated=True)
PRIMARY KEY (id);
-- engagements_engagement_revision_count_check (validated=True)
CHECK ((revision_count >= 0));
-- engagements_engagement_version_check (validated=True)
CHECK ((version >= 0));
CREATE INDEX engagement_athlete_idx ON public.engagements_engagement USING btree (athlete_profile_id, created_at, id);
CREATE UNIQUE INDEX engagement_one_open_triple ON public.engagements_engagement USING btree (athlete_profile_id, offering_id, service_type) WHERE ((state)::text = ANY ((ARRAY['REQUESTED'::character varying, 'ACCEPTED'::character varying, 'ACTIVE'::character varying])::text[]));
CREATE INDEX engagement_payment_due_idx ON public.engagements_engagement USING btree (state, payment_due_at, id);
CREATE INDEX engagement_response_idx ON public.engagements_engagement USING btree (offering_id, state, response_due_at, id);
CREATE INDEX engagement_retention_idx ON public.engagements_engagement USING btree (closed_at) WHERE ((state)::text = ANY ((ARRAY['REJECTED'::character varying, 'RESPONSE_EXPIRED'::character varying, 'PAYMENT_EXPIRED'::character varying, 'CANCELLED'::character varying, 'UNFULFILLED'::character varying])::text[]));
CREATE INDEX engagement_term_due_idx ON public.engagements_engagement USING btree (state, ends_at, id);
CREATE INDEX engagements_engagement_athlete_profile_id_e2bc68a4 ON public.engagements_engagement USING btree (athlete_profile_id);
CREATE INDEX engagements_engagement_offering_id_e1fb8d2b ON public.engagements_engagement USING btree (offering_id);
CREATE INDEX engagements_engagement_package_id_58813f30 ON public.engagements_engagement USING btree (package_id);
CREATE UNIQUE INDEX engagements_engagement_pkey ON public.engagements_engagement USING btree (id);
-- enabled=O
CREATE CONSTRAINT TRIGGER accepted_invoice_guard AFTER INSERT OR UPDATE ON public.engagements_engagement DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_accepted_invoice_guard();
-- enabled=O
CREATE CONSTRAINT TRIGGER engagement_financial_guard AFTER UPDATE ON public.engagements_engagement DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_engagement_financial_guard();
-- enabled=O
CREATE TRIGGER engagement_guard BEFORE INSERT OR DELETE OR UPDATE ON public.engagements_engagement FOR EACH ROW EXECUTE FUNCTION fcp_engagement_guard();
-- enabled=O
CREATE TRIGGER engagement_history_guard BEFORE UPDATE ON public.engagements_engagement FOR EACH ROW EXECUTE FUNCTION fcp_engagement_history_guard();
-- enabled=O
CREATE CONSTRAINT TRIGGER engagement_package_guard AFTER INSERT ON public.engagements_engagement DEFERRABLE INITIALLY IMMEDIATE FOR EACH ROW EXECUTE FUNCTION fcp_engagement_package_guard();
```

### engagements_workitem

Application model authority: [engagements/models.py](../../backend/apps/engagements/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `kind` | `character varying(32)` | No | `—` |
| `dedupe_key` | `character varying(160)` | No | `—` |
| `resource_type` | `character varying(32)` | No | `—` |
| `resource_id` | `uuid` | No | `—` |
| `scope` | `jsonb` | No | `—` |
| `state` | `character varying(16)` | No | `—` |
| `due_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `attempts` | `integer` | No | `—` |
| `last_error_code` | `character varying(48)` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `completed_at` | `timestamp with time zone` | Yes | `—` |

```sql
-- engagements_workitem_attempts_check (validated=True)
CHECK ((attempts >= 0));
-- engagements_workitem_dedupe_key_key (validated=True)
UNIQUE (dedupe_key);
-- engagements_workitem_pkey (validated=True)
PRIMARY KEY (id);
-- work_completion_consistent (validated=True)
CHECK ((((completed_at IS NOT NULL) AND ((state)::text = 'DONE'::text)) OR ((NOT ((state)::text = 'DONE'::text)) AND (completed_at IS NULL))));
-- work_kind_valid (validated=True)
CHECK (((kind)::text = ANY ((ARRAY['EXPIRE_ENGAGEMENT'::character varying, 'VERIFY_PAYMENT'::character varying, 'REFUND'::character varying, 'DELETE_SCOPE'::character varying, 'EXPIRE_RETENTION'::character varying, 'CLEAN_ORPHAN'::character varying, 'CHECK_CONSISTENCY'::character varying])::text[])));
-- work_state_valid (validated=True)
CHECK (((state)::text = ANY ((ARRAY['PENDING'::character varying, 'RUNNING'::character varying, 'RETRY'::character varying, 'DONE'::character varying, 'BLOCKED'::character varying])::text[])));
CREATE INDEX engagements_workitem_dedupe_key_55e276cd_like ON public.engagements_workitem USING btree (dedupe_key varchar_pattern_ops);
CREATE UNIQUE INDEX engagements_workitem_dedupe_key_key ON public.engagements_workitem USING btree (dedupe_key);
CREATE UNIQUE INDEX engagements_workitem_pkey ON public.engagements_workitem USING btree (id);
CREATE INDEX work_pending_due_idx ON public.engagements_workitem USING btree (state, due_at, id);
CREATE INDEX work_resource_idx ON public.engagements_workitem USING btree (resource_type, resource_id);
-- enabled=O
CREATE TRIGGER deletion_work_guard BEFORE INSERT OR DELETE OR UPDATE ON public.engagements_workitem FOR EACH ROW EXECUTE FUNCTION fcp_deletion_work_guard();
```

### finance_invoice

Application model authority: [finance/models.py](../../backend/apps/finance/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `amount_irr` | `bigint` | No | `—` |
| `currency` | `character varying(3)` | No | `'IRR'::character varying` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `engagement_id` | `uuid` | No | `—` |
| `primary_charge_event_id` | `uuid` | Yes | `—` |

```sql
-- finance_invoice_engagement_id_f371d77d_fk_engagemen (validated=True)
FOREIGN KEY (engagement_id) REFERENCES engagements_engagement(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_invoice_engagement_id_key (validated=True)
UNIQUE (engagement_id);
-- finance_invoice_pkey (validated=True)
PRIMARY KEY (id);
-- finance_invoice_primary_charge_event_44fb91d3_fk_finance_p (validated=True)
FOREIGN KEY (primary_charge_event_id) REFERENCES finance_providerevent(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_invoice_primary_charge_event_id_key (validated=True)
UNIQUE (primary_charge_event_id);
-- invoice_currency_irr (validated=True)
CHECK (((currency)::text = 'IRR'::text));
-- invoice_whole_toman_amount (validated=True)
CHECK (((amount_irr > 0) AND (mod(amount_irr, (10)::bigint) = 0)));
CREATE UNIQUE INDEX finance_invoice_engagement_id_key ON public.finance_invoice USING btree (engagement_id);
CREATE UNIQUE INDEX finance_invoice_pkey ON public.finance_invoice USING btree (id);
CREATE UNIQUE INDEX finance_invoice_primary_charge_event_id_key ON public.finance_invoice USING btree (primary_charge_event_id);
-- enabled=O
CREATE TRIGGER invoice_guard BEFORE INSERT OR DELETE OR UPDATE ON public.finance_invoice FOR EACH ROW EXECUTE FUNCTION fcp_invoice_guard();
```

### finance_ledgerposting

Application model authority: [finance/models.py](../../backend/apps/finance/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `business_key` | `character varying(140)` | No | `—` |
| `kind` | `character varying(32)` | No | `—` |
| `from_bucket` | `character varying(24)` | No | `—` |
| `to_bucket` | `character varying(24)` | No | `—` |
| `amount_irr` | `bigint` | No | `—` |
| `occurred_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `closure_reference` | `uuid` | Yes | `—` |
| `invoice_id` | `uuid` | No | `—` |
| `provider_event_id` | `uuid` | Yes | `—` |
| `source_charge_event_id` | `uuid` | No | `—` |

```sql
-- finance_ledgerpostin_provider_event_id_9079edaa_fk_finance_p (validated=True)
FOREIGN KEY (provider_event_id) REFERENCES finance_providerevent(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_ledgerpostin_source_charge_event__cf629f5e_fk_finance_p (validated=True)
FOREIGN KEY (source_charge_event_id) REFERENCES finance_providerevent(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_ledgerposting_business_key_key (validated=True)
UNIQUE (business_key);
-- finance_ledgerposting_invoice_id_a9f63460_fk_finance_invoice_id (validated=True)
FOREIGN KEY (invoice_id) REFERENCES finance_invoice(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_ledgerposting_pkey (validated=True)
PRIMARY KEY (id);
-- ledger_allowed_transfer (validated=True)
CHECK (((((from_bucket)::text = 'PROVIDER_CLEARING'::text) AND ((kind)::text = 'CAPTURE_HOLD'::text) AND ((to_bucket)::text = 'ESCROW_HELD'::text)) OR (((from_bucket)::text = 'PROVIDER_CLEARING'::text) AND ((kind)::text = 'CAPTURE_REFUND_DUE'::text) AND ((to_bucket)::text = 'REFUND_DUE'::text)) OR (((from_bucket)::text = 'ESCROW_HELD'::text) AND ((kind)::text = 'HOLD_TO_REFUND_DUE'::text) AND ((to_bucket)::text = 'REFUND_DUE'::text)) OR (((from_bucket)::text = 'REFUND_DUE'::text) AND ((kind)::text = 'REFUND_CONFIRMED'::text) AND ((to_bucket)::text = 'PROVIDER_RETURNED'::text))));
-- ledger_positive_amount (validated=True)
CHECK ((amount_irr > 0));
-- ledger_refund_obligation (validated=True)
TRIGGER DEFERRABLE INITIALLY DEFERRED;
CREATE INDEX finance_ledgerposting_business_key_3bcc4f13_like ON public.finance_ledgerposting USING btree (business_key varchar_pattern_ops);
CREATE UNIQUE INDEX finance_ledgerposting_business_key_key ON public.finance_ledgerposting USING btree (business_key);
CREATE INDEX finance_ledgerposting_invoice_id_a9f63460 ON public.finance_ledgerposting USING btree (invoice_id);
CREATE UNIQUE INDEX finance_ledgerposting_pkey ON public.finance_ledgerposting USING btree (id);
CREATE INDEX finance_ledgerposting_provider_event_id_9079edaa ON public.finance_ledgerposting USING btree (provider_event_id);
CREATE INDEX finance_ledgerposting_source_charge_event_id_cf629f5e ON public.finance_ledgerposting USING btree (source_charge_event_id);
CREATE INDEX ledger_charge_kind_idx ON public.finance_ledgerposting USING btree (source_charge_event_id, kind);
CREATE INDEX ledger_invoice_history_idx ON public.finance_ledgerposting USING btree (invoice_id, occurred_at, id);
CREATE UNIQUE INDEX ledger_one_capture_per_charge ON public.finance_ledgerposting USING btree (source_charge_event_id) WHERE ((kind)::text = ANY ((ARRAY['CAPTURE_HOLD'::character varying, 'CAPTURE_REFUND_DUE'::character varying])::text[]));
CREATE UNIQUE INDEX ledger_one_move_per_charge ON public.finance_ledgerposting USING btree (source_charge_event_id) WHERE ((kind)::text = 'HOLD_TO_REFUND_DUE'::text);
-- enabled=O
CREATE TRIGGER ledger_guard BEFORE INSERT ON public.finance_ledgerposting FOR EACH ROW EXECUTE FUNCTION fcp_ledger_guard();
-- enabled=O
CREATE TRIGGER ledger_posting_immutable BEFORE DELETE OR UPDATE ON public.finance_ledgerposting FOR EACH ROW EXECUTE FUNCTION fcp_financial_immutable();
-- enabled=O
CREATE CONSTRAINT TRIGGER ledger_refund_obligation AFTER INSERT ON public.finance_ledgerposting DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_refund_obligation_complete();
```

### finance_mocktransaction

Application model authority: [finance/models.py](../../backend/apps/finance/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `kind` | `character varying(8)` | No | `—` |
| `merchant_request_key` | `character varying(100)` | No | `—` |
| `invoice_reference` | `uuid` | No | `—` |
| `amount_irr` | `bigint` | No | `—` |
| `currency` | `character varying(3)` | No | `'IRR'::character varying` |
| `status` | `character varying(16)` | No | `—` |
| `scenario` | `character varying(32)` | No | `—` |
| `resolve_after` | `timestamp with time zone` | Yes | `—` |
| `confirmed_at` | `timestamp with time zone` | Yes | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `parent_charge_id` | `uuid` | Yes | `—` |

```sql
-- finance_mocktransact_parent_charge_id_e4180231_fk_finance_m (validated=True)
FOREIGN KEY (parent_charge_id) REFERENCES finance_mocktransaction(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_mocktransaction_pkey (validated=True)
PRIMARY KEY (id);
-- mock_confirmation_coherent (validated=True)
CHECK ((((confirmed_at IS NOT NULL) AND ((status)::text = 'SUCCESS'::text)) OR ((NOT ((status)::text = 'SUCCESS'::text)) AND (confirmed_at IS NULL))));
-- mock_kind_merchant_key_unique (validated=True)
UNIQUE (kind, merchant_request_key);
-- mock_kind_valid (validated=True)
CHECK (((kind)::text = ANY ((ARRAY['CHARGE'::character varying, 'REFUND'::character varying])::text[])));
-- mock_parent_kind_coherent (validated=True)
CHECK (((((kind)::text = 'CHARGE'::text) AND (parent_charge_id IS NULL)) OR (((kind)::text = 'REFUND'::text) AND (parent_charge_id IS NOT NULL))));
-- mock_positive_irr_amount (validated=True)
CHECK (((amount_irr > 0) AND ((currency)::text = 'IRR'::text)));
-- mock_status_valid (validated=True)
CHECK (((status)::text = ANY ((ARRAY['PENDING'::character varying, 'SUCCESS'::character varying, 'FAILED'::character varying, 'CANCELLED'::character varying])::text[])));
CREATE INDEX finance_mocktransaction_parent_charge_id_e4180231 ON public.finance_mocktransaction USING btree (parent_charge_id);
CREATE UNIQUE INDEX finance_mocktransaction_pkey ON public.finance_mocktransaction USING btree (id);
CREATE INDEX mock_invoice_history_idx ON public.finance_mocktransaction USING btree (invoice_reference, created_at, id);
CREATE UNIQUE INDEX mock_kind_merchant_key_unique ON public.finance_mocktransaction USING btree (kind, merchant_request_key);
CREATE UNIQUE INDEX mock_one_refund_per_charge ON public.finance_mocktransaction USING btree (parent_charge_id) WHERE ((kind)::text = 'REFUND'::text);
CREATE INDEX mock_pending_resolution_idx ON public.finance_mocktransaction USING btree (status, resolve_after, id);
-- enabled=O
CREATE TRIGGER mock_fact_guard BEFORE INSERT OR DELETE OR UPDATE ON public.finance_mocktransaction FOR EACH ROW EXECUTE FUNCTION fcp_mock_fact_guard();
```

### finance_paymentattempt

Application model authority: [finance/models.py](../../backend/apps/finance/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `request_key` | `uuid` | No | `—` |
| `provider_request_key` | `character varying(100)` | No | `—` |
| `status` | `character varying(24)` | No | `—` |
| `provider_charge_id` | `uuid` | Yes | `—` |
| `last_checked_at` | `timestamp with time zone` | Yes | `—` |
| `next_check_at` | `timestamp with time zone` | Yes | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `invoice_id` | `uuid` | No | `—` |
| `mock_scenario` | `character varying(16)` | Yes | `—` |

```sql
-- attempt_invoice_request_unique (validated=True)
UNIQUE (invoice_id, request_key);
-- attempt_status_valid (validated=True)
CHECK (((status)::text = ANY ((ARRAY['CREATED'::character varying, 'PENDING'::character varying, 'FAILED'::character varying, 'CANCELLED'::character varying, 'CONFIRMED'::character varying])::text[])));
-- finance_paymentattem_invoice_id_984cd20a_fk_finance_i (validated=True)
FOREIGN KEY (invoice_id) REFERENCES finance_invoice(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_paymentattempt_pkey (validated=True)
PRIMARY KEY (id);
-- finance_paymentattempt_provider_request_key_key (validated=True)
UNIQUE (provider_request_key);
CREATE INDEX attempt_invoice_history_idx ON public.finance_paymentattempt USING btree (invoice_id, created_at, id);
CREATE UNIQUE INDEX attempt_invoice_request_unique ON public.finance_paymentattempt USING btree (invoice_id, request_key);
CREATE UNIQUE INDEX attempt_one_unresolved_invoice ON public.finance_paymentattempt USING btree (invoice_id) WHERE ((status)::text = ANY ((ARRAY['CREATED'::character varying, 'PENDING'::character varying])::text[]));
CREATE INDEX attempt_pending_check_idx ON public.finance_paymentattempt USING btree (status, next_check_at, id);
CREATE INDEX finance_paymentattempt_invoice_id_984cd20a ON public.finance_paymentattempt USING btree (invoice_id);
CREATE UNIQUE INDEX finance_paymentattempt_pkey ON public.finance_paymentattempt USING btree (id);
CREATE INDEX finance_paymentattempt_provider_request_key_e1ee65bf_like ON public.finance_paymentattempt USING btree (provider_request_key varchar_pattern_ops);
CREATE UNIQUE INDEX finance_paymentattempt_provider_request_key_key ON public.finance_paymentattempt USING btree (provider_request_key);
-- enabled=O
CREATE TRIGGER attempt_guard BEFORE INSERT OR DELETE OR UPDATE ON public.finance_paymentattempt FOR EACH ROW EXECUTE FUNCTION fcp_attempt_guard();
-- enabled=O
CREATE TRIGGER attempt_mock_choice_guard BEFORE INSERT OR UPDATE ON public.finance_paymentattempt FOR EACH ROW EXECUTE FUNCTION fcp_mock_choice_guard();
```

### finance_providerevent

Application model authority: [finance/models.py](../../backend/apps/finance/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `provider_transaction_id` | `uuid` | No | `—` |
| `event_kind` | `character varying(24)` | No | `—` |
| `disposition` | `character varying(16)` | No | `—` |
| `amount_irr` | `bigint` | No | `—` |
| `currency` | `character varying(3)` | No | `'IRR'::character varying` |
| `provider_confirmed_at` | `timestamp with time zone` | No | `—` |
| `observed_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `attempt_id` | `uuid` | Yes | `—` |
| `charge_event_id` | `uuid` | Yes | `—` |
| `invoice_id` | `uuid` | No | `—` |

```sql
-- event_disposition_valid (validated=True)
CHECK (((disposition)::text = ANY ((ARRAY['NORMAL'::character varying, 'REFUND_ONLY'::character varying])::text[])));
-- event_kind_origin_valid (validated=True)
CHECK ((((charge_event_id IS NULL) AND ((event_kind)::text = 'CHARGE_CONFIRMED'::text)) OR ((charge_event_id IS NOT NULL) AND ((disposition)::text = 'NORMAL'::text) AND ((event_kind)::text = 'REFUND_CONFIRMED'::text))));
-- event_positive_irr_amount (validated=True)
CHECK (((amount_irr > 0) AND ((currency)::text = 'IRR'::text)));
-- event_posting_complete (validated=True)
TRIGGER DEFERRABLE INITIALLY DEFERRED;
-- finance_providereven_attempt_id_8a826a34_fk_finance_p (validated=True)
FOREIGN KEY (attempt_id) REFERENCES finance_paymentattempt(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_providereven_charge_event_id_f5778079_fk_finance_p (validated=True)
FOREIGN KEY (charge_event_id) REFERENCES finance_providerevent(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_providerevent_invoice_id_72e44eea_fk_finance_invoice_id (validated=True)
FOREIGN KEY (invoice_id) REFERENCES finance_invoice(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_providerevent_pkey (validated=True)
PRIMARY KEY (id);
-- finance_providerevent_provider_transaction_id_key (validated=True)
UNIQUE (provider_transaction_id);
CREATE INDEX event_charge_kind_idx ON public.finance_providerevent USING btree (charge_event_id, event_kind);
CREATE INDEX event_invoice_observed_idx ON public.finance_providerevent USING btree (invoice_id, observed_at, id);
CREATE UNIQUE INDEX event_one_refund_per_charge ON public.finance_providerevent USING btree (charge_event_id) WHERE ((event_kind)::text = 'REFUND_CONFIRMED'::text);
CREATE INDEX finance_providerevent_attempt_id_8a826a34 ON public.finance_providerevent USING btree (attempt_id);
CREATE INDEX finance_providerevent_charge_event_id_f5778079 ON public.finance_providerevent USING btree (charge_event_id);
CREATE INDEX finance_providerevent_invoice_id_72e44eea ON public.finance_providerevent USING btree (invoice_id);
CREATE UNIQUE INDEX finance_providerevent_pkey ON public.finance_providerevent USING btree (id);
CREATE UNIQUE INDEX finance_providerevent_provider_transaction_id_key ON public.finance_providerevent USING btree (provider_transaction_id);
-- enabled=O
CREATE CONSTRAINT TRIGGER event_posting_complete AFTER INSERT ON public.finance_providerevent DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_event_posting_complete();
-- enabled=O
CREATE TRIGGER provider_event_guard BEFORE INSERT ON public.finance_providerevent FOR EACH ROW EXECUTE FUNCTION fcp_provider_event_guard();
-- enabled=O
CREATE TRIGGER provider_event_immutable BEFORE DELETE OR UPDATE ON public.finance_providerevent FOR EACH ROW EXECUTE FUNCTION fcp_financial_immutable();
```

### finance_refundobligation

Application model authority: [finance/models.py](../../backend/apps/finance/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `amount_irr` | `bigint` | No | `—` |
| `provider_request_key` | `character varying(100)` | No | `—` |
| `state` | `character varying(16)` | No | `—` |
| `last_error_code` | `character varying(40)` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `updated_at` | `timestamp with time zone` | No | `statement_timestamp()` |
| `charge_event_id` | `uuid` | No | `—` |
| `confirmed_event_id` | `uuid` | Yes | `—` |
| `invoice_id` | `uuid` | No | `—` |

```sql
-- finance_refundobliga_charge_event_id_9d099973_fk_finance_p (validated=True)
FOREIGN KEY (charge_event_id) REFERENCES finance_providerevent(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_refundobliga_confirmed_event_id_8034b747_fk_finance_p (validated=True)
FOREIGN KEY (confirmed_event_id) REFERENCES finance_providerevent(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_refundobliga_invoice_id_91ae2735_fk_finance_i (validated=True)
FOREIGN KEY (invoice_id) REFERENCES finance_invoice(id) DEFERRABLE INITIALLY DEFERRED;
-- finance_refundobligation_charge_event_id_key (validated=True)
UNIQUE (charge_event_id);
-- finance_refundobligation_confirmed_event_id_key (validated=True)
UNIQUE (confirmed_event_id);
-- finance_refundobligation_pkey (validated=True)
PRIMARY KEY (id);
-- finance_refundobligation_provider_request_key_key (validated=True)
UNIQUE (provider_request_key);
-- refund_confirmation_coherent (validated=True)
CHECK ((((confirmed_event_id IS NOT NULL) AND ((state)::text = 'CONFIRMED'::text)) OR ((confirmed_event_id IS NULL) AND ((state)::text = ANY ((ARRAY['PENDING'::character varying, 'RUNNING'::character varying])::text[])))));
-- refund_obligation_complete (validated=True)
TRIGGER DEFERRABLE INITIALLY DEFERRED;
-- refund_positive_amount (validated=True)
CHECK ((amount_irr > 0));
-- refund_state_valid (validated=True)
CHECK (((state)::text = ANY ((ARRAY['PENDING'::character varying, 'RUNNING'::character varying, 'CONFIRMED'::character varying])::text[])));
CREATE UNIQUE INDEX finance_refundobligation_charge_event_id_key ON public.finance_refundobligation USING btree (charge_event_id);
CREATE UNIQUE INDEX finance_refundobligation_confirmed_event_id_key ON public.finance_refundobligation USING btree (confirmed_event_id);
CREATE INDEX finance_refundobligation_invoice_id_91ae2735 ON public.finance_refundobligation USING btree (invoice_id);
CREATE UNIQUE INDEX finance_refundobligation_pkey ON public.finance_refundobligation USING btree (id);
CREATE INDEX finance_refundobligation_provider_request_key_13df7906_like ON public.finance_refundobligation USING btree (provider_request_key varchar_pattern_ops);
CREATE UNIQUE INDEX finance_refundobligation_provider_request_key_key ON public.finance_refundobligation USING btree (provider_request_key);
CREATE INDEX refund_pending_updated_idx ON public.finance_refundobligation USING btree (state, updated_at, id);
-- enabled=O
CREATE CONSTRAINT TRIGGER refund_obligation_complete AFTER INSERT OR UPDATE ON public.finance_refundobligation DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fcp_refund_obligation_complete();
-- enabled=O
CREATE TRIGGER refund_obligation_guard BEFORE INSERT OR DELETE OR UPDATE ON public.finance_refundobligation FOR EACH ROW EXECUTE FUNCTION fcp_refund_obligation_guard();
```

### public_auth_otpchallenge

Application model authority: [public_auth/models.py](../../backend/apps/public_auth/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `purpose` | `character varying(16)` | No | `—` |
| `email` | `character varying(254)` | Yes | `—` |
| `selected_category` | `character varying(16)` | Yes | `—` |
| `eligible` | `boolean` | No | `—` |
| `code_digest` | `character varying(64)` | No | `—` |
| `mail_payload_ciphertext` | `text` | Yes | `—` |
| `created_at` | `timestamp with time zone` | No | `—` |
| `expires_at` | `timestamp with time zone` | No | `—` |
| `consumed_at` | `timestamp with time zone` | Yes | `—` |
| `invalidated_at` | `timestamp with time zone` | Yes | `—` |
| `failed_attempts` | `smallint` | No | `—` |
| `delivery_status` | `character varying(16)` | No | `—` |
| `delivery_attempts` | `smallint` | No | `—` |
| `next_attempt_at` | `timestamp with time zone` | No | `—` |
| `lease_until` | `timestamp with time zone` | Yes | `—` |
| `subject_user_id` | `uuid` | Yes | `—` |
| `channel` | `character varying(16)` | No | `'EMAIL'::character varying` |
| `phone` | `character varying(13)` | Yes | `—` |

```sql
-- otp_channel_contact_delivery (validated=True)
CHECK (((((channel)::text = 'EMAIL'::text) AND (email IS NOT NULL) AND (phone IS NULL)) OR (((channel)::text = 'PHONE_DEMO'::text) AND (delivery_attempts = 0) AND ((delivery_status)::text = ANY ((ARRAY['SUPPRESSED'::character varying, 'INVALIDATED'::character varying, 'EXPIRED'::character varying])::text[])) AND (email IS NULL) AND (lease_until IS NULL) AND (mail_payload_ciphertext IS NULL) AND (phone IS NOT NULL) AND ((phone)::text ~ '^\+989[0-9]{9}$'::text) AND (NOT (((phone)::text ~ '[^+0-9]'::text) AND (phone IS NOT NULL))))));
-- otp_delivery_state (validated=True)
CHECK (((delivery_status)::text = ANY ((ARRAY['PENDING'::character varying, 'LEASED'::character varying, 'SENT'::character varying, 'SUPPRESSED'::character varying, 'FAILED'::character varying, 'EXPIRED'::character varying, 'INVALIDATED'::character varying])::text[])));
-- otp_expiry_after_creation (validated=True)
CHECK ((expires_at > created_at));
-- otp_max_delivery_attempts (validated=True)
CHECK ((delivery_attempts <= 3));
-- otp_max_failures (validated=True)
CHECK ((failed_attempts <= 5));
-- otp_purpose_context (validated=True)
CHECK (((((purpose)::text = 'REGISTRATION'::text) AND ((selected_category)::text = ANY ((ARRAY['ATHLETE'::character varying, 'COACH'::character varying])::text[])) AND (selected_category IS NOT NULL) AND (subject_user_id IS NULL)) OR (((purpose)::text = 'LOGIN'::text) AND (selected_category IS NULL))));
-- public_auth_otpchall_subject_user_id_b30577d3_fk_accounts_ (validated=True)
FOREIGN KEY (subject_user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- public_auth_otpchallenge_delivery_attempts_check (validated=True)
CHECK ((delivery_attempts >= 0));
-- public_auth_otpchallenge_failed_attempts_check (validated=True)
CHECK ((failed_attempts >= 0));
-- public_auth_otpchallenge_pkey (validated=True)
PRIMARY KEY (id);
CREATE INDEX otp_due_delivery ON public.public_auth_otpchallenge USING btree (next_attempt_at) WHERE ((delivery_status)::text = ANY ((ARRAY['PENDING'::character varying, 'LEASED'::character varying])::text[]));
CREATE INDEX otp_email_purpose_created ON public.public_auth_otpchallenge USING btree (email, purpose, created_at);
CREATE INDEX otp_phone_purpose_created ON public.public_auth_otpchallenge USING btree (phone, purpose, created_at);
CREATE UNIQUE INDEX public_auth_otpchallenge_pkey ON public.public_auth_otpchallenge USING btree (id);
CREATE INDEX public_auth_otpchallenge_subject_user_id_b30577d3 ON public.public_auth_otpchallenge USING btree (subject_user_id);
```

### public_auth_publicsession

Application model authority: [public_auth/models.py](../../backend/apps/public_auth/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `refresh_digest` | `character varying(64)` | No | `—` |
| `created_at` | `timestamp with time zone` | No | `—` |
| `expires_at` | `timestamp with time zone` | No | `—` |
| `revoked_at` | `timestamp with time zone` | Yes | `—` |
| `user_id` | `uuid` | No | `—` |

```sql
-- public_auth_publicsession_pkey (validated=True)
PRIMARY KEY (id);
-- public_auth_publicsession_refresh_digest_key (validated=True)
UNIQUE (refresh_digest);
-- public_auth_publicsession_user_id_194608ff_fk_accounts_user_id (validated=True)
FOREIGN KEY (user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- public_session_expiry_after_creation (validated=True)
CHECK ((expires_at > created_at));
CREATE UNIQUE INDEX public_auth_publicsession_pkey ON public.public_auth_publicsession USING btree (id);
CREATE INDEX public_auth_publicsession_refresh_digest_2acd8520_like ON public.public_auth_publicsession USING btree (refresh_digest varchar_pattern_ops);
CREATE UNIQUE INDEX public_auth_publicsession_refresh_digest_key ON public.public_auth_publicsession USING btree (refresh_digest);
CREATE INDEX public_auth_publicsession_user_id_194608ff ON public.public_auth_publicsession USING btree (user_id);
CREATE INDEX public_session_active_expiry ON public.public_auth_publicsession USING btree (expires_at) WHERE (revoked_at IS NULL);
CREATE INDEX public_session_user_expiry ON public.public_auth_publicsession USING btree (user_id, expires_at);
```

### security_audit_event

Application model authority: [security_audit/models.py](../../backend/apps/security_audit/models.py).

| Column | Exact PostgreSQL type | Nullable | SQL default / identity |
| --- | --- | --- | --- |
| `id` | `uuid` | No | `—` |
| `action` | `character varying(48)` | No | `—` |
| `outcome` | `character varying(16)` | No | `—` |
| `occurred_at` | `timestamp with time zone` | No | `—` |
| `target_reference` | `uuid` | Yes | `—` |
| `operator_id` | `character varying(64)` | No | `—` |
| `unverified_operator_claim` | `character varying(64)` | No | `—` |
| `correlation_id` | `uuid` | No | `—` |
| `reason` | `character varying(240)` | No | `—` |
| `administrator_actor_id` | `uuid` | Yes | `—` |
| `target_id` | `uuid` | Yes | `—` |
| `actor_user_id` | `uuid` | Yes | `—` |
| `metadata` | `jsonb` | No | `—` |
| `resource_kind` | `character varying(32)` | No | `—` |
| `resource_reference` | `uuid` | Yes | `—` |

```sql
-- security_audit_event_actor_user_id_5868a363_fk_accounts_user_id (validated=True)
FOREIGN KEY (actor_user_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- security_audit_event_administrator_actor__5859d454_fk_accounts_ (validated=True)
FOREIGN KEY (administrator_actor_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
-- security_audit_event_pkey (validated=True)
PRIMARY KEY (id);
-- security_audit_event_target_id_2bfff1c9_fk_accounts_user_id (validated=True)
FOREIGN KEY (target_id) REFERENCES accounts_user(id) DEFERRABLE INITIALLY DEFERRED;
CREATE INDEX audit_occurred_idx ON public.security_audit_event USING btree (occurred_at);
CREATE INDEX audit_target_time_idx ON public.security_audit_event USING btree (target_reference, occurred_at);
CREATE INDEX security_audit_event_actor_user_id_5868a363 ON public.security_audit_event USING btree (actor_user_id);
CREATE INDEX security_audit_event_administrator_actor_id_5859d454 ON public.security_audit_event USING btree (administrator_actor_id);
CREATE UNIQUE INDEX security_audit_event_pkey ON public.security_audit_event USING btree (id);
CREATE INDEX security_audit_event_target_id_2bfff1c9 ON public.security_audit_event USING btree (target_id);
-- enabled=O
CREATE TRIGGER phase2_business_audit_guard BEFORE INSERT OR DELETE OR UPDATE ON public.security_audit_event FOR EACH ROW EXECUTE FUNCTION fcp_phase2_audit_guard();
```

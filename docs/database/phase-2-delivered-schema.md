# Phase2 observed schema increments

This is executed schema evidence, distinct from the [approved design](phase-2-proposed-schema.md). P2-017 forward/no-op migration on the guarded synthetic target observed **32 physical tables** and preserved8existing identity/security tables and the private fixture. [Rehearsal](../verification/p2-017/populated-migration-preservation.json), [read-only runtime introspection/privileges](../verification/p2-017/actual-schema-and-runtime-privileges.json). This does not establish final academic acceptance or resolve EXT-01.

## P2-020 operational metadata (reviewed complete)

No model/table/migration change from019; the existing32-table inventory is preserved. WorkItem reuses existing finite kinds/states, singleton scheduling and immutable deletion scope. Orphan DELETE_SCOPE uses resource_type engagement, its UUID as resource_id, and finite scope file_id/effective_deletion_at/time_basis; this is opaque resource metadata, not a new FK or medical snapshot. Interrupted multipart clearance remains BLOCKED with a safe finite code and is explicitly reverified by the operator. Existing status/retry fields remain mutable; identity/effective time cannot be postponed. Current privacy metadata export already includes these deletion records for future021/022. [Actual020 evidence](../verification/p2-020/README.md).


## P2-019 deletion-time integrity

Forward `engagements.0008_deletion_work_integrity` adds a PostgreSQL trigger, not a table or clinical-history payload. Existing WorkItem DELETE_SCOPE scope carries finite resource/field/revision/epoch identifiers plus `effective_deletion_at` and `time_basis`. New operations use EXACT; legacy section/file marker timestamps are retained exactly. Legacy optional-field history lacking a recoverable exact time uses the earlier engagement requested_at as CONSERVATIVE_LOWER_BOUND, explicitly not a reconstructed exact event time.

Deletion work identity/kind/dedupe/resource/scope/created_at cannot change or be deleted. Retry/due/state/completion metadata remain mutable for the singleton; no business gate is acquired inside the work trigger. Runtime fcp_app cannot DELETE/TRUNCATE this history. No erased medical text or private file content is stored in scope/audit. Existing section deletion marker and attachment state/quotas are reused.

[Populated rehearsal](../verification/p2-019/populated-migration-preservation.json) applied0008, preserved8existing identity/security tables/private fixture, observed32tables and a repeat no-op/model-state match. [Runtime role check](../verification/p2-019/runtime-deletion-integrity.json) observed59known deletion work rows,0missing effective timestamps,6explicit conservative legacy bounds, and rejected scope mutation/DELETE/TRUNCATE under fcp_app with all attempted mutations rolled back. These counts describe that synthetic checkpoint, not an academic table target or completed backup/restore.


## Cumulative physical inventory

The32names below come from PostgreSQL introspection, not Django model/proxy counts. Categories explain responsibility; they do not invent an academic count target.

| Classification | Actual tables |
| --- | --- |
| Business14 | accounts_user, accounts_athleteprofile, accounts_coachprofile; coaching_coachoffering, coaching_servicepackage; engagements_engagement; assessments_assessmentsection, assessments_consentgrant, assessments_attachment; finance_invoice, finance_paymentattempt, finance_providerevent, finance_ledgerposting, finance_refundobligation |
| Security/operational support9 | public_auth_otpchallenge, public_auth_publicsession; admin_security_admintotpdevice, admin_security_enrollmentgrant, admin_security_recoverycode; security_audit_event; engagements_commandreceipt, engagements_workitem; finance_mocktransaction |
| Framework/permission joins9 | accounts_user_groups, accounts_user_user_permissions, auth_group, auth_group_permissions, auth_permission, django_admin_log, django_content_type, django_migrations, django_session |

Phase1 supplied18physical tables; the14Phase2 additions are11business and3support tables. Proxy Admin models add permissions/metadata without physical tables. No extra table is created to meet an assumed semester minimum. P2-024 consolidates the actual cumulative ERD and documentation after implementation/review.

## Attachment increment

`assessments.0006_private_attachments` creates the Attachment table and row checks/indexes;0007 installs the authoritative identity/quota trigger and revokes runtime DELETE/TRUNCATE. Actual runtime fcp_app may UPDATE metadata through the approved operation; SQL constraints/trigger still apply. Existing ledger/provider/audit UPDATE/DELETE/TRUNCATE denials remain intact in the same read-only probe. Infrastructure/table owners remain trusted; this is not a claim against privileged operator tampering.

```mermaid
erDiagram
  engagements_engagement ||--o{ assessments_assessmentsection : engagement
  assessments_assessmentsection ||--o{ assessments_consentgrant : version_consent
  assessments_assessmentsection ||--o{ assessments_attachment : sensitive_only
  assessments_attachment {
    uuid id PK
    uuid section_id FK
    bigint content_revision "immutable upload AEAD revision"
    bigint shared_revision "nullable consented association"
    varchar state
    varchar io_state
    integer reserved_bytes
    integer plaintext_bytes
    varchar object_key UK
    uuid object_generation
    varchar encryption_kid
    varchar nonce
    varchar ciphertext_sha256
    bigint access_epoch
    varchar upload_digest
    timestamptz reservation_due_at
    timestamptz deleted_at
    timestamptz physical_verified_at
    timestamptz created_at
    timestamptz updated_at
  }
```

The section FK uses PROTECT and the database enforces SENSITIVE association. Opaque key/owner/generation/upload revision/processed size are immutable. Separate nullable shared_revision avoids reencrypting or mutating immutable upload identity when multiple draft saves precede explicit sharing. FileView.revision exposes access_epoch for optimistic deletion; it is not a clinical value. The table stores no original filename, plaintext file, medical text or usable access URL.

Retained states reserve actual processed1..10MiB; all non-DELETED states count toward per-engagement10files/50MiB. Pending/uncertain cleanup never frees quota. The PostgreSQL gate/trigger rejects concurrent or direct unsafe over-allocation, size changes and unsupported association/type. DELETED requires SETTLED IO, actual verification timestamp, zero reserved bytes and cleared encryption/digest/shared metadata; terminal metadata cannot be resurrected. External absence is verified by the service, not claimed to be observable by a SQL check. The guard preserves the earliest effective deletion timestamp.

Indexes cover section/upload revision/state, recovery due time and deletion due time. Current non-medical privacy export adds attachment identity/version/epoch/deletion metadata, not plaintext/ciphertext/key values. P2-019/020 still own full retention/settlement/orphan recovery and021/022 matched backups/current-manifest restoration. Current17 implementation/review status is linked from README; schema existence alone establishes no complete acceptance set.

## P2-021 checkpoint inventory

No model/schema/migration change;32physical tables remain. Actual encrypted custom-dump TOC contains every application/framework table and all6finance tables, including MockTransaction, ProviderEvent and immutable LedgerPosting. Snapshot/source fingerprints and checksums are operator metadata outside the application DB, not artificial academic tables. [Actual dump inventory and source-qualified evidence](../verification/p2-021/README.md). JSONBmedical envelopes stay encrypted; no sensitive payload enters the current privacy metadata. Shared pure OPEN_STATES/effective_lifecycle extraction changes no migration state.

## P2-022 restore inventory and constraints

No application table, model or migration added;32tables remain. New isolated restore databases contain the same authenticated complete schema and ALLMock checkpoint. Only the offline clone owner may temporarily suspend two named lifecycle/capacity assignment triggers inside a savepoint after exact target checks; history/financial/immutability constraints remain. Financial constraints are deferred only through canonical closure/debt writes and checked before original triggers are restored unchanged; rollback restoresDDL and data. Source/runtime trigger functions/grants are not modified. The fault regression creates/removes only its uniquely named test trigger/function in an unready disposable component database, never source tables or user data. [Actual source-hashed cases and funded restore](../verification/p2-022/README.md).

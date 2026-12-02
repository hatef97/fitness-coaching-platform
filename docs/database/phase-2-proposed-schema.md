# Phase 2 proposed cumulative physical design

**Current storage authority: owner approved2026-12-02:** [ADR0010](../adr/0010-proposed-silo-academic-storage.md) selects PGSTY SILO RELEASE.2026-11-12T00-00-00Z-distroless at the exact published multi-platform manifest digest sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. SILO is a MinIO-derived S3-compatible fork, NOT official MinIO. Academic qualification EXT-03 requires professor confirmation, not yet obtained. Keep minio==7.2.20, CP2-01v0.2.1/current authorization/encryption/30-day retention/effective-deletion-derived7-day expiry and all acceptance IDs/outcomes. Earlier evaluation-only/adoption-pending statements retain their historical scope and no longer block implementation. P2-024 must prove clean pinned installation or verified license-compliant offline installation before final delivery; no fresh pull/signature/attestation verification is inferred.

**Current owner authority:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority.

**CP2-01 v0.2 documentation baseline:** approved in principle with conditions; final owner review pending, not implemented. MinIO remains the academic storage requirement; SILO evaluation only. [Amendment](../specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../adr/0009-cp2-01-academic-operational-boundaries.md).

**PROPOSED ONLY, 2026-11-25.** No model/migration/table has been created or database queried for this plan. Existing18-table inventory is from the delivered [Phase1 physical catalog](phase-1-physical-erd.md) and inspected model/migration source; new schema is proposed, not introspected. [Technical plan](../specifications/phase-2-technical-plan.md) owns commands/locks/crypto/recovery; approved [specification](../specifications/phase-2-specification.md) owns behavior.

## Inventory and conventions

| Class | Existing | New | Proposed cumulative |
| --- | --- | --- | --- |
| Business-domain | 3 | 11 | 14 |
| Application-owned security/operational/provider support | 6 | 3 | 9 |
| Framework/integration | 9 | 0 | 9 |
| Total | 18 | 14 | 32 |

This classification is engineering accounting, not academic table-count compliance. No table is added to reach EXT-01. New domain/support PKs are UUIDv4. Existing framework PK types are unchanged. Every new FK is explicitly listed below; references are single-owner many-to-one unless UNIQUE marks one-to-one. ORM deletion policy PROTECT is implemented with physical restrictive FK behavior; no runtime cascade can erase financial/contract/deletion obligations. Defaults shown are intended ORM/server defaults where meaningful, not an assertion about generated SQL today. UTC timestamptz and database decision time are used; sensitive JSONB never contains plaintext at rest.

## Existing tables and proposed additive modifications

| Existing table | Class | Phase 2 handling |
| --- | --- | --- |
| accounts_user | business | Existing identity/role/security fields unchanged; public and Admin category boundaries remain. |
| accounts_athleteprofile | business | Add participation_status UNKNOWN/ADULT_DECLARED/UNDERAGE_DECLARED default UNKNOWN, participation_epoch bigint default0, participation_updated_at timestamptz NULL; no numeric age/DOB duplicated here. |
| accounts_coachprofile | business | Existing credential_verified remains credential status, never inferred true from DEMO_ELIGIBLE. |
| public_auth_otpchallenge | support | Unchanged challenge/delivery storage. |
| public_auth_publicsession | support | Unchanged JWT/refresh/session authority and lock order. |
| admin_security_admintotpdevice | support | Unchanged encrypted TOTP/gate/replay. |
| admin_security_recoverycode | support | Unchanged emergency-code protection. |
| admin_security_enrollmentgrant | support | Unchanged controlled enrollment. |
| security_audit_event | support | Add nullable actor_user_id FK SET_NULL, resource_kind varchar32 default'', resource_reference uuid NULL, metadata jsonb default{}; bounded typed non-medical metadata only. Existing action/reason/Admin/operator policy remains; separate record_business_event interface. |
| accounts_user_groups | framework | Unchanged existing custom-User permission join. |
| accounts_user_user_permissions | framework | Unchanged existing permission join. |
| auth_group | framework | Unchanged. |
| auth_group_permissions | framework | Unchanged. |
| auth_permission | framework | Unchanged. |
| django_admin_log | framework | Unchanged; no medical models registered to emit sensitive object representations. |
| django_content_type | framework | Unchanged. |
| django_migrations | framework | Unchanged bookkeeping; future migration records only when authorized. |
| django_session | framework | Unchanged dedicated Admin sessions. |

The two modified tables are accounts_athleteprofile and security_audit_event. Extend the existing audit interface with a distinct typed business-event writer, not a broadened arbitrary metadata passthrough. Audit metadata permits only resource/section/file IDs, versions, state/reason codes and correlations; never payload, original filenames, signed tickets, keys or medical values. Existing Administrator audit actions, keys, code handling and actor semantics stay unchanged.

## Proposed tables

### coaching_coachoffering

Owner: **coaching**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Professional/offer aggregate identity |
| coach_profile_id | uuid FK UNIQUE | required; accounts_coachprofile | One offering record per existing Coach |
| introduction | text | '' | Public professional introduction |
| specialties | jsonb | [] | Distinct TRAINING/NUTRITION strings |
| collaboration_conditions | text | '' | Public commercial conditions |
| eligibility | varchar(20) | UNVERIFIED | UNVERIFIED/DEMO_ELIGIBLE/REVOKED |
| provenance_code | varchar(32) | '' | DEMO_CONTROLLED only for eligible demo |
| provisioned_by | varchar(64) | '' | Verified operator identity, not public |
| provisioned_at | timestamptz NULL | NULL | Controlled qualification provenance |
| capacity_limit | integer | 0 | One total across services; 0 means full |
| occupied_count | integer | 0 | DB-trigger-maintained materialized state occupancy |
| revision | bigint | 0 | Optimistic ETag / public projection version |
| created_at / updated_at | timestamptz | DB clock | Audit timestamps |

**Constraints/cardinality:** FK to Coach role profile; capacity_limit>=0, 0<=occupied_count<=capacity_limit; eligibility enum; DEMO_ELIGIBLE implies provenance DEMO_CONTROLLED/operator/time present; specialties schema validated. Eligible-demo flag never modifies accounts_coachprofile.credential_verified.

**Indexes:** UNIQUE(coach_profile_id); (eligibility,updated_at,id) directory; no clinical/public contact index.

**Mutation/lifecycle:** Owned public text/specialties/capacity via commands; eligibility only verified operator; occupied_count only state trigger.

**Deletion/retention:** PROTECT profile while referenced; soft deactivation, no public physical deletion.

### coaching_servicepackage

Owner: **coaching**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Offer identity |
| offering_id | uuid FK | required; coaching_coachoffering | Owner aggregate |
| service_type | varchar(12) | required | TRAINING/NUTRITION only |
| title | varchar(160) | required | Public title |
| description | text | required | Public service description |
| duration_days | integer | required | Positive whole 24-hour days |
| price_irr | bigint | required | Positive integer IRR; divisible by10 |
| revision_count | integer | 0 | Nonnegative promised revisions; no delivery implementation |
| is_available | boolean | false | Explicit future-sale availability |
| revision | bigint | 0 | ETag / snapshot source revision |
| created_at / updated_at | timestamptz | DB clock | Change metadata |

**Constraints/cardinality:** CHECK service type, duration_days>0, price_irr>0 AND price_irr%10=0, revision_count>=0; public schema text/body bounds in API contract; owner immutable.

**Indexes:** (offering_id,is_available,service_type,id); FK index; no medical data.

**Mutation/lifecycle:** Owner text/price/duration/revisions/availability through coaching commands; changes increment revision.

**Deletion/retention:** FK PROTECT; referenced packages cannot be deleted. Public command is deactivate; no physical-delete route.

### engagements_engagement

Owner: **engagements**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Business aggregate/root |
| athlete_profile_id | uuid FK | required; accounts_athleteprofile | Athlete owner |
| offering_id | uuid FK | required; coaching_coachoffering | Associated Coach |
| package_id | uuid FK | required; coaching_servicepackage | Historical selected offer |
| service_type | varchar(12) | required | Immutable selected type |
| state | varchar(24) | REQUESTED | Canonical state; see TP3 |
| closure_reason | varchar(40) | '' | Typed non-medical system/user reason code |
| commercial_snapshot | jsonb | required | title/description/conditions/package_revision only; no assessment |
| price_irr / duration_days / revision_count | bigint / integer / integer | required | Immutable typed commercial values; merged into API snapshot |
| requested_at / response_due_at | timestamptz | required | response_due=requested+72h |
| accepted_at / payment_due_at | timestamptz NULL | NULL | payment_due=accepted+48h |
| activated_at / ends_at | timestamptz NULL | NULL | ends=activated+duration*86400s |
| closed_at | timestamptz NULL | NULL | Effective terminal cutoff, not late worker time |
| access_epoch | bigint | 0 | Increments for closure or access-affecting transition |
| private_reason | jsonb NULL | NULL | AEAD envelope of optional free-text reason, privacy-cleaned |
| version | bigint | 0 | Optimistic concurrency revision |
| created_at / updated_at | timestamptz | DB clock | Recorded/materialized timestamps |

**Constraints/cardinality:** Partial UNIQUE(athlete_profile_id,offering_id,service_type) WHERE state IN ('REQUESTED','ACCEPTED','ACTIVE'); FK package must match offering/type via deferred constraint trigger; typed snapshot values valid; timestamp/state coherence; terminal iff closed_at present; immutable parties/package/snapshot/typed terms after insertion. State trigger checks allowed edges/guards and maintains occupied_count; controlled commands materialize effective expiry before uniqueness/capacity decisions.

**Indexes:** (offering_id,state,response_due_at,id); (state,payment_due_at,id); (state,ends_at,id); (athlete_profile_id,created_at,id); partial retention(closed_at) terminal.

**Mutation/lifecycle:** State/timestamps/access_epoch/version through transition module only; snapshots immutable; private_reason cleared by privacy cleanup.

**Deletion/retention:** All identity/offer FKs PROTECT; no generic deletion; retained contract history contains no assessment values.

### assessments_assessmentsection

Owner: **assessments**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Section identity |
| engagement_id | uuid FK | required; engagements_engagement | Single cooperation scope |
| kind | varchar(12) | required | INITIAL/SENSITIVE |
| schema_version | integer | 1 | Logical JSON Schema version |
| draft_payload | jsonb NULL | NULL | AEAD JSONB envelope; decrypted logical JSON is schema validated |
| shared_payload | jsonb NULL | NULL | Only current consented AEAD JSONB envelope |
| draft_revision / shared_revision | bigint / bigint | 0 | Monotone content versions; not medical hashes |
| access_epoch | bigint | 0 | Invalidates signed grants |
| deletion_effective_at / purge_due_at | timestamptz NULL | NULL | Logical revocation and post-close cleanup |
| updated_at | timestamptz | DB clock | Modification metadata |

**Constraints/cardinality:** UNIQUE(engagement_id,kind); kind enum; schema_version=1; nonnegative revisions/epoch; envelope shape CHECK object with alg/kid/nonce/ciphertext; source payload schema validated before encryption and after decryption. Deleted payload columns NULL. Shared version is fixed before activation. No old medical-version table.

**Indexes:** (engagement_id,kind); partial(purge_due_at) where nonnull; no plaintext-body indexes.

**Mutation/lifecycle:** Owner draft/replacement through commands; coach never writes; no CAS overwrite of changed revisions.

**Deletion/retention:** FK PROTECT; after cleanup retain opaque section ID/revisions/tombstone only; clear all medical payload and private reason copies.

### assessments_consentgrant

Owner: **assessments**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Consent evidence identity |
| section_id | uuid FK | required; assessments_assessmentsection | Precise section |
| shared_revision | bigint | required | Version explicitly consented |
| recipient_offering_id | uuid FK | required; coaching_coachoffering | Named associated Coach |
| purpose | varchar(32) | required | INITIAL_REVIEW_THROUGH_ACTIVE / ACTIVE_COACHING |
| notice_version | integer | 1 | Exact Persian consent text version |
| scope_code | varchar(32) | ENGAGEMENT_CURRENT_SECTION | Recipient/purpose/lifecycle duration notice |
| granted_at | timestamptz | DB clock | Explicit owner action |
| revoked_at | timestamptz NULL | NULL | Withdrawn/superseded/closed |
| revocation_reason | varchar(32) | '' | Typed non-medical cause |

**Constraints/cardinality:** Partial UNIQUE(section_id) WHERE revoked_at IS NULL; positive shared_revision/notice_version; recipient must equal engagement.offering via constraint trigger; active consent's revision must equal section.shared_revision. No copied medical text/body hash; effective duration additionally bounded by state/deadlines.

**Indexes:** (section_id,shared_revision); (recipient_offering_id,granted_at,id).

**Mutation/lifecycle:** Grant immutable except monotone revocation; no un-revoke. Replacement creates new grant.

**Deletion/retention:** FK PROTECT; retained non-medical consent evidence, no medical payload; ordinary consent does not grant Admin access.

### assessments_attachment

Owner: **assessments**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Opaque file identity |
| section_id | uuid FK | required; assessments_assessmentsection | SENSITIVE section only |
| content_revision | bigint | required | Draft/shared version association |
| shared_revision | bigint NULL | NULL until explicit file sharing | Separate consented association; immutable content_revision remains the upload-time AEAD revision when drafts are saved multiple times before sharing |
| state | varchar(24) | STAGED | STAGED/READY/SHARED/SUPERSEDED/DELETE_PENDING/DELETED/FAILED |
| media_type | varchar(32) | required | image/jpeg,image/png,application/pdf |
| reserved_bytes | integer | required; validated processed bytes1..10485760 | Atomically reserved actual processed retained bytes before encrypted PUT |
| io_state | varchar(16) | STAGED | STAGED/UPLOADING/UNCERTAIN/SETTLED; bounded single-request IO truth, no fencing token |
| plaintext_bytes | integer NULL | NULL | Processed retained size, <=10MiB |
| object_key | varchar(200) UNIQUE | random; required | Environment/engagement/file UUIDs, never PII |
| object_generation | uuid | uuid4 | Immutable output generation |
| encryption_kid | varchar(32) NULL | NULL until processing; required READY/SHARED | Dedicated file-encryption key identifier; cleared after verified purge |
| nonce | varchar(24) NULL | NULL until processing; required READY/SHARED | Fresh 96-bit AEAD nonce encoded base64; cleared after purge |
| ciphertext_sha256 | char(64) NULL | NULL | Integrity inventory of encrypted bytes, not medical plaintext hash |
| access_epoch | bigint | 0 | Per-file revocation |
| upload_digest | char(64) NULL | NULL | Keyed request digest for retry identity; clear on purge |
| reservation_due_at | timestamptz | now+15min | Pending single-request upload cleanup cutoff; not a browser finalization window |
| deleted_at / physical_verified_at | timestamptz NULL | NULL | Logical versus verified removal |
| created_at / updated_at | timestamptz | DB clock | Safe metadata |

**Constraints/cardinality:** FK must reference sensitive section; checked state/MIME/size/IO enums; READY/SHARED/SUPERSEDED requires plaintext_bytes, key ID, nonce and ciphertext digest; DELETED requires physical_verified_at and no unresolved PUT writer. UNIQUE(object_key) permanent; trigger under business gate enforces section/engagement retained count+bytes+reservations, not frontend declarations. Any positive processed-size reservation delta commits before PUT; uncertain writes keep quota and cannot claim physical completion. Versioning disabled; unexpected versions still enumerated for cleanup.

**Indexes:** (section_id,content_revision,state); (state,reservation_due_at,id); (state,deleted_at,id).

**Mutation/lifecycle:** State/metadata by one authenticated upload operation; key/owner/generation immutable; no original filename retained. DB reservation, encrypted PUT and READY publication are internal stages, not separate browser init/finalize APIs. Uncertain writes stay pending until settled and physical absence can be verified.

**Deletion/retention:** FK PROTECT; DELETED metadata retains opaque object key/generation for recovery scopes while encryption_kid/nonce/ciphertext/upload digests are cleared after verified cleanup; all controlled object versions/derivatives covered. The non-identifying opaque key is not file content or a live access link.

### finance_invoice

Owner: **finance**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Invoice identity |
| engagement_id | uuid FK UNIQUE | required; engagements_engagement | One invoice per accepted Engagement |
| amount_irr | bigint | required | Frozen engagement price |
| currency | char(3) | IRR | No other currency |
| primary_charge_event_id | uuid FK UNIQUE NULL | NULL; finance_providerevent | Single service-granting receipt |
| created_at | timestamptz | DB clock | Issued at acceptance |

**Constraints/cardinality:** Positive amount divisible by10; currency=IRR; amount equals engagement.price_irr via deferred trigger; immutable invoice amount/engagement after INSERT; primary charge may be assigned once, must bind verified matching charge and cannot be cleared.

**Indexes:** UNIQUE(engagement_id); unique primary_charge_event_id where nonnull.

**Mutation/lifecycle:** Only initial creation and one primary-receipt linkage; no fee/tax/commission lines.

**Deletion/retention:** All FKs PROTECT; retain non-medical financial record.

### finance_paymentattempt

Owner: **finance**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Merchant attempt identity |
| invoice_id | uuid FK | required; finance_invoice | Owned invoice |
| request_key | uuid | required | Client command key bound to actor/invoice |
| provider_request_key | varchar(100) UNIQUE | derived from attempt UUID | Stable across retries |
| status | varchar(24) | CREATED | CREATED/PENDING/FAILED/CANCELLED/CONFIRMED |
| provider_charge_id | uuid NULL | NULL | Authoritative mock charge identity |
| last_checked_at / next_check_at | timestamptz NULL | NULL | Reconciliation schedule |
| created_at / updated_at | timestamptz | DB clock | Status metadata |

**Constraints/cardinality:** UNIQUE(invoice_id,request_key); partial UNIQUE(invoice_id) WHERE status IN ('CREATED','PENDING'); no blind re-initiation while uncertain; status monotone except PENDING to final; binding immutable.

**Indexes:** (status,next_check_at,id); (invoice_id,created_at,id).

**Mutation/lifecycle:** Only backend/provider observation updates status; no request outcome field directly changes domain status.

**Deletion/retention:** FK PROTECT; keep actual attempt history without gateway secrets.

### finance_providerevent

Owner: **finance**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Verified observation |
| provider_transaction_id | uuid UNIQUE | required | Immutable actual mock transaction identity |
| event_kind | varchar(24) | required | CHARGE_CONFIRMED/REFUND_CONFIRMED |
| disposition | varchar(16) | NORMAL | NORMAL/REFUND_ONLY; incorrect-amount actual IRR charges cannot activate |
| invoice_id | uuid FK | required; finance_invoice | Verified merchant binding |
| attempt_id | uuid FK NULL | NULL; finance_paymentattempt | May be null for independent extra charge |
| charge_event_id | uuid FK NULL | NULL; self | Refund's originating confirmed charge |
| amount_irr | bigint | required | Actual verified amount |
| currency | char(3) | IRR | Verified expected currency |
| provider_confirmed_at / observed_at | timestamptz | required / DB clock | Distinct provider and domain observation times |

**Constraints/cardinality:** UNIQUE(provider_transaction_id); positive actual IRR amount; NORMAL primary charge equals invoice amount, independently confirmed incorrect-amount IRR charge is REFUND_ONLY and refunded at its actual amount; refund requires charge_event and exact original amount/currency; no pending/failed result is a confirmed event; append-only SQL privileges plus mutation-reject trigger.

**Indexes:** (invoice_id,observed_at,id); (charge_event_id,event_kind).

**Mutation/lifecycle:** Immutable; confirmed data only after adapter verification, cross-checked against provider-owned receipt.

**Deletion/retention:** FK PROTECT; app runtime cannot UPDATE/DELETE/TRUNCATE.

### finance_ledgerposting

Owner: **finance**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | One balanced transfer posting |
| invoice_id | uuid FK | required; finance_invoice | Contract financial scope |
| source_charge_event_id | uuid FK | required; finance_providerevent | Money origin |
| provider_event_id | uuid FK NULL | NULL; finance_providerevent | Confirmed capture/refund cause; NULL only internal reclassification |
| business_key | varchar(140) UNIQUE | required | capture:<event>,move:<charge>,refund:<event> |
| kind | varchar(32) | required | CAPTURE_HOLD/CAPTURE_REFUND_DUE/HOLD_TO_REFUND_DUE/REFUND_CONFIRMED |
| from_bucket / to_bucket | varchar(24) / varchar(24) | required | Fixed allowed pairs; see TP6 |
| amount_irr | bigint | required | Exact positive IRR |
| occurred_at | timestamptz | DB clock | Committed domain observation |
| closure_reference | uuid NULL | NULL | Engagement/command cause for internal move |

**Constraints/cardinality:** Positive amount; from!=to; allowed kind/bucket pair; money origin/type/invoice bound by deferred trigger; sums cannot over-refund/over-move charge. Append-only SQL privileges AND mutation-reject trigger; only narrow posting function grants runtime insertion.

**Indexes:** UNIQUE(business_key); (invoice_id,occurred_at,id); (source_charge_event_id,kind).

**Mutation/lifecycle:** Immutable, append corrections with new actual cause; no medical/free-form metadata, commission or payout bucket.

**Deletion/retention:** All FKs PROTECT; no runtime UPDATE/DELETE/TRUNCATE; migrator owner remains trusted.

### finance_refundobligation

Owner: **finance**. Classification: **business**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Refund debt |
| charge_event_id | uuid FK UNIQUE | required; finance_providerevent | Exactly one full obligation per charge |
| invoice_id | uuid FK | required; finance_invoice | Ownership/history |
| amount_irr | bigint | required | Exact original confirmed charge |
| provider_request_key | varchar(100) UNIQUE | refund:<charge UUID> | Stable provider refund identity |
| state | varchar(16) | PENDING | PENDING/RUNNING/CONFIRMED |
| confirmed_event_id | uuid FK UNIQUE NULL | NULL; finance_providerevent | Actual full-refund confirmation |
| last_error_code | varchar(40) | '' | Bounded non-secret error class |
| created_at / updated_at | timestamptz | DB clock | Retry visibility |

**Constraints/cardinality:** Positive exact charge amount; state CONFIRMED iff confirmed_event_id nonnull and matches charge; no obligation without verified charge; amount/invoice/charge/key immutable.

**Indexes:** UNIQUE(charge_event_id); (state,updated_at,id).

**Mutation/lifecycle:** State/error by worker/domain module only; never discretionary Admin edit.

**Deletion/retention:** PROTECT all financial links; retained debt even after account/service closure.

### finance_mocktransaction

Owner: **finance Mock adapter (application DB authority; short separate transaction where needed)**. Classification: **support**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Provider-owned transaction |
| kind | varchar(8) | required | CHARGE/REFUND |
| merchant_request_key | varchar(100) | required | Idempotent provider request |
| invoice_reference | uuid | required; deliberately not FK | Opaque external merchant ref |
| parent_charge_id | uuid FK NULL | NULL; self | Refund origin |
| amount_irr | bigint | required | Provider received amount |
| currency | char(3) | IRR | Provider received currency |
| status | varchar(16) | PENDING | PENDING/SUCCESS/FAILED/CANCELLED |
| scenario | varchar(32) | SUCCESS | Guarded mock fixture behavior |
| resolve_after / confirmed_at | timestamptz NULL | NULL | Controllable authoritative mock resolution |
| created_at / updated_at | timestamptz | DB clock | Provider persistence |

**Constraints/cardinality:** UNIQUE(kind,merchant_request_key); partial UNIQUE(parent_charge_id) WHERE kind='REFUND'; positive amount; refund equals successful parent charge amount/currency via the Mock adapter and database constraint/trigger; terminal provider result immutable. No FK to app invoice avoids external-call transaction/FK lock coupling.

**Indexes:** (invoice_reference,created_at,id); (status,resolve_after,id).

**Mutation/lifecycle:** Only named backend Mock adapter operations; no generic public/Admin CRUD or client-authored authority. Same application DB role, separately committed short operations where the simulation needs them. Terminal Mock results remain immutable in live operation.

**Deletion/retention:** Self FK PROTECT; no medical/user contact/sensitive payload; controlled synthetic restore returns ALL Mock state and application DB to one matched checkpoint, discarding every post-checkpoint synthetic activity. Current privacy deletions/consent revocations are reapplied from verified current manifest before private readiness.

### engagements_commandreceipt

Owner: **engagements**. Classification: **support**.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Domain command receipt |
| actor_user_id | uuid FK NULL | NULL; accounts_user | Human actor or system scope |
| operation | varchar(48) | required | Finite approved command name |
| request_key | uuid | required | Idempotency-Key |
| request_hmac | char(64) NULL | required until privacy erasure | Keyed request identity, never raw medical values |
| resource_type / resource_id | varchar(32) / uuid | required | Stable output reference |
| status_code | smallint | required | Committed outcome code |
| created_at | timestamptz | DB clock | Command record |

**Constraints/cardinality:** UNIQUE(actor_user_id,operation,request_key) NULLS NOT DISTINCT or explicit system actor constant; same key/different request HMAC ->409; no cached medical JSON or signed grants; replay reauthorizes/re-reads current projection.

**Indexes:** (resource_type,resource_id); (created_at).

**Mutation/lifecycle:** Committed identity/result reference immutable; only request_hmac may be erased to NULL for privacy. Retired-body receipt returns 410 COMMAND_RETIRED after current authorization, never executes again or returns old content.

**Deletion/retention:** Actor FK SET_NULL; no body/result-content cache; receipt presence never overrides current guards.

### engagements_workitem

Owner: **operations/owning domain**. Classification: **support**. A small finite pending-work table; not a distributed queue.

| Field | Physical type / key | Null/default or reference | Meaning |
| --- | --- | --- | --- |
| id | uuid PK | uuid4 | Durable pending work/deletion identity |
| kind | varchar(32) | required | EXPIRE_ENGAGEMENT/VERIFY_PAYMENT/REFUND/DELETE_SCOPE/EXPIRE_RETENTION/CLEAN_ORPHAN/CHECK_CONSISTENCY |
| dedupe_key | varchar(160) UNIQUE | required | Finite kind/resource/generation |
| resource_type / resource_id | varchar(32) / uuid | opaque; required | No dynamic function path |
| scope | jsonb | {} | Whitelisted non-sensitive identifiers only |
| state | varchar(16) | PENDING | PENDING/RUNNING/RETRY/DONE/BLOCKED |
| due_at | timestamptz | required | Due time / retry schedule |
| attempts | integer | 0 | Nonnegative attempts |
| last_error_code | varchar(48) | '' | Safe bounded category |
| created_at / updated_at / completed_at | timestamptz / timestamptz / timestamptz NULL | DB clock / DB clock / NULL | Truthful progress |

**Constraints/cardinality:** checked finite kinds/states/attempts; unique dedupe key; DONE only after owning-domain confirmation. No patient content or FK cascade that erases required cleanup work.

**Indexes:** (state,due_at,id), (resource_type,resource_id).

**Mutation/lifecycle:** one process holds a PostgreSQL singleton lock; short state transactions end before domain locking/IO. After obtaining exclusive ownership, restart requeues interrupted RUNNING work. Stable domain idempotency keys and constraints prevent duplicate effects. No lease token/until, fencing sequence or privacy-journal sequence.

**Deletion/retention:** retain necessary non-medical pending/completion metadata for supported cleanup and current-state manifest export. During matched restore, current deletions/revocations from the verified manifest recreate necessary cleanup work before private access. No claim that ordinary work rows survive every older DB rollback automatically.

## Cumulative ERD

The key-only drawing includes all32 tables. Existing PK types follow the Phase1 physical catalog (session key varchar, ordinary Django framework IDs integer/bigint); unchanged complete columns remain in that catalog. The detailed proposed field catalog above is authoritative for new columns. Django FK referential syntax and circular invoice/event references are finalized in the migration steps below, not silently inferred from the diagram.

```mermaid
erDiagram
  accounts_user {
    uuid id PK
  }
  accounts_athleteprofile {
    uuid id PK
  }
  accounts_coachprofile {
    uuid id PK
  }
  public_auth_otpchallenge {
    uuid id PK
  }
  public_auth_publicsession {
    uuid id PK
  }
  admin_security_admintotpdevice {
    uuid id PK
  }
  admin_security_recoverycode {
    uuid id PK
  }
  admin_security_enrollmentgrant {
    uuid id PK
  }
  security_audit_event {
    uuid id PK
  }
  accounts_user_groups {
    int8 id PK
  }
  accounts_user_user_permissions {
    int8 id PK
  }
  auth_group {
    int4 id PK
  }
  auth_group_permissions {
    int8 id PK
  }
  auth_permission {
    int4 id PK
  }
  django_admin_log {
    int4 id PK
  }
  django_content_type {
    int4 id PK
  }
  django_migrations {
    int8 id PK
  }
  django_session {
    varchar session_key PK
  }
  coaching_coachoffering {
    uuid id PK
    uuid coach_profile_id FK
  }
  coaching_servicepackage {
    uuid id PK
    uuid offering_id FK
  }
  engagements_engagement {
    uuid id PK
    uuid athlete_profile_id FK
    uuid offering_id FK
    uuid package_id FK
  }
  assessments_assessmentsection {
    uuid id PK
    uuid engagement_id FK
  }
  assessments_consentgrant {
    uuid id PK
    uuid section_id FK
    uuid recipient_offering_id FK
  }
  assessments_attachment {
    uuid id PK
    uuid section_id FK
  }
  finance_invoice {
    uuid id PK
    uuid engagement_id FK
    uuid primary_charge_event_id FK
  }
  finance_paymentattempt {
    uuid id PK
    uuid invoice_id FK
    uuid provider_charge_id
  }
  finance_providerevent {
    uuid id PK
    uuid provider_transaction_id
    uuid invoice_id FK
    uuid attempt_id FK
    uuid charge_event_id FK
  }
  finance_ledgerposting {
    uuid id PK
    uuid invoice_id FK
    uuid source_charge_event_id FK
    uuid provider_event_id FK
  }
  finance_refundobligation {
    uuid id PK
    uuid charge_event_id FK
    uuid invoice_id FK
    uuid confirmed_event_id FK
  }
  finance_mocktransaction {
    uuid id PK
    uuid parent_charge_id FK
  }
  engagements_commandreceipt {
    uuid id PK
    uuid actor_user_id FK
    varchar resource_type / resource_id
  }
  engagements_workitem {
    uuid id PK
    varchar resource_type / resource_id
  }
  accounts_user ||--o| accounts_athleteprofile : existing_athlete
  accounts_user ||--o| accounts_coachprofile : existing_coach
  accounts_user ||--o{ public_auth_publicsession : existing_session
  accounts_user ||--o{ public_auth_otpchallenge : existing_login_subject
  accounts_user ||--o| admin_security_admintotpdevice : existing_mfa
  accounts_user ||--o{ admin_security_recoverycode : existing_recovery
  accounts_user ||--o{ admin_security_enrollmentgrant : existing_enrollment
  accounts_user ||--o{ security_audit_event : actor_or_target
  accounts_user ||--o{ accounts_user_groups : membership
  auth_group ||--o{ accounts_user_groups : group
  accounts_user ||--o{ accounts_user_user_permissions : permission
  auth_permission ||--o{ accounts_user_user_permissions : grants
  auth_group ||--o{ auth_group_permissions : grants
  auth_permission ||--o{ auth_group_permissions : granted
  django_content_type ||--o{ auth_permission : classifies
  accounts_user ||--o{ django_admin_log : existing_admin_actor
  django_content_type ||--o{ django_admin_log : existing_subject
  accounts_coachprofile ||--o| coaching_coachoffering : proposed_offering
  coaching_coachoffering ||--o{ coaching_servicepackage : owns
  accounts_athleteprofile ||--o{ engagements_engagement : owns
  coaching_coachoffering ||--o{ engagements_engagement : associated
  coaching_servicepackage ||--o{ engagements_engagement : selected
  engagements_engagement ||--o{ assessments_assessmentsection : two_section_kinds
  assessments_assessmentsection ||--o{ assessments_consentgrant : version_consent
  coaching_coachoffering ||--o{ assessments_consentgrant : recipient
  assessments_assessmentsection ||--o{ assessments_attachment : sensitive_only
  engagements_engagement ||--o| finance_invoice : accepted_invoice
  finance_invoice ||--o{ finance_paymentattempt : attempts
  finance_invoice ||--o{ finance_providerevent : verified_events
  finance_paymentattempt |o--o{ finance_providerevent : observed
  finance_providerevent |o--o{ finance_providerevent : refund_origin
  finance_invoice ||--o{ finance_ledgerposting : balanced_transfers
  finance_providerevent ||--o{ finance_ledgerposting : charge_origin
  finance_providerevent ||--o| finance_refundobligation : full_refund_owed
  finance_invoice ||--o{ finance_refundobligation : history
  finance_mocktransaction |o--o| finance_mocktransaction : refund_parent
  accounts_user |o--o{ engagements_commandreceipt : actor

```

## Invariants and trigger responsibilities

- Business gate: PostgreSQL transaction advisory key (21472,2) serializes Phase2 writes and short current-access decisions; app paths acquire it before related row locks. Trigger fallback uses pg_try_advisory_xact_lock and rejects unsafe out-of-order direct writers instead of blocking in a lock inversion. No network/storage call while holding this gate.
- Engagement state trigger validates finite allowed transitions, immutable snapshot/parties, timestamp coherence and updates CoachOffering.occupied_count by state-derived delta (ACCEPTED/ACTIVE count1, all others0). The CoachOffering row check prevents underflow/overcapacity. Direct state update cannot skip the counter; fcp_app cannot directly write occupied_count.
- A deferred cross-row constraint verifies package/offering/type association and invoice/receipt/amount linkage. Partial unique open triple is immediate; command code materializes expired/blocked incumbents under the gate before inserting/reusing a triple. No volatile-now predicate in an index is proposed.
- Section/recipient/revision association constraints prevent wrong-coach/version grants; service validation enforces the complete decrypted JSON schema. SQL checks the JSONB encryption-envelope shape, not an impossible plaintext schema through ciphertext.
- Attachment trigger sums retained READY/SHARED/SUPERSEDED/DELETE_PENDING sizes and STAGED/internal upload budgets under the gate; pending physical deletion still consumes retained quota until verified absent. Limits apply to plaintext processed bytes; AEAD overhead is storage metadata, not a user file. The initial reservation is the declared size_bytes (1..10MiB) and1file, then reconciled atomically to actual validated retained bytes; a valid1MiB file may consume the last1MiB. A positive processing delta needs available quota or fails safely before publication.
- Financial posting function/constraint trigger verifies permitted transfer pair, actual verified receipt, invoice/charge and conserved balances; neither amount counters nor role claims alone are sufficient. Runtime roles cannot UPDATE/DELETE/TRUNCATE posted ledger/provider events or legacy audit; direct unsafe changes are denied even if an ORM hook is bypassed.
- Owner/migrator/root remain trusted operational authority. SQL constraints do not claim to protect against a malicious table owner or stolen all-role infrastructure credentials.

## Incremental migration and preservation sequence

1. Inventory actual schemas/versions and preserve private configuration/data/backups before future authorized migration. Rehearse on fresh and populated **isolated synthetic** targets; no existing environment is modified by this plan.
2. accounts next additive migration after0005: AthleteProfile participation metadata, nullable/defaulted so old account creation still works. No DOB, phone reassignment, auth policy or existing Coach credential backfill.
3. coaching initial: CoachOffering/ServicePackage and capacity checks; new/unprovisioned offerings default UNVERIFIED/capacity0/not for sale. No guessed eligibility for existing Coaches. accounts/services remain role authority.
4. engagements/assessments initial: Engagement snapshot/state, receipts/work and section/consent/attachment structures. Split circular dependencies into initial table creation followed by restrictive FKs/deferred constraint triggers. No unrelated Phase3 models.
5. finance initial: Invoice with initially nullable primary charge link, attempts, provider events, refund obligations, postings and same-authority MockTransaction. Add remaining invoice/event circular FKs in a follow-up migration after both exist.
6. Cross-domain follow-up migrations install state/capacity/quota/immutability/association/posting functions and grants once referenced tables exist. Revoke inherited broad default ledger/provider permissions explicitly; remove public/runtime execution of internal helpers except narrow required functions. Function owner fcp_migrator, fixed search_path and fully qualified objects, REVOKE EXECUTE FROM PUBLIC.
7. security_audit additive columns + new Django permissions for commercial/financial/access-audit projections, without granting them to every existing Administrator. Existing view_user gate still applies; controlled operator grants additional explicit permissions.
8. Verify fresh/populated history, SQL constraints/grants, repeated migrate no-op and makemigrations --check under test wrappers. Re-introspect and label the resulting actual ERD only after execution.
9. Forward-preservation rollback strategy: restore to new verified isolated target or roll forward; never auto-down-migrate newly stored medical/financial columns or rewrite existing release artifacts. Features are enabled only once the relevant constraints/worker/private-storage qualification and verified-manifest restore gates are in place.

Future migration names beyond the two observed modules are planned, not claims of generated files. All source/admin/public sessions, identities, security factors and permanent Phase1 evidence remain preserved.


## CP2-01 recovery metadata and inventory

The14 proposed new tables remain a design inventory, not an academic target or actual catalog. No migration was created. Current privacy manifest is a non-medical authenticated operator export, not an additional journal table: manifest_version, source_environment_id, target_environment_id, checkpoint_id, checkpoint_digest, generated_at, privacy_revision, deletions with effective_deletion_at and private_access_revocations with cause/affected actor or grant/resource/version/epoch/effective time, fixed key_id and hmac_sha256. Verify canonical JSON integrity with the separate local key AND establish current state independently of the signature. Unknown current state keeps private access disabled. Thirty-day retention and seven-day backup expiry are unchanged. Backup includes all Mock/application tables at one checkpoint; post-checkpoint synthetic activity is discarded.

C07 v0.2.1 format clarification only: CURRENT manifest outcomes cover engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal and explicit deletion (including retention-triggered deletion scopes). No revoked/superseded private grant may be restored; missing coverage/currentness keeps private access disabled. No new table or migration is introduced. Backup expires_at also respects the earliest effective-deletion deadline for data included or possibly included during pending physical cleanup; creation age alone is insufficient. See TP10/FR066/FR067/NFR013.

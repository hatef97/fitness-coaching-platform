# Phase2 delivered increments

2026-11-26. This document distinguishes actual increments from the [approved proposed design](../specifications/phase-2-technical-plan.md). [README](../../README.md) remains the sole current-status entry point. No Phase2 academic release is complete.

## P2-023 session continuity correction (cumulative gate in progress)

The existing memory-only `publicSession` module now distinguishes nonsecret peer authentication changes from `logout-intent`/`signed-out` notifications. Both invalidate generation and cached capability. A public route may restore after peer authentication; peer logout instead invalidates its pending redirect sequence without automatically adopting a cookie from an overlapping late login response. Explicit subsequent navigation still uses the existing backend-authoritative restoration path. No alternate authentication store, persistent token, API, schema, dependency or infrastructure was introduced.

The regression was observed during the cumulative phone-browser checks. The bounded correction and test harness received independent Standards0/Spec0 reviews; corrected Phase2 browser20, frontend89unit/typecheck and Linux build passed. Full applicable phone verification and final98-set reconciliation remain pending; this paragraph does not close023 or the phase. [Actual results, failures, source identities and limitations](../verification/p2-023/README.md).

## P2-020 operational increment (reviewed complete)

The existing singleton dispatches CLEAN_ORPHAN to the owning assessment recovery service and performs bounded missing storage/lifecycle/retention-work scans. Blocked work stays blocked until a typed operator action; no leases, fencing or generic workflow service is introduced. Read-only phase2_status reports finite non-sensitive work/file groups and stored-capacity mismatches; it is not a financial audit or restore-ready override.

An explicit one-shot operator Compose process holds elevated S3 credentials for actual incomplete multipart listing/abort. Those keys are absent from web/worker. Current app credentials remain least-privilege and fail multipart listing; no permission widening was applied. Operator commands require exact environment and engagement/file scope, explicit established writer quiescence for destructive cleanup, bounded inventories, registered-file preservation and actual all-version/part absence. Private data still flows through the existing authenticated Django gateway, never the operator process or direct storage URLs.

Orphan obligations retain immutable effective deletion metadata. BLOCKED/MULTIPART_UNVERIFIED prevents interruption before clearance from becoming fake physical success. Bounded recorded scopes allow replay after their storage inventory entry has gone; version-aware discovery includes delete markers. Actual state/results and initial review corrections are indexed in [020 evidence](../verification/p2-020/README.md); [operator procedure](../setup/phase-2-storage-maintenance.md). No table/model/migration/dependency/frontend change; final completion is established only by README/checkpoint, not this increment description. Backup/current-manifest/restore remains021/022.


## P2-019 retention/deletion increment

`assessments.deletion` owns full-section and optional-field erasure, using the existing ordered domain gate/actor/aggregate locks and canonical engagement closure owner. No new domain table, auth layer, storage URL, dependency or privacy journal is introduced. Owner CAS includes private draft, shared and access revisions; current session/ownership/retention are backend requirements. Whole INITIAL erasure is an acknowledged closure operation; optional erasure never independently cancels. D24 preserves the fixed pre-activation INITIAL review.

Logical erasure clears both controlled body versions/revokes sharing and file grants transactionally. The existing WorkItem schedules actual all-version file deletion outside business transactions; only settled writers and observed absence permit physical success and quota release. Uncertain writers stay pending for020 recovery. Concrete DELETE_SCOPE and EXPIRE_RETENTION handlers share this path; the latter uses closure+30days as effective deletion even when delayed. Owner APIs/UI distinguish pending from verified, clear retained content at the actual cutoff and pause status polling while hidden.

Forward engagements0008 preserves immutable non-medical deletion-work identity/effective time and denies runtime DELETE/TRUNCATE; exact new timestamps and explicitly conservative legacy lower bounds support C07 without later-creation-time drift. Current metadata export feeds future021/022 operator manifests, not a chained journal. [Actual schema](../database/phase-2-delivered-schema.md), [API](../api/phase-2-delivered-contract.md), [evidence/review](../verification/p2-019/README.md).32tables remain; backup/restore and final acceptance remain subsequent work.


## P2-018 current file gateway (reviewed complete)

The existing assessments app owns application-only signed grants and bounded private content GETs; no extra auth system, table, migration, dependency or service is introduced. Current actor/session/association/retention or ACTIVE+eligibility+version-consent+file state are checked under the same PostgreSQL gate before and after encrypted SDK IO. `assessment_reader` factors the already delivered read-only session guard: gate/sorted User locks, current nonlocking session validation; mutation commands retain session-first ordering. File/section/engagement epochs and effective lifecycle invalidate old links even at unmaterialized expiry. No response chunk polling is introduced; an authorized response may finish after later revocation.

Explicit file selection joins the existing section-consent transaction. Immutable upload AEAD revision stays independent from the new shared revision; superseded formerly shared files become inaccessible and durable deletion work, with quota retained until verified cleanup. Metadata projections disclose no Coach draft count/ID. One admitted download uses the existing private scoped SILO SDK adapter and authenticated encryption; safe attachment headers and generated names prevent inline PDF/object-store navigation. Existing frontend memory-only session/generation handling now supports binary responses; owner/Coach controls use transient Blob URLs and current API data.

Gateway runtime logs filter URI/headers; Uvicorn access logging remains disabled. [Actual ordinary upstream-failure check](../verification/p2-018/gateway-error-log-redaction.json) confirms markers absent and owned backend restored. [018 evidence/review](../verification/p2-018/README.md) distinguishes executed paths from remaining final checks; automatic cleanup/backups/restoration remain019-022.32physical tables remain unchanged from017.

## P2-017 upload increment (reviewed complete)

`assessments.media` performs ordinary bounded normalization in one short subprocess using the already locked Pillow/pikepdf dependencies. Current actor/CSRF/ownership/ACTIVE/draft checks precede reading/decoding; actual retained bytes are reserved in PostgreSQL before encrypted S3 IO outside the gate. Final publication rechecks current epoch/draft/eligibility. An uncertain result preserves deletion obligation and quota, never READY. Separate immutable upload content_revision and nullable consented shared_revision avoid changing AEAD identity when drafts are edited more often than they are shared. The new Attachment table and integrity/quota trigger add one physical table:32observed after the guarded populated rehearsal, with earlier identity/security rows preserved.

Owner-only metadata/status/deletion services distinguish logical revocation from observed physical absence and retain pending writer/cleanup budgets. Current non-medical privacy export now includes attachment identities/revocation/deletion metadata for later manifest packaging. A real RTL control uses the existing account-bound client extended for FormData/DELETE, with no new authentication or framework. Full Coach file sharing/access remains018; operational retention/retries/backup/restore remain019-022. This paragraph describes current implemented paths;17 closure/review and final acceptance are not inferred. [Actual evolving evidence](../verification/p2-017/README.md).

## P2-004 approved private storage foundation

Owner-approved SILO uses the exact multi-platform manifest in [ADR0010](../adr/0010-proposed-silo-academic-storage.md), a new separate volume and internal-only Docker service; it is a MinIO-derived S3-compatible fork, not official MinIO. SDK7.2.20 remains locked. A narrow `assessments.object_store` isolates bounded ciphertext IO from the short PostgreSQL gate and current domain authorization. Guarded provisioning rejects unexpected bucket policy/versioning and scopes runtime credentials to the owned environment namespace. Existing MinIO data/services remain preserved; no fresh registry/signature/attestation proof is inferred. EXT-03 professor confirmation and P2-024 clean-install/offline proof remain outstanding.

`config.asgi` wraps Django with an exact-route multipart body/admission/time guard; other API routes retain16KiB limits. Upload opt-in requires actual64MiB-or-smaller tmpfs, two admitted requests, one Uvicorn worker/16connection admission and bounded temporary copying. Interrupted body reads close the real Django spool before cancellation propagates. Authentication/CSRF/ownership still precede protected media processing/storage. Signed application grants bind current actor/session/file/epoch/revision; a real current-consent/SILO gateway fixture verifies the foundation without exposing product file routes.017/018 still own full upload/attachment access and019-022 durable cleanup/backup/restoration. No table/migration/new dependency is introduced. [Actual evidence, independent axes and limitations](../verification/p2-004/README.md).

## P2-016 active private assessment increment

`assessments.active` owns bounded active draft/share/sensitive-withdraw commands through the existing engagements command boundary. It follows current PublicSession→global PG gate→sorted Users→Offering→Engagement→sections/current grants; receipts keep only opaque resource/HMAC references. Existing INITIAL withdrawal/eligibility loss/financial closure remain canonical owning-domain operations. A retained underage draft is revalidated at share-time; its rejected share rolls back, then canonical eligibility loss commits separately. No sensitive value is copied into financial/audit records.

Existing AssessmentSection JSONB envelopes now hold partial private drafts and only the latest shared complete section. Fresh sharing revokes the old grant, increments shared revision/access epoch, replaces the shared envelope and clears the private draft in one transaction. Sensitive withdrawal revokes sharing without deleting the owner's content or changing service/money. Retained never-shared drafts stay owner-readable after closure until the existing cutoff; Coaches receive no private draft or revoked/superseded version. Common logical schema validation covers both service types and all existing request validations. No new table, migration, key framework or dependency;31physical tables remain unchanged from015.

The real RTL editor uses current account-bound API requests and existing loading/error/focus/expiry/session fences. Input changes clear consent and saved eligibility. A save/replay adopts the actual returned current body/revision before enabling explicit sharing, preventing another tab's newer draft from being shared under consent to stale displayed text. Confirmed shared revision is visible; owner retained drafts and revoked sharing are separately labeled. Actual browser proof uses two real tabs, lost transport after a committed save and a newer real save; no invented response body.

`current_privacy_metadata` exports only explicit current eligibility, engagement closure/deadline, section version/epoch/deletion and grant/revocation fields under the existing gate. It establishes a reusable seam for021/022; checkpoint packaging, integrity/freshness validation, physical deletion, backups and restoration are **not implemented by this increment**. No independent journal, worker lease/fencing, storage adoption or new public medical/Admin path. [Evidence and limitations](../verification/p2-016/README.md).

## P2-015 read-only administration increment

Existing `admin_security` owns eight explicit read-only ModelAdmin projections and the unchanged password/TOTP/session/site boundary. New custom view permissions independently scope commercial, financial and operational/business-audit visibility. No medical model, private-reason field, credential model, mutable financial CRUD or superuser medical bypass is introduced. A `BusinessAuditEvent` proxy shares `security_audit_event`; its queryset selects only finite Phase2 business actions/resources and defers private security metadata. The original raw Event remains unregistered, preserving the Phase1 boundary.

Engagements0006/0007 and finance0014 change permission metadata only; security_audit0006 adds the proxy identity, not a physical table. The actual cumulative inventory remains31tables (18Phase1+13Phase2); proposed attachment table remains undelivered pending storage. [Populated migration/no-op evidence](../verification/p2-015/permissions-populated-upgrade.json) preserves all eight existing identity/security tables. No approved model/ERD relationship or financial SQL grant changes.

An explicitly named isolated browser settings profile enables existing Admin only for the marked synthetic test DB/role/environment with phone-demo disabled. Caddy proxies `/admin/` through the same Django service and serves `/django-static/` from **only** the public collected-static subdirectory; private fixture JSON/key directories are never gateway mounts. Additive browser-key setup records initialization and refuses missing previously used material. [Setup](../setup/phase-2-admin-browser.md), [actual evidence and limitations](../verification/p2-015/README.md). Local/default/production authentication settings and the public Next.js application are unchanged.

## Foundation increment: P2-001 / P2-002

The existing Django/DRF and Next.js shared-origin modular monolith is preserved. Four new Django app configs are installed; coaching, assessments and finance are currently scaffolds. Engagements supplies the short transaction gate, opaque command receipts, approved duration constants and one finite management worker. Existing public JWT/refresh/CSRF and separate Administrator security boundaries remain.

The real isolated synthetic database upgraded from18 to20 tables: the existing Phase1 inventory plus `engagements_commandreceipt` and `engagements_workitem`. `security_audit_event` gained nullable actor/resource references, resource kind and non-medical JSONB metadata. Existing accounts, sessions, factors and profiles are preserved. The [Phase1 physical catalog](../database/phase-1-physical-erd.md) describes the unchanged18-table baseline; the other12 proposed Phase2 tables are not delivered yet.

```mermaid
flowchart LR
  Session[Existing public session] --> Command[Phase2 command service]
  Command --> Gate[Short PostgreSQL transaction gate]
  Gate --> Receipt[Opaque CommandReceipt]
  Gate --> Audit[Typed append-only business audit]
  Worker[Singleton management worker] --> Work[Durable finite WorkItem]
  Work --> Handler[Implemented owning-domain handler only]
```

Reproducible targeted verification, exact commands, limitations and independent review are in [P2-001 evidence](../verification/p2-001/cp2-resumption/README.md) and [P2-002 evidence](../verification/p2-002/README.md). Source-matched tests cover actual PostgreSQL locks/concurrency/idempotency, migration preservation, real Redis and affected Phase1 regressions. These results contribute to acceptance; they do not pass complete final acceptance sets.

No Phase2 product routes/UI, program delivery, payments or file feature is claimed here. MinIO qualification/substitution remains unresolved; SILO is unadopted and its specialized evaluation remains suspended. Storage-dependent implementation and final cumulative acceptance remain blocked separately.

## Coach profile increment: P2-005

Public Coach discovery/detail and owned professional-profile editing now have real API and Persian RTL frontend routes, linked from existing navigation. The existing operator store authorizes explicit synthetic provisioning/revocation and each immutable event preserves verified operator identity; account registration never grants eligibility or verified credentials. All existing Phase1 account/phone/session/Admin behaviors remain.

The controlled synthetic database now has21 tables: the18-table Phase1 baseline,2 foundation support tables and `coaching_coachoffering` (one per existing CoachProfile). Its public text, JSONB specialties, readonly eligibility/provenance, revision and capacity fields match the approved schema. Actual capacity operations and service packages are not implemented in this increment.

```mermaid
erDiagram
  accounts_coachprofile ||--o| coaching_coachoffering : professional_offering
  coaching_coachoffering {
    uuid id PK
    uuid coach_profile_id FK
    text introduction
    jsonb specialties
    text collaboration_conditions
    varchar eligibility
    varchar provenance_code
    bigint revision
  }
```

See the [actual API](../api/phase-2-delivered-contract.md), [P2-005 test/review/screenshot evidence](../verification/p2-005/README.md) and the unchanged proposed physical inventory for fields not shown in the incremental diagram. This is no claim of a delivered32-table schema. The isolated browser stack uses synthetic legacy test sessions without changing the existing guarded phone-auth setup. No storage candidate was adopted or evaluated.

## Service-package increment: P2-006

The real owned package API/forms and available public projections are integrated; exact integer toman/IRR conversion uses backend integers, decimal-string DTOs and frontend BigInt. Additive migrations introduce `coaching_servicepackage`, restrictive offering FK, service/duration/money checks and an immutable identity/owner trigger. Actual populated schema is22 tables; package changes are versioned, command-idempotent and audited without sensitive data. Historical deactivation preserves rows. Engagement snapshots follow in dependent tickets; no request or delivery operation exists yet.

```mermaid
erDiagram
  coaching_coachoffering ||--o{ coaching_servicepackage : owns
  coaching_servicepackage {
    uuid id PK
    uuid offering_id FK
    varchar service_type
    bigint price_irr
    integer duration_days
    integer revision_count
    boolean is_available
    bigint revision
  }
```

[P2-006 evidence](../verification/p2-006/README.md) records actual PostgreSQL races/checks, preserved Phase1 regression, current-source Linux production build and real S01 browser integration. No storage or financial capability is implied.

## Capacity and state foundations: P2-007

Actual schema now has23 tables including `engagements_engagement`, with the complete proposed commercial/state/timestamp fields, restrictive relationships, partial one-open-triple uniqueness and insertion-time package/snapshot association. Counter updates use a fixed-search-path SECURITY DEFINER trigger; runtime cannot execute that function directly or assign occupied_count. Triggers try the approved gate before aggregate work and reject inverted writers. Allowed edges, effective deadline checks, immutable terms and chronology are enforced in SQL. Later tickets add consent/invoice/payment/eligibility domain guards and public operations; SQL fixtures are not a real activation product flow.

```mermaid
erDiagram
  accounts_athleteprofile ||--o{ engagements_engagement : owns
  coaching_coachoffering ||--o{ engagements_engagement : associates
  coaching_servicepackage ||--o{ engagements_engagement : historically_selected
```

The owned capacity API/UI, real race checks and populated upgrade are recorded in [P2-007 evidence](../verification/p2-007/README.md). Public requests remain unavailable until initial assessment/consent is integrated. Storage remains separately blocked.

## Local encryption helper: P2-003

The small `assessments.encryption` module validates logical JSON before/after AES-256-GCM encryption and binds environment/engagement/section/kind/revision/purpose (plus file identity) into AAD. It reads separate existing local data/backup keys, with fail-closed errors and no generation/rotation/journal infrastructure. No schema/table or public medical endpoint is added. Real mounted-key/transient JSONB and affected Administrator security regressions are recorded in [P2-003 evidence](../verification/p2-003/README.md); [local key setup](../implementation/phase-2-local-keys.md) states actual configuration and future recovery limits. Actual physical count remains23.

## Reviewed initial cooperation: P2-008

Actual schema now has25 tables: add `assessments_assessmentsection` and `assessments_consentgrant`; add nullable/defaulted participation metadata to the existing AthleteProfile without changing accounts/authentication. Section encrypted-envelope/fixed-initial/version/deletion guards and deferred recipient/revision association checks enforce private sharing. Unpaid eligibility closure handles initial accessible states and prevents revival after reactivation; the paid/refund-aware extension is explicitly P2-012 before ACTIVE is publicly reachable in P2-013.

```mermaid
erDiagram
  engagements_engagement ||--|{ assessments_assessmentsection : scoped_sections
  assessments_assessmentsection ||--o{ assessments_consentgrant : explicit_version
  coaching_coachoffering ||--o{ assessments_consentgrant : named_recipient
  accounts_athleteprofile ||--o{ engagements_engagement : declared_participation
```

Atomic request creation snapshots commercial terms and consent, stores encrypted initial data, queues expiry and exposes role/association-scoped commercial/status/initial-review APIs and actual Persian RTL pages. A valid below18 declaration is normalized consistently before eligibility changes. Receipt replay precedes creation-specific checks; no repeated effect or automatic reactivation occurs. Current private reads validate current account/session/state/consent under the gate, then decrypt the authorized envelope outside it. Authorization audit does not claim delivery completion. [P2-008 evidence](../verification/p2-008/README.md) records all actual results, source reviews/corrections, retained failures and the evidence-directory correction. No finance table, file storage, program delivery or academic release is claimed.


## P2-009 unpaid lifecycle and invoice (reviewed increment)

The marked populated target now has26 actual tables: add `finance_invoice` with UUID PK, one-to-one PROTECT engagement, immutable positive whole-toman integer IRR amount, fixed IRR currency and server timestamp. Migrations0001-0003 create the table, reject UPDATE/DELETE/repricing and defer accepted-history matching until commit. The approved nullable primary-charge binding is intentionally added by P2-010 after ProviderEvent exists. No ledger/payment/provider table is claimed yet.

```mermaid
erDiagram
  engagements_engagement ||--o| finance_invoice : frozen_accepted_contract
  finance_invoice {
    uuid id PK
    uuid engagement_id FK,UK
    bigint amount_irr
    varchar currency
    timestamptz created_at
  }
```

The engagements-owned transition module uses the existing Session -> gate -> sorted User -> Offering -> Engagement ordering, checks clock_timestamp after waits, and atomically accepts with invoice/capacity/audit/work or closes unpaid cooperation with access revocation and capacity release. Durable EXPIRE_ENGAGEMENT work materializes effective deadlines. On a rejected command, overdue closure commits in a separate idempotent system transaction after rollback; no error receipt or new framework is required. No IO occurs under this gate apart from bounded in-memory AEAD for optional private reasons; key loading remains outside.

The shared-origin frontend displays real response/cancellation/invoice results through the existing memory-only auth provider. S02 verification and review are indexed in [P2-009](../verification/p2-009/README.md). Storage remains unqualified/unadopted; paid activation and financial effects are subsequent tickets. Historical increment statements above describe their original scope.

The forward coaching0004 correction preserves runtime counter privilege denial while allowing the actual eligibility-trigger nesting at depth3. Four accepted eligibility-loss cases and164 affected regressions passed; the populated/no-op26-table rehearsal and fresh focused independent review cleared the change.

## P2-010 financial foundation (reviewed and verified increment)

The marked populated target now has30 observed physical tables. Add `finance_mocktransaction`, `finance_paymentattempt`, `finance_providerevent` and `finance_ledgerposting`; extend Invoice with a nullable unique primary-event FK. The cumulative inventory is12 business-domain,9 security/operational-support and9 framework tables. RefundObligation011 and private Attachment017 remain future tables; this inventory is not an academic table-count requirement.

```mermaid
erDiagram
  engagements_engagement ||--o| finance_invoice : contract
  finance_invoice ||--o{ finance_paymentattempt : merchant_attempts
  finance_invoice ||--o{ finance_providerevent : verified_facts
  finance_paymentattempt |o--o{ finance_providerevent : association
  finance_providerevent ||--o{ finance_ledgerposting : charge_origin
  finance_mocktransaction ||--o| finance_mocktransaction : full_refund_origin
```

All tables share application DB authority. The Mock adapter owns short committed operations outside business transactions; terminal outcomes and commercial identities are SQL-protected. Merchant-key lookup recovers an outcome after a lost initialization response. No provider role/credential/service or production isolation claim is added. The Mock transaction UUID in ProviderEvent is verified against the actual durable Mock fact by SQL; no business-invoice FK crosses the independently committed Mock-operation boundary.

Domain reconciliation observes provider facts before the gate, then locks sorted Users, Offering, Engagement, Invoice and Attempt to append verified events and conserved postings. One primary binding is eligible before the payment deadline; wrong-amount, additional and late actual charges are fully classified as refundable money. The narrow SECURITY DEFINER posting function derives amount/direction/identity from verified causes; runtime cannot INSERT ledger rows directly or UPDATE/DELETE/TRUNCATE immutable events/postings. Deferred checks require each verified event's matching posting, a verified full hold for ACTIVE, and zero held money on terminal closure. Infrastructure/table owners remain trusted, not technically incapable of changing the schema.

Financial summaries use one statement snapshot; unresolved attempts take precedence over historical confirmed charges without hiding amounts/history. Public checkout/activation013, refund obligations/worker011, funded user closure012 and Administrator projections015 remain subsequent integrated work. No successful program-delivery or Coach-release capability exists. [Actual verification/review](../verification/p2-010/README.md) distinguishes SQL fixtures, runtime-role checks and pending formal acceptance. The role probe rolls back every synthetic fixture; the forward rehearsal now compares existing values before first migration as well as repeated migration.

## P2-011 durable full refunds (reviewed completed increment)

The marked populated synthetic target has31 observed tables:13 business-domain,9 security/operational-support,9 framework. Add `finance_refundobligation` (UUID PK; PROTECT one-to-one charge event; PROTECT invoice; exact positive bigint amount; unique stable provider key; PENDING/RUNNING/CONFIRMED; nullable unique PROTECT actual refund event; bounded safe error code; DB timestamps; state/updated/id index). Attachment017 remains the remaining proposed table. This is actual observed inventory, not an academic table target.

```mermaid
erDiagram
  finance_invoice ||--o{ finance_refundobligation : exact_full_debts
  finance_providerevent ||--o| finance_refundobligation : confirmed_charge_origin
  finance_providerevent |o--o| finance_refundobligation : verified_refund_confirmation
  finance_refundobligation ||--o| engagements_workitem : finite_refund_work
```

The WorkItem relation is an opaque resource UUID plus unique dedupe key, not a physical FK. Finance0008 creates the model;0009 preserves pre-existing refundable history, enforces immutable amount/invoice/charge/key and verified actual confirmation, and defers mandatory debt/return consistency to commit. Runtime DELETE/TRUNCATE is denied. A refundable transfer and its full debt/work commit together; no pending provider response marks returned money. There is no medical payload or discretionary Admin refund API in these records.

The existing singleton worker scans a bounded set of debts missing work, then invokes the finance owner operation. It commits RUNNING before provider IO, queries the stable refund merchant identity before initialization, and reconciles actual provider confirmation under the ordered domain gate. Interrupted RUNNING work resumes at singleton startup. Unknown/outage retains full debt and RETRY work; after10 failed attempts the work is truthfully BLOCKED while debt remains owed. Existing BLOCKED work is not silently rearmed by scans. The maintenance command below can requeue it after diagnosis without changing amounts, grants or provider facts. The current full Mock refund identity is one per charge; a terminal failed provider refund remains pending/blocked for diagnosis, never replaced with invented success.

Actual31-table forward/no-op rehearsal preserves8existing identity/security tables. Runtime fcp_app verification rejects9 SQL mutations/2 ORM ledger updates and refund amount mutation, executes a full held-to-due-to-confirmed-return path, checks deferred constraints and rolls back all synthetic fixtures. [Evidence](../verification/p2-011/README.md) records source identity, applicable tests and review state. Public funded closure012 and checkout013 remain the following integrated capabilities; no operational backup/restore acceptance is implied.

## P2-012 paid closure (reviewed completed increment)

No new model/table:31observed tables remain. Forward finance0010 adds the restricted `fcp_close_financial_obligations(uuid)` helper. It refuses open cooperation, derives each full held charge's idempotent move from verified history and creates the matching debt/work; no amount, payout, provider success or discretionary refund input exists. Forward assessments0004 extends the existing restricted eligibility-trigger signature to paid engagements, preserves deadline precedence and non-sensitive audit/retention effects, and invokes that same financial helper. New-request privacy continues to depend on current account/eligibility/effective state, not stored grants alone.

`close_engagement`, `expire_engagement_due` and `expire_offering_due` replace their unpaid-only intermediate names. Cancellation/expiry/initial-consent withdrawal use the normal gate/ordered aggregate transaction; the SQL eligibility defense handles four loss causes without leaving active access/capacity behind. Every relevant due incumbent is materialized before request/accept/capacity reduction, including ended ACTIVE rows. The expiration worker now materializes UNFULFILLED. Restored eligibility cannot reopen terminal history. Full held money becomes owed atomically, while actual refund confirmation remains an independent worker operation.

```mermaid
sequenceDiagram
  participant B as Shared-origin browser
  participant D as Django domain operation
  participant P as PostgreSQL
  participant W as Singleton worker
  B->>D: Authenticated cancel / acknowledged INITIAL withdrawal
  D->>P: Session, gate, sorted actors/aggregates, assessment and finance locks
  D->>P: Terminal state, capacity, revoked grants, full debt/work, safe audit
  P-->>D: One committed outcome
  D-->>B: Closed + truthful Refund Pending
  W->>P: Read durable debt outside business transaction
  W->>W: Query actual stable-key Mock result
  W->>P: Verified return/event/posting under gate
```

The Mock remains same-database authority with separately committed operations, not a production service or disaster-recovery guarantee. [P2-012 evidence](../verification/p2-012/README.md) records actual API/concurrency/SQL/shared-origin results and review corrections. Public checkout013 and actual private-file access018 remain subsequent work; no successful program delivery is created.

The Low TP5 review correction is delivered through ordered section/current-grant prelocks in the owning assessment helper and forward assessments0005 in the SQL eligibility path; finance follows those locks, including multi-engagement expiry and potentially closing charge reconciliation. [202 affected/current-source tests and final verification](../verification/p2-012/README.md#reviewed-closure) distinguish the corrected source from pre-review evidence.

## P2-013 reviewed checkout increment

No new table:31observed tables remain. Forward finance0011 adds nullable `PaymentAttempt.mock_scenario` varchar16 to durably preserve a one-time SUCCESS/FAILURE/CANCEL/PENDING initialization intent across a lost response before a Mock row exists. It is not consent or client payment authority. Existing attempts retain null without invented historical choice. Forward0012 validates enum/one-time selection under the existing transaction gate; direct runtime rebinding is denied. Forward0013 extends terminal financial closure to schedule verification of unresolved attempts, even if initialization has not reached the provider. Existing executed finance0010 is preserved. No new dependency or infrastructure is required.

The checkout service owns current-actor public commands and delegates verified accounting to existing finance reconciliation. It commits attempt identity/choice/finite work before actual Mock IO, then queries/initializes the stable provider key outside all business/work transactions. Reconciliation locks sorted actors/Offering/Engagement/assessment/current grants before Invoice/Attempt, observes PostgreSQL time after waits, and posts the full hold before calling `engagements.services.activate_verified_engagement` in the same transaction. The engagement lifecycle owner sets ACTIVE/full24h-day duration/end-work/audit; finance does not independently mutate lifecycle fields. Refund/terminal012 behavior is available before exposure. No second capacity reservation, sensitive-data prerequisite or successful program delivery is introduced.

The singleton processes VERIFY_PAYMENT with the same owner operation; a bounded scan repairs missing work only for initialized, provider-known or effectively closed attempts. Merely awaiting the owner's scenario does not create failing jobs. HTTP-confirmed final status completes non-RUNNING verification work; RUNNING remains owned by the singleton. Unknown provider results retain pending state and existing finite retries; closure/debt/access/capacity do not wait for provider completion. Actual outcomes are never replaced with local guesses.

The private marked forward rehearsal applied0011-0013, preserved8existing identity/security tables and verified repeat no-op/model state. The runtime fcp_app probe additionally denies chosen-scenario rebinding, checks actual financial constraints and rolls back all synthetic fixtures. Real browser/API evidence is indexed in [P2-013](../verification/p2-013/README.md); independent review/correction and current-source verification are complete at this ticket seam. The cumulative proposed Attachment017 table and storage-dependent capabilities remain blocked/unadopted. This increment is not a storage, backup/restore or formal academic-release acceptance claim.

## P2-014 reviewed history and live recovery increment

No schema, migration, dependency or service change:31observed tables remain; model/migration inventory is unchanged from the verified013checkpoint. Add read-only explicit financial projections and real RTL history using the existing ownership/auth/pagination/design boundaries. Financial figures derive from immutable actual postings/full obligations; pending never means actually returned money.

The existing singleton performs a bounded discovery scan of distinct unobserved actual Mock charge facts, including due pending independent charges. VERIFY_PAYMENT/provider_charge work re-queries the provider outside transactions, then calls existing finance reconciliation and full-refund owners; normal merchant attempts retain their own payment_attempt work. Discovery is not a new posting authority. Existing BLOCKED work is not silently restarted by scans; the narrow guarded maintenance command can requeue the same identity after diagnosis. No new worker framework, provider credential/service or production recovery claim is introduced.

The real fcp_app browser/worker test exposed an inherited joined-row-lock42501 in refund processing. `_locked_debt` now locks only mutable RefundObligation (`of=('self',)`); immutable ProviderEvent remains read-only and no UPDATE privilege is granted. [Runtime red/green evidence](../verification/p2-014/README.md) distinguishes that actual integration correction from superuser-role test results. Financial consistency, source review/corrections, pending/off-page/first-read polling and current affected verification are recorded in the completed ticket evidence. Storage qualification, private attachments and matched-checkpoint restoration remain separately blocked/later work.

## P2-021 reviewed operator checkpoint increment

No new table/dependency or HTTP surface. A simple source-profile OS lock encloses named synthetic-writer stop, actual no-other-DB-session guard, full SQL-row/object/privacy fingerprint comparison, PostgreSQL17custom dump and encrypted SILO copy, HMACcurrent export and independent restoration/health checks for all originally running services. Separate restricted-directory lock protects encrypted publication/age-out. Host tasks are ordinary daily backup/minute physical expiry, independent of Compose; no journal/leases/fencing/KMS/Celery/provider service was introduced. [Actual evidence/review](../verification/p2-021/README.md), [operator procedure and limitations](../setup/phase-2-backup-operations.md). P2-022 restored readiness remains undelivered here.

## P2-022 isolated restore implementation

Restore uses a new marked synthetic database/bucket on the existing isolated services, exact authenticated checkpoint+live current privacy witness, no source overwrite and no new infrastructure. Logical DataENV remains the original AEAD identity; physical instance/database/checkpoint/digest are separately bound. The original Django secret preserves durable command HMACs; freshJWT/session invalidation/epochs provide isolation. API readiness is an operator-owned target-bound authenticated proof checked on each new request. Current privacy closure takes precedence; otherwise the checkpoint's own elapsed deadline is materialized. Guarded offline clone maintenance restores history-incompatible terminal denials without fabricating missing acceptance/activation/payment, retaining source closure time/reason, capacity/refund/30day retention and a separate source-outcome audit. Both original guards are restored transactionally; normal live functions/grants are unchanged. [Exact procedure/trust boundary](../setup/phase-2-restore-operations.md), [actual evidence and independent review](../verification/p2-022/README.md). Phase/academic/release acceptance remains separate.

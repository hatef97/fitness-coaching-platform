# Phase 2 technical plan — proposed implementation baseline

**Current storage authority: owner approved2026-12-02:** [ADR0010](../adr/0010-proposed-silo-academic-storage.md) selects PGSTY SILO RELEASE.2026-11-12T00-00-00Z-distroless at the exact published multi-platform manifest digest sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. SILO is a MinIO-derived S3-compatible fork, NOT official MinIO. Academic qualification EXT-03 requires professor confirmation, not yet obtained. Keep minio==7.2.20, CP2-01v0.2.1/current authorization/encryption/30-day retention/effective-deletion-derived7-day expiry and all acceptance IDs/outcomes. Earlier evaluation-only/adoption-pending statements retain their historical scope and no longer block implementation. P2-024 must prove clean pinned installation or verified license-compliant offline installation before final delivery; no fresh pull/signature/attestation verification is inferred.

**Current owner authority:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority. Earlier pending-review wording below records the pre-approval snapshot and no longer suspends implementation.

**CP2-01 v0.2 documentation baseline:** C01-C06 approved as documented; only C07 corrections v0.2.1 await final approval. Implementation remains suspended. SILO is authorized for evaluation only; MinIO substitution/adoption remains unapproved. [Amendment](phase-2-amendment-01-academic-simplification.md). Historical review evidence describes its original source, not this revision.

## TP1 — Authority, observed baseline and document map

Baseline inspected: branch `phase-2`, HEAD `319f718de53822ef48b11b6d94992b13d92e08b3`; stable annotated v0.1.3 resolves to `ae1e38f4ba46230f8f7dccc39582d675681db106`. The working tree contains the owner's uncommitted requirements, glossary, ADRs, specification, acceptance and review records; these are inputs, not disposable scratch. No Phase2 application implementation is present.

Authority is [specification](phase-2-specification.md), [98 acceptance sets](phase-2-acceptance-checklist.md), [approved reconciliation](../requirements/phase-2-reconciliation.md), [Q answers](../requirements/phase-2-clarification.md), [PROJECT_RULES](../PROJECT_RULES.md), [semester scope](../references/project-phases.pdf), and the ordered Phase1 amendment chain in [README](../../README.md). M1–M10 and J1–J6 in the specification remain the behavioral authority; this plan supplies mechanisms, not alternative product policy.

Read this plan with:
- [Proposed physical schema and cumulative ERD](../database/phase-2-proposed-schema.md): complete new/modified model fields, keys, constraints, indexes, deletion, migrations and inventory.
- [Proposed API contract](../api/phase-2-proposed-contract.md): routes, payloads, permission/consent/state/error/idempotency rules.
- [Acceptance-to-design verification map](../verification/phase-2-technical-coverage.md): each of 98 ACs, requirement, source, implementation area/slice and verification.
- [Independent technical-plan review](../verification/phase-2-technical-plan-review.md): findings, corrections and limits.
- Proposed ADRs [0005](../adr/0005-phase-2-transaction-gate.md), [0006](../adr/0006-mock-provider-and-transfer-ledger.md), [0007](../adr/0007-private-file-access-gateway.md), [0008](../adr/0008-privacy-journal-and-encrypted-assessments.md). ADR0001-0003 retain their product boundaries; ADR0004-0008 carry explicit CP2-01 revisions and historical text, with current cross-cutting decision ADR0009.

Observed implementation, rather than earlier generic architecture prose:
- UUID accounts and AthleteProfile/CoachProfile already exist. CoachProfile.credential_verified is a separate real-credential flag, initially false. Basic Profile completeness is a valid display name, not assessment completeness.
- Public JWT authentication rechecks PostgreSQL PublicSession/current User. Existing mutators lock PublicSession before User. Access JWT stays memory-only; refresh is fixed-session, HttpOnly and narrowly scoped, not a Phase2 redesign.
- Existing Administrator password/TOTP/recovery/security gate and read-only account projections are reused. Existing security audit is append-only with database privilege enforcement.
- Next.js root AuthProvider/publicSession already handles identity generations, cross-tab ending and stale responses. AccountShell, CSS Modules and local Vazirmatn establish the Hamghadam RTL presentation.
- Caddy provides shared origin; backend is not directly published. PostgreSQL17 is durable authority; Redis is currently abuse control, not business truth. Existing lightweight mail management worker demonstrates a suitable operational pattern.
- Compose currently has no MinIO. Eighteen physical tables are documented in the [actual Phase1 catalog](../database/phase-1-physical-erd.md). Global JSON upload memory limit is16KiB; large private file upload must not silently relax it.
- Local Docker has a documented2GiB OOM history. Plan bounded processes and serial heavy verification, not a new always-on distributed platform.

Actual installed codebase-design guidance was applied to module interfaces/seams; domain-modeling to the few consequential ADRs; code-review to independent Standards and Spec axes. No dedicated technical-planning skill is installed or invented. Reading skill instructions is not a claim of invoking an unavailable Skill tool.

## TP2 — Modular backend architecture

Use four cohesive Django apps, ordinary explicit service functions and serializers; no repository wrappers, event bus, microservices, Channels or Celery.

| Module | Owns / interface | Dependencies and limits |
| --- | --- | --- |
| accounts (existing) | Existing identity/auth/basic profile; additive Athlete participation metadata | No assessment body in account API. Account deactivation integrates the engagement closure command; do not change OTP/session/phone policies. |
| coaching (new) | CoachOffering, professional/public projection, owned packages, capacity policy, controlled demo provisioning | References existing CoachProfile; does not set credential_verified. Calls engagement expiry/occupancy functions through the shared command boundary when capacity decisions need effective occupancy. |
| engagements (new) | Aggregate lifecycle, command ordering, capacity effects, idempotency receipts, finite durable WorkItem scheduler | Orchestrates assessments authorization/revocation and finance invoice/refund functions in one business transaction. Neither finance nor assessments independently changes lifecycle fields. |
| assessments (new) | Section schema/crypto, consent/version guards, attachment metadata, MinIO adapter, operator privacy manifest/deletion | Depends on engagement identity/effective state through pure policy functions, not mutually recursive HTTP/service calls. No medical model registered in Django Admin. |
| finance (new) | Invoices, attempts, verified provider observations, transfer ledger, refund obligations, Mock gateway adapter | Only lifecycle coordinator may activate/close service. Provider IO is outside the business transaction. Financial projection never contains medical data. |
| security_audit/admin_security (existing) | Typed non-sensitive audit and permission-projected read-only Admin | Existing MFA/site boundary remains. Add narrow events/projections, never generic medical serialization. |

Put shared transaction gate/time/receipt helpers in engagements; policy evaluation is a pure interface accepting already-loaded actors/aggregate/section. SQL constraints are the last invariant defense, not an alternate public command API. Serializers validate syntax/schema; services validate current ownership/state/consent and coordinate effects; triggers enforce cross-row invariants/immutability. Every public mutation invokes a named operation, never unrestricted ModelViewSet writes.

External seams are only MockGateway (independent provider observation/refund) and PrivateObjectStore (put/get/stat/list/remove); use actual adapters at integration tests. Pure policy/time/schema tests need no storage. The background command invokes the same domain operations as HTTP. There is no duplicated worker-only transition logic.

```mermaid
flowchart TB
  Browser["Persian RTL browser / memory-only JWT"] --> Caddy["Existing shared origin: Caddy"]
  Caddy --> Next["Existing Next.js layouts + Phase2 routes"]
  Caddy --> DRF["Django/DRF: existing session + CSRF"]
  DRF --> Domain["coaching / engagements / assessments / finance"]
  Worker["Same-image management worker"] --> Domain
  Admin["Existing secure Django Admin"] --> Projection["Read-only non-medical projection"]
  Projection --> PG[("PostgreSQL")]
  Domain --> PG
  Domain --> Redis[("Existing Redis: abuse limits only")]
  Domain --> Private["PrivateObjectStore + current-access gateway"]
  Private --> MinIO[("Qualified private object storage: encrypted objects")]
  Operator["Operator maintenance"] --> Manifest["CURRENT authenticated privacy manifest"]
  Manifest --> RestoreGate["Private restore readiness"]
  Domain --> Mock["Local Mock adapter: same DB authority"]
  Mock --> PG
```

## TP3 — Database design and lifecycle

The [schema](../database/phase-2-proposed-schema.md) is the field-level implementation contract. Proposed additions: **14 tables:11 business-domain and3 application-support**. Existing18 +14 = **32 proposed cumulative physical tables:14 domain,9 security/operational support,9 framework**. This is a design inventory, not an executed catalog or academic required count. EXT-01 remains owner-controlled.

CoachOffering is one-to-one with existing CoachProfile, separating synthetic eligibility/provenance, professional terms and a shared capacity counter from Basic Profile and genuine credential status. An unprovisioned Coach remains UNVERIFIED/capacity0. Controlled provisioning sets DEMO_ELIGIBLE with operator/provenance; no automatic eligible-coach registration. Owned package deactivation affects future discovery only.

Engagement holds immutable parties/package/service plus typed price_irr/duration/revision count and a non-medical JSONB text snapshot. Existing terms are returned by merging these canonical values; do not maintain a second independent invoice price in snapshot JSON. Referenced packages and commercial identities use PROTECT, not cascading deletion.

AssessmentSection has INITIAL/SENSITIVE kinds, private draft and only current shared encrypted JSONB envelope, monotonically numbered revisions and access epoch. ConsentGrant contains only purpose/recipient/revision/notice metadata. Attachments belong to one section/revision, never a global Athlete file library.

Invoice is one per accepted engagement; PaymentAttempt separates unknown/failure from service status. ProviderEvent/LedgerPosting are immutable; RefundObligation is mutable processing truth. MockTransaction is provider-owned operational support without an application-invoice FK, separately committed when required by the Mock simulation; restored with application state at one matched checkpoint. CommandReceipt stores operation identity/opaque result identifiers, not sensitive response caches. WorkItem is a finite durable queue, not a generic workflow engine.

New business rows use UUID PKs, timezone-aware UTC timestamps and restrictive FKs; checks/partial uniques and exact nullability are in the schema. New mutable command resources have revision/If-Match or expected_revision to reject stale edits. Immutable records require append-only privileges/triggers, not only model.save guards.

Incremental migrations are additive: account participation; coaching; engagement/assessment structures; finance tables and circular-FK follow-up; cross-domain state/quota/association/posting triggers and least-privilege grants; typed audit/read-only permissions. Rehearse fresh and populated synthetic targets; preserve Phase1 accounts, factors, sessions, legacy identities and evidence. Never pad tables or apply destructive down-migration as routine recovery. No migrations were generated here.

## TP4 — Engagement state machine and exact time

Canonical persisted states map directly to approved M1:

```mermaid
stateDiagram-v2
  [*] --> REQUESTED: eligible request + initial consent
  REQUESTED --> ACCEPTED: coach accepts before72h / slot+invoice
  REQUESTED --> REJECTED: coach rejects / reason
  REQUESTED --> RESPONSE_EXPIRED: deadline
  REQUESTED --> CANCELLED: withdraw / essential withdrawal / loss
  ACCEPTED --> ACTIVE: verified primary payment before48h
  ACCEPTED --> PAYMENT_EXPIRED: deadline
  ACCEPTED --> CANCELLED: either cancels / essential withdrawal / loss
  ACTIVE --> CANCELLED: either cancels / essential withdrawal / loss
  ACTIVE --> UNFULFILLED: contractual end without delivery
```

Terminal states are REJECTED, RESPONSE_EXPIRED, PAYMENT_EXPIRED, CANCELLED, UNFULFILLED. No COMPLETED/DELIVERED transition or Coach release operation exists in Phase2. Typed closure_reason distinguishes ATHLETE_WITHDRAWAL, COACH_REJECTION, PARTY_CANCELLATION, ESSENTIAL_CONSENT_WITHDRAWN, ATHLETE_INACTIVE, COACH_INACTIVE, COACH_ELIGIBILITY_REVOKED, UNDERAGE_DISCOVERED, RESPONSE_DEADLINE, PAYMENT_DEADLINE, TERM_UNFULFILLED. Optional user explanation is encrypted/private/purgeable; immutable audit keeps only typed reason and resource IDs.

| Operation | Guard/source → result | Capacity / invoice / money | Access, audit and retry |
| --- | --- | --- | --- |
| submit_request | Eligible Athlete/complete profile, current available owned package, declared18+, required initial+fresh consent, no open triple, capacity available → REQUESTED |0slots; snapshot commercial terms; no charge | Share only INITIAL to associated Coach. One request receipt, typed audit; repeated same key returns same ID. |
| accept | Associated eligible Coach, REQUESTED, now<response_due, essential consent current, capacity available → ACCEPTED |+1slot; create immutable invoice; payment_due=accepted+48h | INITIAL remains readable; no sensitive access. Repeat has no second invoice/slot. |
| reject / withdraw | Coach reject with reason / owner withdraw, REQUESTED before effective closure → REJECTED/CANCELLED |0delta, no payment initiation | Revoke Coach assessment access; record effective closure and purge_due; repeat no effects. |
| expire_response | REQUESTED at now>=response_due → RESPONSE_EXPIRED |0delta | Same closure/revocation/audit; effective closed_at=response_due even when materialized late. |
| cancel_accepted / expire_payment | Either party reason before expiry, or now>=payment_due → CANCELLED/PAYMENT_EXPIRED |-1slot; no new charge; in-flight observation remains reconcilable | Revoke immediately; pending verification may outlive service. Late capture refunds. |
| verify_primary | ACCEPTED, valid current eligibility/consent, verified charge, now<payment_due → ACTIVE |0delta (slot already held); post capture hold; activated=authoritative confirmation point; ends=activated+days*86400s | Initial shared; sensitive permitted only with explicit later section consent. Receipt/event uniqueness prevents repeat activation. |
| cancel_active | Either associated party/reason, eligible active before end → CANCELLED |-1slot; move held funds to refund due; durable full-refund obligation | Revoke all Coach assessment/file access; transactional access revocation; refund IO later. |
| expire_term | ACTIVE at now>=ends → UNFULFILLED |-1slot and full refund, no release | Effective closed_at=ends. Preserve commercial history, end Coach access. |
| essential withdrawal / eligibility loss | Any open state → CANCELLED (or already effective deadline terminal first) | Release only an occupied slot, refund each confirmed charge exactly once | Transactional revocation, revoke grants, close every relevant open engagement with explicit system/consent reason. |
| late/extra verified payment | Any closed state, or additional independent charge → same service state | Actual confirmed capture recorded REFUND_DUE; full obligation,0slots | No reopening/renewal/reclaimed slot; eventual provider-confirmed refund only. |
| any terminal replay | Terminal → same terminal | No new charge/slot/refund duplication | Return truthful projection/current obligations; invalid different transition409. |

REQUESTED can be withdrawn until effective deadline; at/after it return the effective expired outcome, not a newly backdated cancellation. Same rule applies to expired ACCEPTED and ended ACTIVE. If two causes compete, the operation serialized first wins unless a time cutoff already makes service effectively terminal; all cases still revoke access and refund as applicable. Effective closure reason is stable; processing retries cannot overwrite history.

Centralize RESPONSE_HOURS=72, PAYMENT_HOURS=48, DAY_SECONDS=86400, RETENTION_DAYS=30 and BACKUP_MAX_AGE_AFTER_DELETION_DAYS=7 in a small policy module. These are approved product constants. Technical ticket TTL/retry settings are separate from product deadlines; no lease framework is required.

PostgreSQL is authoritative time. Acquire required locks then sample **clock_timestamp()**, not transaction_timestamp()/now() captured before lock wait. Compare UTC instants with **now>=deadline meaning expired**. Re-evaluate before the actual transition write; rollback/retry if a deadline crosses during validation. The guarded database transition is the serialization point; only a committed transaction has an outcome. Do not use browser clocks, provider-reported success time or background execution time to grant late eligibility. Activation is the backend's valid serialized confirmation timestamp, not user redirect or provider initiation.

Every command and private read computes effective state before granting action/access. Every request/accept/capacity reduction first materializes relevant due/blocked incumbents under the gate. Thus stale physical REQUESTED rows neither reserve rights nor block a valid replacement forever. SQL partial uniqueness is on finite stored open states; no volatile-time partial index. Read projections return effective_state, materialized_state where operationally useful, server_now and cutoff; ordinary users see one honest effective status. Counter reconciliation uses the same operation, never silently edits arbitrary counts.

## TP5 — Concurrency, transaction ordering and idempotency

A university-sized modular monolith benefits from a short **global PostgreSQL transaction advisory gate (21472,2)** for Phase2 mutations and current private-access decisions. It deliberately trades write throughput for simpler, inspectable correct composition. Read-only public catalog lists do not need the gate. There is no global Redis mutex, no network lock and no distributed commit.

Lock order for public mutations: **PublicSession → Phase2 gate → User rows sorted UUID → CoachOffering rows sorted UUID → Engagement rows sorted UUID → assessment sections → invoice/attempt/refund rows → attachment rows → command/work/audit rows**. Existing Phase1 session→User ordering is preserved. System jobs acquire gate first, then Users/aggregates; they never lock a public session. File reads validate current session without retaining its row lock, acquire gate for the short permission decision and never acquire session lock from inside the gate. No public command may start gate→session.

Before domain transactions: parse bounded syntax, authenticate, validate CSRF, prepare/decrypt bounded input and obtain external observations. Under atomic(): re-lock/revalidate live session and actors, gate, materialize effective closures, check receipt/version, apply guards/effects/work rows/audit, commit. Keep MinIO/provider calls, image processing, backup work and HTTP streaming outside. No independent journal IO occurs in the domain transaction; normal PostgreSQL state is authoritative during live operation.

| Invariant/race | Durable authority / behavior |
| --- | --- |
| Duplicate open triple | Immediate partial UNIQUE on Athlete/Offering/type open states + gate materialization. Two same-key requests replay; different-key contenders cannot both create an open triple. |
| Capacity/full request gate | Offering checked under gate after expiry materialization; state trigger adjusts occupied_count on ACCEPTED/ACTIVE boundary. CHECK0<=occupied<=limit; runtime cannot write counter column directly. |
| Cross-type accept / capacity decrease | Same gate and Offering row; final slot only one acceptance; reduction below occupied409. Requested rows reserve nothing. |
| Terminal/state versus payment | Same aggregate gate/order and exact-time guard. Capture receipt survives separately; only first valid primary event can activate; closed or extra event creates refund obligation. |
| Unknown attempt versus retry | Partial UNIQUE unresolved attempt per invoice. Stable invoice/request key; unknown stays pending and blocks new attempt even after deadline, though service expires. |
| Duplicate finance event / refund | Provider transaction/event/business_key unique; one obligation per charge; provider idempotency keys stable. Losing worker reloads actual observation, never generates new keys. |
| Quotas / content share / consent / delete | Same gate and section epoch/revision. Reservations budget count/bytes; revoked or superseded revision cannot finish sharing/upload association. |
| Worker concurrency | One worker holds a dedicated session advisory singleton lock. Short work-state transactions commit before the domain gate; startup requeues interrupted RUNNING work only after obtaining exclusive worker ownership. No leases or fencing tokens. |
| Direct ORM/SQL bypass | SQL state/quota/association/ledger triggers acquire gate only via pg_try_advisory_xact_lock; unsafe out-of-order writers fail rather than deadlock. Narrow SECURITY DEFINER helpers use fixed search_path and revoked PUBLIC execution. |

CommandReceipt uniqueness uses (actor,operation,request_key) with NULLS NOT DISTINCT for system actors. HMAC of canonical request distinguishes key misuse without raw sensitive response/medical hashes in immutable logs. Return409 IDEMPOTENCY_KEY_REUSED for a different payload. Sensitive command digest is eraseable with its section; keep opaque receipt and return410 COMMAND_RETIRED rather than reexecute an erased request. No cached private response body. Same-key financial retry always refers to the same attempt/refund.

Eligibility writes must route through the domain command; restricted account Admin cannot arbitrarily mutate is_active. A database eligibility-change trigger provides the last defense: record access epoch/work and close relevant engagements under the same gate or reject an unsafe writer; it must never merely enqueue a job while leaving current access granted. Read predicates also inspect current User/Offering/participation, so bypassed stale projections cannot grant access. Reactivation never reopens old rows. Do not couple name-only profile updates to unrelated Phase2 locks.

Deadlocks/serialization conflicts: rollback complete atomic operation and bounded retry with unchanged request key; no transparent retry around non-idempotent external calls. After uncertain commit, query CommandReceipt/event/obligation before deciding. Return409 conflict or503 retryable unavailable safely. External IO success followed by local rollback is repaired from durable Mock/object/work records, not guessed successful local state.

## TP6 — Mock gateway, escrow and ledger

Use a local academic MockGateway adapter with durable MockTransaction records in the same database and application authority. An independently committed short operation may model a provider result surviving a business rollback; there is no separate provider role, credential or service. Browser input cannot write authoritative amounts/results directly. The adapter and domain are trusted application code, not a production financial isolation boundary. All application and Mock tables belong to one matched backup checkpoint.

A payment attempt is created under the business gate; after commit the adapter creates/queries the stable merchant key. Authenticated Athlete Mock UI can select documented synthetic success/failure/cancel/pending scenarios for their attempt; it cannot provide amount/invoice/paid authority. Scenario choice invokes provider state, then backend queries provider independently. Do not collect card data or expose an unrestricted "mark paid" app action. Internal notification/reconciliation, not an unnecessary public unauthenticated callback route, applies observations.

Verification compares actual provider transaction ID, merchant attempt identity, invoice reference, amount, currency and final authoritative status. Forged callback/body alone never posts money. Valid primary charge must equal invoice IRR amount. A distinct real IRR charge with an incorrect amount cannot activate: record its actual amount as REFUND_ONLY and fully refund it. Mock provider itself only supports IRR; a message claiming a different currency is rejected and re-queried, never coerced/converted into an IRR success. Unresolvable mismatched authoritative evidence is durable BLOCKED reconciliation, not fabricated payment.

Unknown outcome stays PENDING_VERIFICATION and prohibits another attempt. Definitive FAILED/CANCELLED permits retry only while the engagement is accepted, eligible and before deadline. Provider delays and local crashes do not extend48h. Even an independently confirmed charge following a prior failed observation must be observed/refunded accurately; never erase contradictory evidence or invent successful activation.

LedgerPosting is one immutable balanced transfer, not a mutable balance column. Permitted directions:
| Kind | From → to | Preconditions/effect |
| --- | --- | --- |
| CAPTURE_HOLD | PROVIDER_CLEARING → ESCROW_HELD | One valid primary confirmed charge; actual amount; invoice primary pointer assigned once. |
| CAPTURE_REFUND_DUE | PROVIDER_CLEARING → REFUND_DUE | Actual late/extra/mismatched IRR charge; no activation. |
| HOLD_TO_REFUND_DUE | ESCROW_HELD → REFUND_DUE | Full primary charge on terminal pre-delivery closure, once. |
| REFUND_CONFIRMED | REFUND_DUE → PROVIDER_RETURNED | Actual provider refund receipt tied to same charge; full exact amount. |

For each charge C: captured(C)=held(C)+refund_due(C)+returned(C); each term>=0; capture appears once, cumulative returned<=captured, no negative held/due, no outbound Coach bucket. For an open active valid primary, held=invoice amount. On terminal closure held=0 and due+returned=captured. Invoice/Engagement closure never waits for returned=captured. For an additional charge, only its own due/refund changes; primary invoice never becomes double-paid.

Unique business keys capture:<provider-event>, move:<charge>, refund:<provider-refund-event> plus verified event IDs protect repetitions. A narrow SQL posting function validates allowed bucket pair, charge/invoice/event linkage, exact sums and full refund obligations under gate/locks. Revoke normal runtime INSERT except via this function; revoke UPDATE/DELETE/TRUNCATE on events/postings, plus append-only triggers. SQL helper owner uses fixed qualified search_path and REVOKE EXECUTE FROM PUBLIC. Migrator/table-owner can alter schema; do not assert immunity to root.

RefundObligation is one per independently confirmed refundable charge, exact full amount, stable refund:<chargeUUID> provider key. Worker claims, calls provider outside domain transaction, then records only independently queried final success under gate. Timeout may mean provider success; retry/query same key before another action. Provider outage keeps state PENDING/RETRY visible; no discretionary Admin refund/override. Verified provider events and append-only posting reconcile with aggregate invoice projection; a report checks provider captures/refunds, local observations, postings, due obligations and primary linkage, and raises safe anomalies.

Live operation preserves confirmed Mock evidence and reconciles uncertain observations. Controlled synthetic rollback restores the application database and all Mock state together from the same local checkpoint; every post-checkpoint synthetic activity is discarded. Do not combine an old application DB with a newer Mock state, or claim production financial disaster recovery, zero data loss, or preservation of events beyond the selected checkpoint. Current privacy deletions/consent revocations remain an explicit separately reapplied safety exception (TP10).

## TP7 — Assessment, consent and privacy boundaries

Logical schemas have schema_version and reject unknown fields, inappropriate types and cross-service values. JSON Schema draft2020-12 in code is validated before encryption/commit and after decryption; SQL checks envelope shape. Required initial schema:
- age_years typed nonnegative integer, with adult eligibility>=18 at submission/sharing; height_cm and weight_kg positive finite decimal strings (decimal arithmetic, no NaN/infinity); goal nonempty string; training_level controlled BEGINNER/INTERMEDIATE/ADVANCED and experience_text.
- TRAINING: training_location descriptive string (not geolocation), equipment string/list of descriptive equipment, available_days nonempty unique weekday integers0..6.
- NUTRITION: activity_level controlled SEDENTARY/LIGHT/MODERATE/HIGH.
- Optional gender, dietary_preferences and food_budget_toman; budget nonnegative integer. Sensitive: injuries, medical_limitations, and NUTRITION food_allergies; attachment IDs are separately owned metadata.
- No date of birth, blood type, broad medication/supplement inventory or cross-engagement copy. Declared age is not verification. Technical body/text/decode bounds are documented API validation, not new clinical range policy.

Before request, initial form draft is browser memory only and freely editable; no autosave/persistence promise. Submission atomically creates Engagement+fixed initial section+consent+snapshot. During active service, server private draft is editable; merely saving a draft does **not** revoke the last shared version. Fresh explicit sharing replaces the shared envelope/revision, revokes old grant/epochs, queues old attachment cleanup where no longer retained and creates new recipient-specific consent in one command. Never persist superseded medical text as a revision archive.

Use existing cryptography AES-256-GCM with random unique96-bit nonce per encryption, AAD(environment,engagement,section,kind,revision), key ID and separate mounted master key. Physical JSONB stores {alg,kid,nonce,ciphertext,schema_version}; logical decrypted object remains the approved schema-validated JSONB assessment representation, not a clinical SQL analytics store. Encrypt drafts/shared bodies/private user reasons; processed file encryption below uses the same envelope principle. No medical plaintext enters audit/ledger/backups/temp disk/logging. Missing/wrong key fails closed. Use one fixed local data/file key and a separate backup key; no automatic rotation/KMS/multi-generation lifecycle is required. Existing Administrator keys remain separate. Missing original keys are recovery failures, not permission to regenerate them over existing data.

Consent binds section+shared revision+recipient CoachOffering+purpose+notice version+grant/revoke time. Owner always sees their authorized latest drafts/shared content until deletion/retention cutoff, not a permanently accessible old-content archive. Coach sees current INITIAL for requested/accepted/active and current SENSITIVE only active with corresponding explicit grant. Requested/accepted reviewed INITIAL cannot be edited; cancel/withdraw/new request. No Administrator bypass, including superuser; no generic inspection endpoint or JSONField Admin registration.

Sensitive withdrawal increments section epoch/revokes grant and old tickets but leaves service/capacity/money unchanged. Essential withdrawal or essential deletion invokes the normal terminal/refund path with clear confirm UI. Optional field/file deletion leaves engagement active; deletion and withdrawing consent are separate commands. Owner-approved D24 (2026-12-03) preserves Q12: INITIAL per-field deletion is allowed only after activation or closure; REQUESTED/ACCEPTED returns409 INITIAL_ASSESSMENT_FIXED. Whole INITIAL deletion with acknowledged canonical closure remains available before activation. Draft/attachment association checks prevent a file for a private revision being borrowed into a current shared response.

A valid authenticated age_years declaration below18 is processed as an eligibility-loss command **before** adult-only draft/share/request acceptance; return403 UNDERAGE_PARTICIPATION plus safe closure result, never publish it or merely reject it in a schema validator and leave other open engagements active. Draft text remains private; submitting a typed underage declaration is distinct from automatic draft sharing. Underage discovery writes participation UNDERAGE_DECLARED and closes affected open engagements; Phase1 User/session remains intact if otherwise active. Store only eligibility metadata on AthleteProfile, not duplicated birth data/medical values. New valid adult declaration can establish eligibility for a fresh request; old rows never reopen and no claim of official identity check is made.

<a id="tp8--minio-private-storage-and-access"></a>

## TP8 - Private storage, single-request uploads and new-request authorization

The academic contract still names MinIO. Owner approval2026-12-02 adopts PGSTY SILO, a MinIO-derived S3-compatible fork, at the exact immutable manifest in ADR0010; keep MinIO Python SDK7.2.20. The vulnerable original OSS candidate remains rejected. EXT-03 professor confirmation of the distribution substitution is required and outstanding; it does not suspend owner-authorized implementation. P2-024 owns clean pinned-installation or verified license-compliant offline proof. Do not expose a storage API/console publicly, return direct object URLs, or use mock storage as final acceptance. See [actual setup/limitations](../setup/phase-2-private-storage.md).

PrivateObjectStore remains a narrow SDK adapter with separate bootstrap and least-privilege runtime bucket credentials. Normal demo versioning is disabled; opaque environment/engagement/file UUID keys are immutable and contain no names/medical labels. Every stored application-controlled version/derivative must still be covered by deletion. Required image, SDK and policy behavior is verified against the qualified real service.

Use one POST multipart upload, with draft_revision, media_type and file bytes, under the existing same-origin Bearer/session/CSRF boundary. All other JSON routes keep their small body limit. This upload route alone permits bounded multipart overhead plus at most10MiB input; bounded tmpfs, a per-process admission limit and request/processing timeouts constrain temporary data. Strictly bounded pre-Django-auth spooling is permitted; no protected decoder or object-store write occurs before authentication, CSRF and current ownership/state/consent guards. Rejection/interruption cleans temporary data. No separate browser reservation/finalization protocol is needed.

Validate actual bytes, decode/re-encode JPEG/PNG with EXIF removal and bounded pixels/memory, structurally validate/rewrite PDFs and force safe download behavior. Reject unsupported, malformed, encrypted or active-content PDFs; no universal malware-safety claim. Enforce10MiB input/output,10 retained files and50MiB actual processed aggregate bytes. Under the short domain transaction reserve one pending attachment and actual processed bytes; perform encrypted PUT outside the gate; recheck current eligibility/revision/consent before READY publication. Failed or uncertain IO retains pending cleanup and its budget. Never publish an object whose authority was revoked during upload.

A small upload-status record (STAGED/UPLOADING/UNCERTAIN/SETTLED) and idempotent cleanup are sufficient; no generic IO-fencing coordinator. Do not claim final physical absence while a writer or multipart upload may still complete. Reconciliation or controlled maintenance must first establish settled writers, then verify object/version absence before completion and quota release.

Issue a short-lived signed application ticket bound to actor/session/file/current sharing epochs. Each new GET, including a retry or range request, checks the live session, role/ownership/association, effective engagement state/deadline, eligibility, current version/consent, retention and deletion status. Recheck before starting the response after bounded storage IO. A valid old signature never grants a new request after revocation. There is no storage redirect or public URL.

An already-authorized in-flight file response MAY finish after revocation. No per-chunk database check or immediate cancellation of transmitted/buffered bytes is promised. All subsequent protected requests must deny. Document this exact limit in the UI/help, API and acceptance tests; previously downloaded content cannot be remotely erased. Use no-store/nosniff/attachment headers, safe generated names and PDF sandbox policy; redact grant queries and credentials, audit file opens, and revoke frontend Blob URLs on session/view change.

Deletion first revokes in PostgreSQL and queues durable pending cleanup. Purge and confirm all application-controlled versions/derivatives in the owned environment namespace; an unavailable service or uncertain writer means pending, never a false physical-deletion success. P2-019/020 own retention and bounded orphan recovery. No destructive bucket-wide cleanup or existing-data migration is implied.

<a id="tp9--durable-work-deadlines-and-operations"></a>

## TP9 - One lightweight worker and durable pending outcomes

Use run_phase2_work (--once, bounded batch/poll options) in the existing backend image. One worker obtains session advisory singleton lock (21472,3); a second exits with a safe message. Web commands never acquire this worker lock. The domain gate remains (21472,2), with the existing session-to-gate lock order.

Keep finite WorkItem kinds, unique dedupe keys, due_at, attempts, last_error_code and PENDING/RUNNING/RETRY/DONE/BLOCKED states. Short state transactions release row locks before entering a domain command or doing IO. Only the sole lock-owning worker requeues interrupted RUNNING rows at startup; no lease, heartbeat, fencing-token framework or Redis business queue. Per-operation stable keys and domain constraints prevent duplicate financial/access/quota effects after retry.

Scans recover missing due expiration/refund/retention/delete work. Deadlines and read authorization remain effective even if the worker is delayed. External IO uses bounded timeouts; uncertain provider/storage outcomes stay durably pending until queried/reconciled. Retry known transient failures with bounded documented backoff; expose safe pending/blocked status. Never turn an attempted refund/deletion into confirmed success.

Use the same named domain operations as HTTP, synthetic fixtures and targeted process restart/singleton/idempotency checks. Parallel-worker fencing and specialized fault campaigns are outside the demo contract. P2-002 supplies the minimal skeleton; feature tickets prove their own durable outcomes.

<a id="tp10--deletion-journal-backups-and-restoration"></a>

## TP10 - Operator-controlled privacy manifest and matched demo recovery

Live privacy authority is PostgreSQL, with immediate transactional consent/deletion/access changes. No independent write-ahead privacy journal, hash chain, current-head barrier or automatic anti-rollback service is required. Retain non-sensitive deletion/revocation metadata needed for supported recovery, outside purgeable medical bodies.

Daily encrypted backup uses a documented maintenance command: quiesce relevant application and Mock writes, take one matched application+all-Mock DB checkpoint and associated private-object inventory/copy, verify the manifest/checksums, encrypt the bundle, then record success. Use separate mounted backup key, no sensitive temp disk/log output, a restricted dedicated directory and exact named target guards. For every recoverable backup bundle, expires_at is the EARLIEST of created_at+7days and effective_deletion_at+7days for any logically deleted assessment content present or possibly present in its DB/object/version/derivative contents, including pending/uncertain physical cleanup. The deletion timestamp is the effective logical-deletion time (the retention cutoff for automatic expiry), not later cleanup time. Unknown content coverage/timestamps cannot justify a longer expiry; a bundle already at/past its applicable deadline cannot be finalized as recoverable unless the relevant deleted content is verifiably excluded from both DB export and all controlled object copies. Copying/repacking never resets that deadline. A documented host schedule runs age-out independently of Compose; verify actual archive absence and preserve unrelated source/Git/Phase1/report artifacts. Thirty-day post-closure assessment retention is unchanged.

Operator current-state manifest v1 contains manifest_version, source_environment_id, target_environment_id, checkpoint_id, checkpoint_digest, generated_at, privacy_revision, deletions with resource/scope/effective_deletion_at and private_access_revocations with cause, affected actor/grant, engagement/resource, revision/epoch and effective time. Required causes cover engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal and explicit deletion; retention-expiry deletion is also included. Canonical JSON is authenticated with HMAC-SHA256 using a separate mounted local manifest key and fixed key_id. A checksum without a trusted reference is insufficient. Keys and medical bodies never enter this manifest. This is one small authenticated export, not a multi-key or chained journal platform.

Integrity does NOT establish freshness. Export the current privacy state in a controlled maintenance window; operator checks it against the current source/last known privacy revision and the intended environment/checkpoint. A manifest merely recovered from the old backup, a matching timestamp alone, or an operator checkbox with no current-state evidence is insufficient. If current privacy state cannot be established, private access stays disabled. Missing/invalid integrity, source/target/checkpoint mismatch, incomplete deletion/revocation data or unknown freshness all fail closed.

Restore only into a new isolated synthetic target with ingress/private APIs/workers disabled. Authenticate archives, confirm the selected checkpoint, restore application DB AND ALL Mock state together with corresponding objects, apply verified current actor/resource/revision denial for ALL revocation causes, invalidate prior file tickets, materialize deadlines and verify actual current authorization and cleanup status before private readiness. Pending physical cleanup is truthful and unreadable. Keep private access disabled until all mandatory current-state checks succeed.

Controlled demo rollback DISCARDs all synthetic application and Mock activity after the selected matched checkpoint. Do not merge later Mock receipts into the restored application or claim preservation of post-checkpoint events, production financial disaster recovery or zero-RPO behavior. Reapplying ALL current private-access revocation outcomes is the safety exception: it must not be discarded with financial/demo rollback. If the required current source/manifest is unavailable, that old backup is not permitted to serve private data.

The current operator-controlled manifest must cover ALL relevant private-access revocation outcomes: engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal and explicit deletion. Include minimal resource/engagement and affected actor/grant scope, effective time, superseded/revoked revision and access epoch, plus deletion scopes/effective_deletion_at (including retention expiry). Restore applies these outcomes before private access; no rollback may promote a revoked grant or superseded version. If the newer shared content is absent from an older checkpoint, do not fall back to older content. Apply actor-specific scopes without removing otherwise-authorized retained owner access. A manifest whose coverage/currentness cannot be established keeps private access disabled. This is still a small signed operator export, not an independent chained journal.

Required verification includes backup at d+6days during pending physical deletion (deadline d+7days), exact/past deadlines and verified full-content exclusion, plus older-checkpoint restore for each of the five revocation causes. No application/operational checks have been executed by this documentation correction.

P2-021 owns encrypted backup/host age-out; P2-022 owns actual isolated matched-checkpoint restore and manifest integrity/environment/checkpoint/current-state failures. No commands have been implemented or destructive operations authorized by this document update.

## TP11 — API and authorization

The [API contract](../api/phase-2-proposed-contract.md) is the route/payload authority for technical decomposition. Reuse /api/v1/, existing Bearer PublicJWTAuthentication/CSRF enforcement/error envelopes and secured Admin. No second cookie/session/token store or generic financial CRUD.

Authorization is centralized but repeated at required enforcement boundaries:
1. API authenticates current public session, role/completion and CSRF; scoped queryset prevents list/detail/filter/count oracles. Public directory uses only safe projection.
2. Command rechecks actor/resource relation, current effective state/deadline/eligibility, revision, consent and deletion state after locks.
3. SQL enforces cross-row/financial/quota/immutable invariants. This is defense in depth, not SQL inference of encrypted medical fields.
4. File gateway enforces current authorization for every NEW protected request as TP8; an already-authorized in-flight response may finish.
5. Worker uses explicit system operation authority with the same guards/idempotency, not an unrestricted fake superuser request.
6. Existing SecureAdminSite plus explicit new view permissions and explicit field/filter/query whitelists expose only commercial/financial/non-sensitive audit. No assessments/attachments/private_reason/current ticket registered or linked. has_add/change/delete false; no actions/state/refund edits; avoid hidden-relation search/order filters. Superuser does not bypass the medical application policy.

Owner commercial history remains after closure but medical retention is separately evaluated. Unrelated accounts get scoped404, wrong public role403, bad session401, state/version/idempotency409, expired or erased authorized resource410, bad schema400, unsupported media415, size413, temporary dependency503, accepted async work202. Error payloads use stable code/Persian message/request_id/field_errors and never raw exception. Financial unknown/pending is a real status200/202, not failure or success guessed from HTTP.

Audit extends existing append-only Event with nullable actor_user/resource kind/UUID and allowlisted non-sensitive metadata. Keep action/outcome/time/IDs/typed reasons, no request body/medical values/original filename/ticket/JWT/OTP/provider secrets. New audit writes are in business transaction except actual denied-read audit has its own bounded append. Process image and PDF errors redact embedded metadata. Existing Administrator audit/action names and protections remain.

## TP12 — Frontend architecture and six journeys

Extend existing App Router/CSS Modules, no frontend framework or client cache library. Reuse AccountShell, form/button/feedback/typography tokens and AuthProvider. Add narrow typed Phase2 API methods through the **existing publicSession authority**, including a binary response method; do not copy token handling or expose the private token. All methods capture generation/account/request identity, abort on navigation/session change and discard stale responses. Mutation receipts tied to generation; successful results from an old identity cannot restore sensitive state.

| Journey/routes | Components/data flow and alternatives |
| --- | --- |
| J1 Guest discovery: /coaches, /coaches/[coachId] | Safe public card/list/profile/package components, service filter only, cursor loading/empty/unavailable; no city/maps. Protected CTA uses existing auth flow with validated internal return target; no token on public SSR. |
| J2 Athlete request: /athlete/coaches/[coachId]/packages/[packageId]/request | Owned memory-only InitialAssessmentForm, service schema, explicit consent summary and request-time review; server returns snapshot/request deadlines. Package terms or offering collaboration terms changed since review (package_revision + offering_revision) returns409 OFFER_CHANGED for renewed visible confirmation, not silently substituting terms. Back/refresh before submit may lose unsaved memory draft with honest warning. |
| J3 Coach operations: /coach/services, /coach/engagements, /coach/engagements/[id] | Owned professional/package/capacity forms and association-scoped requests/active list; reviewed INITIAL only; accept/reject with clear deadline/capacity conflict; no fake verified toggle/delivery/chat/reviews. |
| J4 Athlete service/finance: /athlete/engagements, /athlete/engagements/[id], /athlete/engagements/[id]/payment | Effective status/deadline, immutable commercial/invoice terms, authentic Mock controls, pending verification/definitive failure, held/refund-pending/confirmed amounts; no duplicate attempt button while unknown. Cancel confirmation/reasons; refresh/poll safe status not a repeated charge. |
| J5 Assessment and files: /athlete/engagements/[id]/assessment (Coach read panel on detail) | Distinct private draft/shared version; fresh consent, optional sensitive form/files only active, withdrawal vs deletion dialogs and closure warning for essential content. Scoped binary file fetch, Blob lifetime fenced, pending physical deletion shown. After closure owner retained-data view/cutoff; Coach has history only. |
| J6 Administration/operations/history | Existing /admin/ secured projections, appropriate read-only history panels, no public Admin login reuse. Private operator commands/work health for retry/restore; not a medical viewer or settlement console. |

Protected data loads after session RESTORING resolves; no guest/protected-content flash. Use per-view loading skeleton/status, distinct empty/denied/not-found/offline/conflict states, safe preserved form input, accessible live regions/focus/field association, Persian labels and mixed-direction formatting. After mutation refetch effective aggregate from backend; local optimistic success cannot grant payment/access. Countdown uses server_now offset as informative display; refetch on focus/cutoff and disable stale actions, backend remains authority.

Polling for pending payment/refund/deletion uses bounded backoff while visible; cancellation/unmount/account change aborts. Do not put medical content/tickets/JWT in localStorage/sessionStorage/URL/query cache/analytics. BFCache/pageshow and cross-tab session end clear protected state/Blob URLs and restore through existing auth rules. Public cached coach card cannot grant private request authority. Navigation adds only currently supported pages; no disabled tiles suggesting actual plans/chat are live.

## TP13 — Infrastructure, dependencies and operational cost

All entries below are **proposed**, not installed/changed. Retain PostgreSQL/Redis/Caddy/Next/Django pinned baseline. Extend preparation tooling later with isolated env markers/networks/volumes/secrets and do not overwrite .local files.

| Change | Why / alternatives / cost and gate |
| --- | --- |
| Qualified private object-storage service | MinIO remains the named academic requirement. SILO evaluation only; adoption blocked pending demonstrated compatibility/licensing/provenance/storage behavior/academic suitability and owner substitution approval. P2-004 owns immutable image digest and ordinary dependency assessment. No vulnerable original OSS or automatic AIStor fallback. |
| minio7.2.20 Python SDK | Small explicit PrivateObjectStore adapter; avoids large django-storages integration and exposed public URL generation. Verify Python3.14/build TLS/client compatibility and pin hashes in authorized dependency stage. |
| Pillow13.0.0 | Required actual image decode/EXIF normalization; existing dependencies do not supply it. Native build/wheel/resource gate, bounded pixel/process limits. |
| pikepdf10.18.2 | Structured PDF validation/rewrite; extension-only or regex PDF inspection is inadequate. Native wheel/qpdf compatibility gate and rejection tests; no AV security claim. |
| jsonschema4.26.0 | Versioned service-dependent assessment schemas over dynamic JSONB; DRF manual field checks considered but duplicated nested draft/share logic. Keep schema once and validate draft/submit modes. |
| Existing cryptography and Django signing | AES-GCM envelopes/backup encryption and signed application grant; no KMS/auth library added. Separate mounted key files/kid, guarded logs; keys never in Git or Compose output/evidence. |
| Same-image Phase2 worker | One singleton management worker with durable pending/retry rows; no leases/fencing framework or new queue platform. |
| PostgreSQL roles/functions | Preserve runtime/migrator distinction and append-only ledger/audit enforcement. Mock uses application authority; no separate provider credential/role. |
| Privacy manifest/backup maintenance tooling | Small current-state authenticated manifest and operator restore checks; daily encrypted matched backup,30day retention and7day expiry remain. Host age-out is documented/tested independently of Compose. No chained journal platform. |
| Bounded ASGI upload + tmpfs | Django ASGI may spool the bounded multipart body before auth. Add outer cumulative-body guard/admission for the exact route and TMPDIR tmpfs to backend/worker/all test-demo overlays, bounded64MiB; fail closed if absent. Existing auth/CSRF still authorizes processing. Verify unauthorized/oversize body causes no persistent plaintext/temp/MinIO copy. |
| Targeted Caddy/private file route | Same origin; bounded single-request multipart upload, no-store content, query redaction, no MinIO public route. Retain existing CSRF/admin/rate/session routes and frontend JSON guards. |
| Isolated test overlay/health probes | Real PG/Redis and separately qualified storage as needed; foundation gate does not await storage. Private restore readiness requires verified manifest identity/integrity and established current privacy state, not a journal head. |

Candidate library versions were checked against official package metadata on2026-11-25; availability is not a security/performance certification. Implementation must verify source/image hashes, Python3.14 wheels, PDF checks, MinIO startup/private policies and licenses before adopting. A failed dependency compatibility gate permits equivalent minor/pinned library revisions within the same seam, with recorded rationale; storage replacement/material security change needs approval.

Use lightweight engine/disk/memory probes, serialize heavy source builds, PostgreSQL suites and browser runs; reuse unchanged images. Start only required owned services. No Docker/WSL restart, volume prune, Redis flush or existing backup deletion is authorized by this plan. No arbitrary throughput/uptime SLA.

## TP14 — Test strategy and all98 acceptance sets

[Coverage map](../verification/phase-2-technical-coverage.md) assigns every P2-FR001–074, NFR001–016 and DEL001–008 to its AC, source, owning slice/module and verification category. It expands the approved categories into executable future check families. It does not replace AC assertions or mark them passed.

- U: pure schema/time/effective-state, money conversion and ledger arithmetic; test real behavior, not mirrors of service code.
- A: DRF through real auth/CSRF with role/owner/state/consent/revision matrix; lists/detail/count/filter/nested IDs/reparenting, privileged Admin denial and safe errors.
- P: real isolated PostgreSQL, app and migrator/provider roles, check/partial unique/FK/trigger/grant/migration tests. Independent connections and barriers exercise final-slot accept, duplicate triple, capacity reduction, cancel/pay/deadline, ledger/refund, consent/share and quota races. Assert committed results and sums, not just HTTP statuses. Redis real where abuse/session regression uses it; no business locking in Redis.
- M: real isolated MinIO private-bucket denial, valid/spoofed JPEG/PNG/PDF, EXIF/PDF limits,10MiB/10/50MiB exact/over, concurrent reservations, authorization changed before ticket expiry, superseded draft/file reads, staged object failure, all-version physical absence and orphan namespace safety. A stub alone cannot satisfy these.
- B: real browser through Caddy shared origin → actual Next/Django on isolated services for J1–J6, Persian RTL/accessibility/responsive/empty/error/pending states, session reload/navigation/cross-tab races and genuine persistence.
- O: singleton worker restart, durable pending refund/deletion, exact30day retention, actual7day encrypted backup expiry, matched application/Mock checkpoint rollback and privacy manifest integrity/environment/checkpoint/currentness failures. No lease/fencing or independent-current-provider restore claim.
- D: traceability, source/version manifests, actual schema/diagrams/API/SRS/demo/screenshots/review/report/offline/print/release evidence.

Planning created no implementation test or executed acceptance. Future tests live alongside existing backend unit/API tests and guarded Django database runner; frontend Vitest and Playwright conventions remain. The existing runner refuses unsafe target/keepdb/parallel flags: extend its target guards for named Phase2 test DB/Redis/qualified storage/manifest, never bypass them or silently rely on pytest discovery of a wrong directory. Store test credentials outside Git, run isolated synthetic accounts/files, no real medical/card data or demo quotas. Unit tests may fake a seam; real integration acceptance must not.

Feature development runs targeted changed-seam tests; each slice runs integrated browser/API/storage and negative cases applicable to it plus affected Phase1 regression. Formal release runs all98 AC evidence reconciliation plus all cumulative Phase1 contracts/amendments: phone OTP/guarded production refusal, session replacement/expiry/revocation/CSRF, own profile/roles/navigation, Admin password/TOTP/recovery/audit, populated migrations and typecheck/build. Retain actual failed/blocked/skipped results and source identity; no summing overlapping runs into invented suite totals.

## TP15 — Dependency-aware vertical slices and gates

These are design slices, **not tickets** or implementation permission. to-tickets will create bounded integrated records only after this plan is approved.

| Slice | Observable integrated result / dependency | Gate before progressing |
| --- | --- | --- |
| S00 - staged foundations | P2-001/002 enable PG/Redis/application work; P2-003 supplies simple encryption; P2-004 separately owns the unresolved storage gate. | Foundation review/regressions before catalog; storage qualification before files. No journal/fencing/financial-role prototype blocks catalog. |
| S01 — real Coach offers | Depends S00. Public directory/profile and owned Coach packages/capacity frontend+API, controlled synthetic eligibility provenance. | Actual stored public projection/ownership; no contacts/fakeverification; package history/snapshot integration prepared. |
| S02 — reviewed request and response | Depends S01. Athlete initial/consent/request and Coach request review/accept/reject/withdraw, shared capacity/open uniqueness, immutable snapshots/invoice, deadlines/worker/UI. | Same-triple and last-slot races, exact72/48h effective expiration, access denial/capacity release, no charge button claiming unbuilt provider. |
| S03 — real mock financial cooperation | Depends S02. Mock attempt/verification/activation, actual escrow postings, cancellation/unfulfilled/eligibility/essential withdrawal/full obligations, retry/refund/history and read-only financial Admin. | All payment race/unknown/duplicate/late/additional cases, ledger immutability and SQL constraints, no payout; terminal access/capacity independent of refund. |
| S04 — active private assessment and files | Depends S03 and S00 privacy foundation. Active section drafts/replacement/consent/file upload/view/withdraw/delete frontend+API, Coach current-only reads. | Real MinIO validation/quota/revocation, no unconsented/superseded/privileged data; stale frontend responses and already-issued grant tests. |
| S05 - data lifecycle and maintenance | Retention, verified deletion, simple orphan recovery, daily encrypted backup and operator-controlled restore. | Actual30/7day boundaries, pending cleanup/retry, matched Mock checkpoint and valid/current privacy manifest before private access. |
| S06 — cumulative academic candidate | Depends all. All journeys/98sets/Phase1 regressions, current technical/database docs, actual demo/screenshots/report/print, independent review/corrections and release evidence preparation. | Complete PROJECT_RULES gate; human report review where required; owner Git authorization separately; no implied professor acceptance. |

Deadline enforcement, revocation, work durability and related negative tests ship **with** each relevant feature; they are not postponed to S05/final hardening. Update docs/evidence at each slice, keep progress checkpoint concise. Dependency gate failure blocks only affected downstream work. EXT-01/02 do not blanket-block technical slices.

## TP16 — Academic delivery and risk register

During each slice update current SRS, API/error/permission docs, actual migration/ERD diagrams once implemented, architecture components/sequences, source-matched acceptance ledger and independent review evidence. Record commands/environments/source hashes, failed attempts and real screenshots without credentials/private data. At S06 reproduce professor demo on isolated target; compile self-contained Persian RTL HTML with embedded actual assets, offline/manual/print/PDF checks and required human report approval; preserve old Phase1 reports. Reconcile all eight academic obligations, exact source/artifact manifest and intended v0.2.0 checkpoint. No deadline/table target/professor approval is invented.

| Significant risk | Mitigation / integration proof |
| --- | --- |
| Coarse gate bottleneck/lock inversion | Short bounded DB work only, session-first order, trigger try-lock failure, workers claim then commit. Contention tests; future throughput redesign only with evidence. |
| Provider success/local rollback or late confirmation | Separate provider durability, stable keys, exact-time activation, append-only transfer conservation, durable full refunds and reconciliation. |
| Hidden medical access via Admin/file ticket/draft | Explicit projections, no medical Admin registration, per-read current guard, section versions/epochs, real cross-role/old-link/superseded tests. |
| Current privacy manifest integrity/currentness cannot be established | Keep private access disabled; verify signature, environment/checkpoint binding and source-backed current state for all five private-access revocation causes in TP10. Signature alone is insufficient; no independent journal. |
| Physical deletion/backup resurrection | Durable obligations, actual object-version absence, daily encrypted matched application/Mock checkpoint and verified CURRENT operator manifest before private readiness; unknown state remains disabled. |
| Native decoder/MinIO supply or resource limits | Pinned candidate build/security/wheel checks, bounded processing, internal storage, serialized heavy work. Candidate source viability unexecuted at this stage. |
| Phase1 session/CSRF/name-only update regressions | Existing provider authority and lock order preserved, generation fences, targeted + cumulative actual regressions. |
| False academic completeness |98clause evidence ledger and eight delivery gates, real reports/screenshots/human review, source identity, separate Git approval. |

No unresolved product question is required to complete this design. Engineering viability gates (candidate dependencies, actual SQL/MinIO/singleton worker/manifest/restore proofs) are future implementation verification, not claimed successes. If current privacy state for all five TP10 revocation causes cannot be established from the operator manifest and source evidence, private access remains disabled; an older backup alone is insufficient. SILO remains evaluation-only and no storage substitution/adoption approval is implied. Already delivered bytes/recipient copies cannot be erased remotely. No production readiness or regulatory compliance claim is made.

Phase3 remains actual program creation/delivery/revisions, fulfilled release, commissions/settlement, credentials review, chat/ranking. Phase4 final deployment/hardening/defense; current security is included now. No maps, in-person/supplements/cart/subscription/automaticrenewal/realpayments/disputes/medicalAdmin or simulated delivered success is introduced.

## TP17 — Primary technical references

These explain mechanisms, not new product authority; checked2026-11-25. PostgreSQL clock distinctions and row/advisory-lock behavior: [time functions](https://www.postgresql.org/docs/17/functions-datetime.html), [locking](https://www.postgresql.org/docs/17/explicit-locking.html). Django transaction/on_commit behavior: [transactions](https://docs.djangoproject.com/en/5.2/topics/db/transactions/). AES-GCM nonce/authentication requirements: [cryptography AEAD](https://cryptography.io/en/latest/hazmat/primitives/aead/). MinIO source/distribution and SDK: [official repository](https://github.com/minio/minio), [Python SDK](https://github.com/minio/minio-py). Image/PDF processing limitations: [Pillow releases](https://pillow.readthedocs.io/en/stable/releasenotes/index.html), [pikepdf security](https://pikepdf.readthedocs.io/en/latest/topics/security.html). Candidate metadata: [MinIO SDK](https://pypi.org/project/minio/7.2.20/), [Pillow](https://pypi.org/project/Pillow/13.0.0/), [pikepdf](https://pypi.org/project/pikepdf/10.18.2/), [jsonschema](https://pypi.org/project/jsonschema/4.26.0/).


Django ASGI pre-middleware body spooling is checked against [the official handler source](https://raw.githubusercontent.com/django/django/stable/5.2.x/django/core/handlers/asgi.py); the planned outer body limit and tmpfs are required, without assuming that the chosen HTTP upload method bypasses ASGI buffering.

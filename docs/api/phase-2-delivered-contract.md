# Phase2 delivered API increments

**Current cumulative delivery2026-12-03:** P2-001–023 reviewed complete. [Actual generated OpenAPI](phase-2-openapi.json) was fetched from the production-built guarded phone application;46 paths, titlePhase2/version0.2.0-candidate, [source/runtime/hash receipt](../verification/p2-024/current-runtime-and-openapi.json). This does not establish stable release/human approval. The incremental sections below retain their original dates/future-stage wording as history; current [architecture](../architecture/phase-2-delivered-architecture.md), [SRS](../specifications/phase-2-srs-delivered.md), [full schema](../database/phase-2-physical-erd.md) and [demonstration](../demo/phase-2-professor-demonstration.md) consolidate delivered behavior.

## Cumulative API conventions

All product routes remain under `/api/v1/`. Public Coach/package reads are anonymous; other product operations use the existing memory-only Bearer/current PostgreSQL session. Unsafe browser operations additionally enforce CSRF. Domain-changing commands use UUID `Idempotency-Key` and expected revisions where required; an access-grant is a read capability, not a business mutation. Foreign resource identifiers are not an ownership bypass.400validation,401authentication,403currentpermission/consent,404unrelated/missing resource,409stale/conflictingcommand/state,410expiredretention,413size,429limits and503unavailable/pendingoperationalreadiness remain truthful structured API errors. Exact response bodies/error codes and request serializers are in the generated schema and owning implementation below; statuses are not interchangeable retry instructions.

| Area | Actual route families / boundary |
| --- | --- |
| Public offerings | `/coaches/`, `/coaches/{id}/`, public Coach packages; current eligible available offerings only |
| Coach management | own professional-profile, packages and capacity; Coach role/ownership, exact integer price and safe occupancy constraints |
| Engagements | Athlete/Coach lists, detail, request submission, accept/reject/withdraw/cancel, invoice/financial summary; canonical transition guards/deadlines/snapshots |
| Finance | engagement payment-attempts, attempt detail/mock-outcome/verify, financial-history/refunds; actual verified local Mock/immutable history, no ledger CRUD/payout |
| Assessments | INITIAL/SENSITIVE read/draft/share/withdraw-consent/delete/optional-field delete/deletion-status; ownership/current state/version/consent/retention |
| Files | engagement assessment-files, file status/delete/access-grant/content; authenticated signed application URI, no object URL, current reauthorization on every new request |
| Administration and operations | Existing secured `/admin/` explicitly permission-controlled read-only commercial/financial/nonmedical audit; no private payloads. Maintenance/backup/restore are guarded local commands, not generic HTTP CRUD. |

`/api/schema/` and `/api/docs/` are local nonproduction documentation endpoints; production retains secured administration documentation. No source schema exposes a live token, medical value or file grant. Existing Phase1 account/auth/dashboard routes remain in the cumulative schema. API-browser redirects/auth restorations do not weaken backend enforcement.

2026-11-26. This is actual incremental behavior, not a claim that the complete [approved API design](phase-2-proposed-contract.md) is delivered. Root README and the execution checkpoint establish current completion. Preserve all Phase1 authentication/session/API guarantees and the original `/api/v1/` boundary.

## P2-020 operational boundary (reviewed complete)

No HTTP or Administrator mutation endpoint is added. Existing public role/session/CSRF/ownership/state/consent/file guards remain. Operator-only phase2_status is a read-only management projection of environment/time, finite grouped WorkItem/Attachment counts/budgets and capacity mismatches; it exposes no medical body, credential, live link, key or arbitrary exception. maintain_phase2_storage accepts typed existing cleanup retries or explicitly scoped quiescent file/orphan maintenance. It cannot retry finance, bypass MULTIPART_UNVERIFIED, delete live registered files, reset product deadlines or mark pending work physically complete without actual verification. [Operator contract and setup](../setup/phase-2-storage-maintenance.md), [evidence/review](../verification/p2-020/README.md). Later backup/restore and final acceptance remain unclaimed.


## P2-019 owner retention and deletion

All operations use existing public JWT/current session, Athlete ownership and backend retention guards. Mutations additionally require CSRF and UUID Idempotency-Key; no Admin/Coach bypass exists.

| Method / route under `/api/v1/` | Actual behavior |
| --- | --- |
| DELETE `engagements/{id}/assessment/{kind}/` | `{current_revision,acknowledge_closure?}`. Opaque current_revision is draft:shared:access epoch. Whole open INITIAL requires true acknowledgment or400; canonical closure releases capacity/revokes access and creates full confirmed-payment refund obligation without awaiting provider IO. SENSITIVE does not close.202 pending,200 verified replay; stale409, expired410. |
| DELETE `engagements/{id}/assessment/{kind}/fields/{field}/` | `{expected_revision}` uses the same opaque owner CAS. Optional allowlist only; essential field400. D24: INITIAL REQUESTED/ACCEPTED409 INITIAL_ASSESSMENT_FIXED; ACTIVE/closed within retention allowed. Remaining body becomes private draft; old sharing/files lose Coach access; fresh consent is required. No independent cancellation or commercial change.200 verified body-slot rewrite. |
| GET `engagements/{id}/deletion-status/` | Owner-only non-medical history remains after content cutoff. `{scopes,retention_due_at,server_now}`; scope has kind, optional field_code, actual PENDING/VERIFIED, cleanup_state, requested_at, effective_deletion_at, time_basis and nullable physical_verified_at. No clinical body, storage key or access grant. |

Deletion result is `{deletion_status,scope,status_url,engagement}`. Effective deletion time and physical verification time are distinct; pending never means physical success. Full-section markers are irreversible; optional field work remains auditable without retaining erased values. GET assessment adds owner-only `current_revision` per section and existing backend retention_due_at/server_now drives the owner cutoff UI; Coach never receives private counters/drafts. At cutoff the frontend fences old private reads and clears displayed content before fresh authorization. Visible-only status polling backs off5-30seconds. See [executed evidence/review](../verification/p2-019/README.md). This is an implementation increment, not final multi-ticket acceptance.


## P2-018 current file access (reviewed complete)

The018 increment extends the017/016 rows below. Existing PublicJWT/current session remains mandatory; POST grant also requires CSRF and an empty JSON body. It creates a short-lived read capability, not a financial/business command or a new authentication session; it does not require a command receipt/Idempotency-Key. All actual file reads are audited with non-sensitive actor/resource/revision metadata only.

| Method / route under `/api/v1/` | Actual current behavior |
| --- | --- |
| POST `assessment-files/{file}/access-grant/` | Owner within retention or current consenting associated eligible ACTIVE Coach.200 `{download_url,expires_at}`;60second signed application URI bound to actor/session/file/section/engagement/current lifecycle. No object-store URL or JWT in the URI. |
| GET/HEAD `assessment-files/{file}/content/?grant=...` | Existing Bearer and all CURRENT predicates required, before and after bounded SDK IO.200 actual JPEG/PNG/PDF bytes, generated attachment filename, no-store/private, nosniff, sandbox/no-referrer. Every new request including Range reauthorizes; Range deliberately receives a whole authorized file (`Accept-Ranges:none`), never cached206/304 or redirect. Invalid/old/revoked grant403; unrelated ID404; unavailable/corrupt storage503. |
| GET `engagements/{id}/assessment-files/` | Owner retained view unchanged. Current associated ACTIVE Coach receives only currently consented SHARED items; quota reflects only those authorized files, not private counts/IDs/bytes. Closure/ineligibility403. |
| GET `assessment-files/{file}/status/` | Owner retained status unchanged; current consenting Coach sees safe shared metadata only while eligible. No pending/private/deleted-owner metadata leak. |
| POST `engagements/{id}/assessment/SENSITIVE/share/` | Existing version-bound consent now accepts explicit selected attachment UUIDs (max10, unique, same section, READY/SHARED and settled). New shared revision binds selected files; omitted formerly shared files are superseded/inaccessible and queued for deletion. INITIAL attachments remain unavailable. Empty selection intentionally shares no files. |

Each new file request rebuilds current authority; valid signatures alone are insufficient. Already-authorized in-flight responses may finish after revocation, and recipient downloads cannot be remotely erased. Short permission transactions validate current session without retaining its row lock; SDK IO/decryption/response emission remain outside. The owner UI obtains bytes through the existing guarded session client and transient Blob download, never direct storage navigation. [018 evidence](../verification/p2-018/README.md). Automatic cleanup/recovery019/020 and backups/restore021/022 remain subsequent work; no final98-set pass is claimed.

## P2-017 owner file operations (reviewed complete)

All routes require the existing PublicJWT/current account/session; mutations require CSRF and UUID Idempotency-Key. No direct storage URL or filename is returned. `FileView.revision` is the current file access_epoch; DELETE expected_revision refers to it. MIME/input/output/quota checks are backend-authoritative.

| Method / route under `/api/v1/` | Actual current behavior |
| --- | --- |
| POST `engagements/{id}/assessment-files/` | Own Athlete, ACTIVE, stored current SENSITIVE draft. Multipart `draft_revision`, `media_type`, `file`.201 READY after real normalized/encrypted PUT and current-state recheck;202 preserves uncertain cleanup/budget. No unconsented automatic sharing. |
| GET `engagements/{id}/assessment-files/` | Current retained owner only in017. `{items,quota}` includes pending budgets and safe generated metadata. No medical-body decryption for metadata access; no Coach draft count/ID leakage. |
| DELETE `assessment-files/{file}/` | Own retained file, JSON `{expected_revision}`. Revoke/increment epoch first; settled all-version absence permits200 DELETED and actual physical_verified_at/quota release. Uncertain IO returns202 with pending truth; optional deletion leaves coaching/money unchanged. |
| GET `assessment-files/{file}/status/` | Own retained metadata only, including deletion_status/physical_verified_at. Closed-owner access ends at the same30day cutoff; unrelated IDs404. |

10MiB input/output,10retained files/50MiB actual processed bytes,12MP static image and bounded processing limits are enforced with real service evidence. Superseding/share/file content/grant routes remain018, full operational cleanup019/020, backups/restoration021/022. These are reviewed delivered paths, not all98ACs passing. [Evidence and source applicability](../verification/p2-017/README.md).

## P2-016 active assessments and consent

| Method / route under `/api/v1/` | Actual request and behavior |
| --- | --- |
| PUT `engagements/{id}/assessment/{kind}/draft/` | Owning Athlete/current session/CSRF, UUID Idempotency-Key, required If-Match of draft_revision. Body `{schema_version:1,payload}`; ACTIVE/eligible/not-deleted only. Schema-valid partial payload permitted.200 current owner SectionView, including draft_payload/draft_revision; saving never changes shared content/grant or money |
| POST `engagements/{id}/assessment/{kind}/share/` | Owner/ACTIVE/current draft and shared revision. `{draft_revision,expected_revision,attachment_ids:[],consent:{confirmed:true,notice_version:1,scope:kind}}`. Complete initial schema, optional service-specific sensitive schema;200 current owner SectionView. Fresh consent/supersession/epoch/new encrypted shared revision atomically replace old sharing; no historical medical body archive |
| POST `engagements/{id}/assessment/SENSITIVE/withdraw-consent/` | Owner/current named consent and shared revision, `{consent_id,expected_revision}`.200 `{engagement,consent_id,revoked:true}`. Revoke grant/increment epoch; keep ACTIVE/capacity/escrow unchanged. Existing INITIAL withdrawal still requires closure acknowledgment and canonical full-refund closure |

The existing assessment GET now decrypts only latest authorized INITIAL/SENSITIVE content, with private draft fields **only for the retained owner**. Coaches never receive drafts, empty/unshared sensitive sections, revoked/superseded content or unrelated assessment IDs. Closed/ineligible Coach access ends immediately; a retained never-shared owner draft remains readable within the existing30-day cutoff. No old-version read endpoint exists. Owner UI separates retained private drafts from shared content and labels revoked sharing truthfully.

Kinds are INITIAL/SENSITIVE only. Draft initial fields use the same common full/partial validator as submission; sensitive fields are optional injuries/medical_limitations plus NUTRITION-only food_allergies. Unknown fields, invalid types, controls or cross-service data400; missing revision428, stale revision/invalid state409, wrong role403, unrelated404, expired owner retention410. All new mutations retain current public authentication/CSRF/idempotency and TP5 ordered locks; no key/provider/storage IO under the gate. Underage integral declarations on save or retained-draft share commit eligibility loss/full-refund closure and return403, preserving otherwise-active Phase1 identity/session. Replayed commands return current authorized content, never frozen medical receipts; the editor synchronizes to that actual body and clears consent before enabling fresh sharing.

Nonempty attachment_ids currently400 `ATTACHMENTS_UNAVAILABLE`: actual qualified file association belongs017/018, not a fabricated storage flow. Field/section deletion/purge/status and full operational restore remain019-022. `assessments.privacy.current_privacy_metadata()` provides a non-medical, environment/time-identified current snapshot seam only; no public export endpoint or complete integrity/freshness/readiness claim. [Actual evidence/review](../verification/p2-016/README.md).

## P2-015 secured Administrator projections

The existing `/admin/` password/TOTP/current-session gate, including `accounts.view_user`, remains mandatory. Three additional independent permissions expose only read-only projections:

| Permission | GET list/detail routes under `/admin/` |
| --- | --- |
| `engagements.view_commercial_engagement` | `engagements/engagement/` |
| `finance.view_financial_records` | `finance/invoice/`, `finance/paymentattempt/`, `finance/providerevent/`, `finance/ledgerposting/`, `finance/refundobligation/` |
| `engagements.view_phase2_operational_audit` | `engagements/workitem/`, `security_audit/businessauditevent/` |

Detail uses `{id}/change/` because this is the existing Django Admin read-only convention; its name grants no mutation authority. Lists paginate25 and search opaque identifiers (business audit also finite action/resource names); filter/lookup/order surfaces are limited to displayed non-sensitive columns. Hidden-field filters400; missing permission, partial MFA, public JWT and add/change/delete POST403. Bulk actions are absent, including for superusers. Default `finance.view_invoice` alone does not grant the custom financial scope.

No assessment/consent/private-file/credential/MockTransaction model or original raw Event is registered; those Admin routes404. Commercial views omit encrypted reasons; payment views omit merchant/request keys and Mock scenario controls; work views omit scope/dedupe bodies; business-audit views omit arbitrary metadata, operator claims and security reasons. Public assessment APIs still reject Admin-cookie-only authentication. No new public API or discretionary state/refund endpoint is introduced. Actual runtime financial SQL permissions remain unchanged. [Evidence](../verification/p2-015/README.md), [isolated browser setup](../setup/phase-2-admin-browser.md). Real attachment/version negatives remain P2-018.

## P2-005 professional profiles and directory

| Method and route | Actual behavior |
| --- | --- |
| GET `/api/v1/coaches/` | Guest-safe eligible, active Coach cards; no contact/provisioning-operator fields, fabricated history or ratings. Cursor order is `(created_at, UUID)`; cursor is signed and opaque. Default20/max50 records; optional service type is TRAINING/NUTRITION. No available packages exist until P2-006, so the available-service filter currently finds none. Response has items/next_cursor/server_now |
| GET `/api/v1/coaches/{offering_id}/` | Current public detail or404 when unavailable/revoked/inactive; professional introduction, specialties, collaboration conditions, explicit synthetic provenance and currently empty packages |
| GET `/api/v1/coach/professional-profile/` | Existing authenticated, complete Coach account only. Read-only eligibility/provenance; owned editable text. Before an offering exists, returns an honest default draft with id=null and revision0 without inserting on GET. ETag carries revision |
| PATCH `/api/v1/coach/professional-profile/` | Existing live session/role/profile and CSRF; required UUID Idempotency-Key and If-Match revision. Only introduction/conditions (nonblank,max2000, safe text) and distinct TRAINING/NUTRITION specialties (max2). First edit persists the offering; current revision increments. No owner/eligibility/credential/contact mutation. Stale409, missing version428, invalid input400, unavailable503. Replays reauthorize and return current safe projection |

The profile id is a `CoachOffering` UUID, distinct from User/CoachProfile IDs. Currency/packages/engagement operations are not claimed by this increment. Backend authorization applies to direct API access; hidden UI is not a permission boundary. Unverified Coaches may edit their own profile but cannot grant themselves public eligibility. Projections remain `no-store, private` under existing API middleware. Swagger metadata describes these delivered request/response/header boundaries.

The controlled `provision_phase2_demo_coach` management command requires an explicitly synthetic, non-production local operations context, hidden operator credential and `provision_demo_coach` permission in the existing host operator store. The generator accepts that permission without granting Administrator powers. New stores are created with explicit permissions, never overwriting an existing store:

`python scripts/prepare-operator.py --operator <operator-id> --permission provision_demo_coach --output <new-private-store-path>`

Run the management command in the existing guarded local phone-demo operations profile with `--user-id <uuid> --operator-id <id> --confirm-synthetic`, optionally `--revoke` and stable `--request-key`. Mount the private store read-only through the existing operations setup; never pass credentials as command arguments or publish them. This does not approve real credential verification. Each immutable provisioning/revocation event retains the verified operator ID; `credential_verified` is unchanged. Later engagement tickets extend eligibility-loss closure; there are no engagements in this increment.

## Frontend and verification

Actual routes are `/coaches`, `/coaches/{offering_id}` and `/coach/professional-profile`, linked from existing public/account navigation. Persian RTL, current-session restoration, memory-only JWT capability, per-load async cancellation, loading/error/retry/empty feedback and honest synthetic provenance are implemented. No purchase, delivery or rating action is fabricated.

[P2-005 evidence](../verification/p2-005/README.md) records real API/PG verification, browser flows, snapshots and independent findings/corrections. The isolated browser overlay uses real Django/Next/Caddy/PG/Redis and genuine synthetic legacy refresh sessions, in a dedicated test browser context; it does not change or claim to verify production phone ownership. Its fresh ignored private fixture files must never enter Git/evidence. The existing phone-demo authentication guard remains unchanged. Storage remains unqualified/unadopted and unused.

## P2-006 packages (supersedes the earlier empty-package increment)

| Method and route | Actual behavior |
| --- | --- |
| GET `/api/v1/coaches/{coach_id}/packages/` | Current eligible public Coach and available packages only; signed composite cursor, type filter, default20/max50. Coach list/detail now project real available packages and the service-type filter uses actual available offerings |
| GET/POST `/api/v1/coach/packages/` | Coach-owned paginated list (type/availability filters); create requires existing session/role/CSRF and UUID Idempotency-Key |
| GET/PATCH `/api/v1/coach/packages/{package_id}/` | Current owner only; unrelated Coach404, wrong role403. PATCH requires CSRF, UUID Idempotency-Key and If-Match. Stale revision409; unsupported/forged fields400. No DELETE |

Fields: title, description, TRAINING/NUTRITION service_type, positive duration_days (24h days), positive integer `price_toman`, nonnegative revision_count and is_available. Money responses contain decimal-string price_irr and price_toman plus explicit IRR currency; exact multiply/divide by10 without floats. Database checks enforce valid service/duration/whole-toman IRR; identity/owner SQL guard prevents reassignment. Deactivation keeps the historical row. Future Engagement snapshot/FK behavior remains P2-007/008/009 work.

The actual `/coach/packages` form uses the same current-session provider, generation guards and Persian RTL components. It distinguishes unavailable list data from successful empty results, offers retry preserving drafts, handles stale edits and displays current stored terms publicly. No payment/delivery function is fabricated. [P2-006 evidence](../verification/p2-006/README.md) includes S01 shared-origin integration and production-build verification.

## P2-007 capacity

GET `/api/v1/coach/capacity/` returns `{limit,occupied,effective_available,revision,server_now}` for the current Coach only, initially zero without creating a row. PATCH accepts only `{limit:<integer 0..2147483647>}` with CSRF, UUID Idempotency-Key and If-Match. Below occupied409; stale409; missing revision428; forged fields400; wrong role403; no live session401. Replay reauthorizes and returns the current projection, without a second increment. Revision shares the owned offering revision. The audit records only old/new counts and revision.

`/coach/capacity` integrates current actual values, Persian whole-number input, pending/success/error/reload states and existing account navigation. Capacity counts stored ACCEPTED/ACTIVE states; effective-expiry integration is P2-009 and no public request/payment transition is exposed yet. [P2-007 evidence](../verification/p2-007/README.md) records SQL, role, concurrency, browser and migration results.

## P2-008 requests and authorized initial assessment

| Method and route | Actual behavior |
| --- | --- |
| POST `/api/v1/athlete/engagements/` | Current complete Athlete, live session/CSRF, UUID Idempotency-Key. Requires package_id/package_revision/offering_revision, initial_assessment and explicit `{confirmed:true,notice_version:1,scope:INITIAL}` consent. Atomic request/commercial snapshot/encrypted INITIAL+empty SENSITIVE section/grant/expiry work/audit. No charge or slot reservation |
| GET `/api/v1/athlete/engagements/` / `/api/v1/coach/engagements/` | Current matching role, association/ownership-scoped commercial history; signed composite cursor/limit and effective_state filter. No assessment values in summaries |
| GET `/api/v1/engagements/{id}/` | Associated party commercial detail, immutable terms/price, effective state/deadlines/server_now, current revision. Unrelated404; no public/Admin bypass |
| GET `/api/v1/engagements/{id}/assessment/` | Authorized retained owner or associated currently eligible Coach with current initial consent and effective open state. Coach receives only shared INITIAL, no draft/sensitive body. Closed/ineligible/withdrawn access denied; owner retention cutoff30days is authoritative |

Initial fields and TRAINING/NUTRITION branches follow TP7, with finite positive decimal strings for height/weight, bounded descriptive text and distinct weekday integers. Age accepts finite integral JSON numeric representations and normalizes them before the18+ guard:17.0/17e0 invokes the same eligibility-loss closure as17; bool/nonintegral/negative/out-of-range ages fail validation. No DOB/official verification, blood type or broad medical questionnaire. Optional general fields remain optional. All private bodies are AEAD JSONB; immutable audit/receipts contain no plaintext assessment copies.

New requests check current availability, both offered revisions, capacity and one-open triple; stale terms409, full/duplicate409, invalid schema/consent400, underage403 preserving the Phase1 account/session. Unavailable/private references return404. A committed same-key retry reauthorizes its owned resource and returns its current projection even if the package was deactivated/edited; it never creates another request, changes its snapshot, restores a grant or reopens it. Changed-body key misuse409. Key-file IO stays outside the gate; missing keys deny new sharing but do not deny authorized commercial replay.

Actual routes `/athlete/engagements/new?coach_id=...&package_id=...`, `/athlete/engagements`, `/coach/engagements` and role-specific detail pages use the existing authentication provider/navigation. Private form state is memory-only and scoped to account/Coach/package; changes require fresh consent. Retry preserves the draft and command key; refreshing offered terms clears consent. Current shared-origin mobile/TRAINING/NUTRITION flows are verified in [P2-008 evidence](../verification/p2-008/README.md). Response/withdrawal/invoice actions arrive in P2-009; no checkout, sensitive editing, file or delivery action is fabricated here.


## P2-009 response, frozen invoice and unpaid closure (reviewed increment)

| Method and route | Actual behavior |
| --- | --- |
| POST `/api/v1/engagements/{id}/accept/` | Associated Coach; `{expected_revision}`. Current initial consent/eligibility, response deadline and shared capacity checked under gate. One ACCEPTED transition, reserved slot, immutable invoice and48h payment deadline; repeated same-key command returns current owned projection |
| POST `/api/v1/engagements/{id}/reject/` | Associated Coach, REQUESTED before cutoff; `{expected_revision,reason_code:USER_REASON,reason_text?}`. REJECTED/COACH_REJECTION, revoke initial sharing, preserve commercial history |
| POST `/api/v1/engagements/{id}/withdraw/` | Owning Athlete, REQUESTED before cutoff; `{expected_revision}`. CANCELLED/ATHLETE_WITHDRAWAL; no charge or reserved slot |
| POST `/api/v1/engagements/{id}/cancel/` | Either associated party, ACCEPTED before cutoff; required USER_REASON and optional encrypted reason. CANCELLED/PARTY_CANCELLATION; reserved slot released and initial sharing revoked. ACTIVE cancellation/refund extension remains P2-012 |
| GET `/api/v1/engagements/{id}/invoice/` | Associated parties only; missing/unrelated404; frozen amount_irr/amount_toman decimal strings, IRR currency and actual invoice-only financial summary |
| GET `/api/v1/engagements/{id}/financial-summary/` | Associated parties only; null before an invoice, UNPAID/zero held/refund values after issuance. No charge/provider/ledger exists in this increment |

All mutators require the existing current public session, applicable CSRF and UUID Idempotency-Key. Wrong actor role403, unrelated404, invalid body400, stale revision/invalid transition/expired409. Commercial replay reauthorizes; no duplicate invoice/slot/closure or reactivation. Optional reason text uses the existing AEAD helper with PRIVATE_REASON context, never immutable audit text. USER_REASON is the explicit non-medical reason category; the optional encrypted text is not publicly returned.

PostgreSQL clock_timestamp after lock waits determines eligibility; equality means expired. Current read projections/access deny immediately at effective expiry even before the worker runs. The worker and rejected-command recovery materialize cutoff-based RESPONSE_EXPIRED/PAYMENT_EXPIRED under the gate, revoke grants and release any slot once. A rejected transaction cannot roll back the separately committed expiry. Capacity GET excludes effectively expired reservations; capacity reduction materializes due unpaid reservations before validating its stored counter. Database transition guards reject late state writes, and a deferred matching-invoice constraint requires acceptance and invoice to commit together.

Existing role-specific detail pages now show real accept/reject/withdraw/unpaid-cancel actions, reason feedback, deadline and frozen invoice. Pending/error/retry uses the existing auth generation guard and preserves the mutation key on uncertain transport failure; private display is cleared and reloaded after a successful transition. No payment/delivery placeholder is introduced. [Current P2-009 evidence](../verification/p2-009/README.md) distinguishes executed verification from pending review/final acceptance.

## P2-010 financial foundation (no new public mutation endpoint)

Existing associated-party invoice/detail/financial-summary GETs now derive amounts and status from actual verified events, immutable postings and attempts. Decimal-string IRR amounts preserve exact integer precision. Any CREATED/PENDING attempt produces PENDING_VERIFICATION even when older confirmed captures exist; historical confirmed-charge count, held, refund-due and actually returned amounts remain separate. A refund is CONFIRMED only after the actual Mock refund fact and matching returned-money posting exist. No field in browser/Admin input marks an invoice paid.

Internal adapter operations are `start_charge`, `get_charge`, `start_refund`, `get_refund`; getters accept exactly one provider transaction UUID or stable merchant key. Same-key calls preserve the actual provider identity and reject rebinding. PENDING is a synthetic delayed provider outcome, not an extended payment window. Internal system reconciliation verifies invoice, attempt merchant identity, actual amount/IRR/status and provider timestamp before recording facts. These functions are not public CRUD APIs. No card collection, real gateway, commission, payout or program-delivery action is introduced.

The current foundation can record actual held/refundable/returned synthetic money and denies unfunded activation at SQL. Public attempt/outcome/verification and activation journeys are013, durable refund obligations/retries011 and funded cancellation012. [P2-010 evidence](../verification/p2-010/README.md) records the actual component/role/schema verification and completed independent review; operational backup/restore acceptance remains021/022/023.

## P2-011 refund operations (no new HTTP mutation)

Refundable capture/reclassification now records one full durable obligation and finite work item in the same transaction. Existing authorized financial-summary GETs continue to derive refund due/returned amounts from actual immutable money; a pending/failed worker does not claim success. No generic debt CRUD, public callback, discretionary refund, editable ledger or Administrator medical path is exposed. P2-012/013/014 integrate these internal operations with the funded product journeys.

Operator execution uses the existing backend environment and `python manage.py run_phase2_work --once --max-items 50` (or the bounded polling worker). This scans debts missing work and retries due work; startup recovers interrupted RUNNING jobs under the singleton. Errors are safe bounded codes, not provider exception bodies. Work retry backoff remains2^attempt seconds capped256seconds in the existing implementation;10failed attempts produce BLOCKED work while the financial summary remains PENDING.

After diagnosing/recovering an outage, `python manage.py retry_phase2_refund --obligation-id <existing-UUID>` requeues only an existing BLOCKED obligation's work, resets its processing attempts and returns `{obligation_id,retry_scheduled}`. Invalid UUID or missing debt yields a safe command error; confirmed or non-blocked work returns false without new money. This operator command has no HTTP/Admin route and cannot select an amount, create a new debt, override a provider result or mark a refund confirmed. No additional credential, dependency or service is introduced. [Actual worker/SQL evidence](../verification/p2-011/README.md) includes an isolated fresh-process recovery.

## P2-012 funded closure and essential-consent withdrawal (reviewed completed increment)

POST `/api/v1/engagements/{id}/cancel/` now also accepts ACTIVE before contractual end, for either associated party with current session/CSRF and the existing reason/revision/key body. Closure, all current Coach assessment-grant revocation, capacity release, full held-to-due transfer and durable refund/work commit together. No provider IO is necessary for closing. A repeated same-key request returns the current authorized aggregate; a competing stale or terminal command cannot release another slot or create more debt. Effective ACTIVE end is UNFULFILLED with the contractual cutoff as closed_at, never successfully completed.

POST `/api/v1/engagements/{id}/assessment/INITIAL/withdraw-consent/` requires the Athlete owner, current session/CSRF, UUID Idempotency-Key and `{consent_id,expected_revision,acknowledge_closure:true}`. Here expected_revision is the INITIAL section's **shared_revision**, binding consent withdrawal to that version; commercial/Engagement terms remain unchanged. Unknown body fields or missing/false acknowledgment400, Coach403, unrelated engagement/consent404, stale shared revision409. Success200 returns `{engagement:EngagementDetail,consent_id,revoked:true}` without copying assessment values into the command receipt. Replays reauthorize ownership and never restore a grant. An already revoked matching grant has no additional financial/access effect. Content deletion is a distinct future route; owner retained content remains available under the30-day policy.

The existing RTL detail page displays active cancellation, a separate informed initial-consent prompt with an unchecked acknowledgment, real pending/confirmed refund feedback and authoritative end feedback. It clears/refetches private state on mutation, focus/BFCache and effective cutoffs; long active periods clamp the browser timer to its supported maximum. Signed files are not yet implemented;018 owns new-request authorization/revocation, and no direct storage URL is introduced. [Executed consent/browser and API evidence](../verification/p2-012/README.md) distinguishes verified SQL activation fixtures from the future public checkout013.

## P2-013 reviewed checkout increment

These routes use the existing shared-origin public-session authentication. Every POST requires applicable CSRF and a UUID Idempotency-Key. Only the owning eligible Athlete can use payment actions; Coach403, unrelated Athlete404, absent/revoked session401. No Administrator bypass, generic finance CRUD or unauthenticated callback is added.

| Method and route | Actual request and outcome |
| --- | --- |
| POST `/api/v1/engagements/{id}/payment-attempts/` | Strict empty object. Current ACCEPTED/eligible/consented, before exact48h cutoff.201 creates a stable merchant attempt without charging;202 returns the existing unresolved attempt. No client invoice/amount/currency/paid authority. |
| POST `/api/v1/payment-attempts/{attempt}/mock-outcome/` | Strict `{scenario:SUCCESS\|FAILURE\|CANCEL\|PENDING}` in guarded test/demo only. One durable initialization choice; backend initializes/queries the actual Mock adapter after commit.200 definitive result or202 pending; invalid/ineligible/rebound choice denied without new money. |
| GET `/api/v1/payment-attempts/{attempt}/` | Read-only owned durable state; never queries or advances provider status. Works for authorized commercial history after closure; does not restore assessment access. |
| POST `/api/v1/payment-attempts/{attempt}/verify/` | Strict empty object. Reconciles the same attempt, including a late actual confirmation after closure.200 definitive result or202 unresolved. Cannot create a new merchant attempt or reopen closed cooperation. |

Attempt response: `{id,state,awaiting_mock_action,invoice_id,mock_action_url,status_url,next_check_at,engagement,financial}`. CREATED/PENDING map to PENDING_VERIFICATION; FAILED/CANCELLED/CONFIRMED remain distinct. Owned Athlete detail adds `payment_attempt:{id,state,awaiting_mock_action}` for reload recovery; Coach gets null. URLs are same-origin application actions, never provider/storage credentials. Existing financial projections retain decimal-string integer IRR, exact labeled toman and separate held/due/actually returned amounts.

Replays reauthorize and project current state. Unknown initialization/response retains the merchant identity and chosen synthetic scenario; no second attempt while unresolved. Effective expiry still wins at equality. Actual eligible primary confirmation, full hold, ACTIVE start/end, audit and contractual-end work commit together. Closed/late/additional actual money is fully refundable without capacity reclamation. Definitive failure can retry only while eligible. A known closed attempt with no provider charge records an actual no-charge Mock cancellation rather than manufacturing success.

The real RTL detail integrates failure retry, pending reload/explicit verification, activation and cancellation/refund-pending. Retry key/scenario stays memory-only across uncertain transport; stale component responses do not restore obsolete financial state. Existing authentication/navigation/session code is reused. [P2-013 evidence](../verification/p2-013/README.md) distinguishes executed checks from pending cumulative acceptance. Historical SQL activation fixtures now use actual reconciliation activation; no fake delivery action is introduced.

## P2-014 reviewed history and live recovery increment

GET `/api/v1/engagements/{id}/refunds/` implements the proposed party-only refund history. GET `/api/v1/engagements/{id}/financial-history/` is the ticket's read-only ledger-history projection. Both use current existing public session, associated Athlete/Coach ownership, no medical/consent bypass, signed actor-and-engagement-scoped cursor, default20/max50 and existing safe400/401/403/404/405 semantics. A closed engagement preserves authorized commercial/financial history, never assessment access. Unknown query/body mutation attempts cannot select another invoice or edit money.

Both return `{items,next_cursor,server_now}`. Ledger entry is `{id,charge_reference,kind,amount_irr,currency:IRR,occurred_at}`; only actual immutable CAPTURE_HOLD/CAPTURE_REFUND_DUE/HOLD_TO_REFUND_DUE/REFUND_CONFIRMED postings appear. Refund entry is `{charge_reference,amount_irr,currency:IRR,status:PENDING|CONFIRMED,confirmed_at}`; RUNNING/uncertain debt stays PENDING, actual verified provider confirmation supplies confirmed_at. No original medical content, private reason, provider merchant key, credential, storage URL or mutable ledger operation is returned. GETs do not advance Mock status or initiate refunds.

The associated-party RTL detail lazily loads actual ledger and refund pages, distinguishes empty from unavailable/retry, labels exact toman and retains exact IRR for a genuinely observed amount not divisible by10. It does not round actual money. While visible and payment/refund remains pending, safe GETs back off5/10/20/30seconds; hidden/unmounted/session-stale work cannot restore old data. Polling reads the aggregate even when a pending debt is off-page. A first or later financial snapshot differing from the parent header triggers an actual aggregate refetch, never application of an old cached response. Executed integration verification and reviewed ticket closure are tracked in [P2-014 evidence](../verification/p2-014/README.md); no final phase acceptance is inferred.

Maintenance: `python manage.py retry_phase2_payment --attempt-id <existing-UUID>` OR `--provider-charge-id <existing-actual-CHARGE-UUID>` requeues matching existing BLOCKED verification only after diagnosis. The alternatives are mutually exclusive. It cannot create a new merchant attempt/charge, change amount/outcome, grant access, activate service or claim a refund completed. Actual provider query/accounting/refund occur through existing worker owners. No HTTP/Admin retry or discretionary finance endpoint is introduced.
## P2-004 storage foundation note

2026-12-02: approved SILO integration adds no production API route. The existing16KiB API-body contract remains, with a bounded multipart exception for the exact future017 upload path only on the opt-in tmpfs ASGI profile. Signed application tickets alone never authorize a file; current actor/session/ownership/state/consent/version/deletion checks remain necessary on every new request. The actual gateway in004 evidence is a test-only fixture;017/018 own the product routes. [Setup](../setup/phase-2-private-storage.md), [actual evidence](../verification/p2-004/README.md). Existing authentication, security and product API behavior below remains cumulative.

## P2-021 operator-only backup boundary

No public API route/Administrator operation is added. scripts/phase2-backups.py uses the explicit one-shot operator Compose profile and an internal stdout pipe for authenticated capture/current metadata; raw captured dump/object contents are never console/evidence. Each live protected API/file request retains the existing current authorization. The historical privacy export never authorizes a restored API; P2-022 separately owns fail-closed readiness/replay. [Runbook](../setup/phase-2-backup-operations.md), [actual verification/review](../verification/p2-021/README.md).

## P2-022 restored API readiness

No recovery/medical-bypass Administrator endpoint is added. Before verified new-target restoration, all API requests on that explicitly restored instance return503 RESTORE_NOT_READY. An absent/invalid/foreign checkpoint/instance readiness proof cannot grant access. Normal profiles have no restore flag and retain existing behavior. After readiness the same current session/role/ownership/state/consent/version/retention checks apply. Original secrets needed by durable receipts are preserved; old sessions/JWTs/filecontexts cannot authorize the clone. [Operational API proof and private-storage scope](../verification/p2-022/README.md), [operator recovery contract](../setup/phase-2-restore-operations.md). No real payment/payout/program-delivery capability is introduced.

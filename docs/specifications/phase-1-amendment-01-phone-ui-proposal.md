# CP1-01 v0.1 — Phone demo authentication and professional Persian UI

**Status:** APPROVED for implementation by the owner on2026-11-23, subject to the binding approval addendum below. CP1-01v0.1 proposal text is retained as provenance; approval contractv1.0 supersedes any conflicting proposal detail. This is a new scope amendment, not a defect correction. Baseline0.2and historical evidence are preserved by external checkpoint; affected normative requirements/checklist are revision0.3, with all44stable pairs retained.

## Binding approval addendum — CP1-01 v1.0

Owner explicitly authorizes implementation, documentation/ticket updates, isolated tests/reviews and regenerated evidence without routine approval. Preserve Next.js/React/TypeScript/CSS Modules/Vazirmatn, Admin authentication, D18/Q27-A and all ownership/session protections. Stop at final018human report review;019requires that result. No Git/deployment or destructive data operation is authorized.

**Stricter disclosure rule:** Only explicitly allowlisted synthetic numbers receive a visible real challenge code in the dedicated local demo. For any other syntactically valid number, return the generic acceptance/decoy envelope **without a disclosed code**, irrespective of account existence; it cannot create/authenticate a demo identity. For allowlisted synthetic numbers, code-field behavior remains account-state-independent, including decoys. This overrides the earlier broad statement about returning a code for every valid input. Allowlist membership is demo configuration, never proof of real account eligibility.

**Legacy cutover gate:** Aggregate read-only inventory and provenance verification precede any existing-environment cutover. Confirmed synthetic legacy demo accounts may retain data/current sessions under existing lifetime rules with phone-only new login. Any real/non-synthetic/unconfirmed account that would lose authentication blocks that environment's cutover pending a separate owner decision. Never infer consent to cut off real users from the earlier proposal. New isolated phone-demo environments may be prepared without modifying legacy stacks.

No phone/UI behavior is verified merely by this approval. Execute fresh migration/security/browser evidence and keep old email results historically qualified. Current implementation plan uses P1-020through023 for the approved amendment, followed by renewed018and019.

**Review summary:** Keep the stack and security/session/Admin design. Expand identity/challenge schema without converting existing email accounts; add a separate, restricted phone-demo proof that never asserts phone ownership. Redesign the six requested public screens as coherent integrated flows. The key approval consequence is that preserved email-only accounts retain current valid sessions but will have no new sign-in through the proposed phone-only UI.18acceptance sets need wording amendments; the other26need relevant regression or renewed delivery evidence. No new behavior is implemented.

## Problem and intended outcome

The owner requests a cohesive professional Phase1 interface and phone-based public registration/login with a real backend-generated OTP displayed beneath the relevant form in a deliberately restricted university demo. Browser disclosure demonstrates challenge handling; it **does not demonstrate possession or ownership of a phone/SIM**. Administrator email/password/TOTP/recovery authentication remains independent.

Current inspected state: P1-001/002 owner-accepted and003–017 complete under the previous scopes.018has an email-candidate HTML/PDF with automated/AI checks, but no recorded human review;019has not started. Neither can be completed from that old evidence after this amendment. The external018 checkpoint is recorded in `../verification/p1-018/external-checkpoint.json`. No application change, migration, data inspection of real users, or application test was performed for this assessment.

## Proposed minimal contract

### Public identity and number input

- Accept exactly national `09` followed by9digits, or international `+989` followed by9digits. Trim outer whitespace and normalize Persian/Arabic decimal digits to ASCII in both layers. Reject internal whitespace, separators, bidi/control characters, extensions, landlines, other countries and `0098` under this initial bounded policy. Store only canonical `+989…` (13ASCII characters). National/international/script variants must share uniqueness, locks and rate counters.
- This is a format policy, not a carrier-allocation, reachability or ownership check. Do not claim every syntactically accepted9-prefix is assigned to mobile service. The [Iran numbering plan published by ITU](https://www.itu.int/dms_pub/itu-t/oth/02/02/T02020000660035PDFE.pdf) identifies+98, national prefix0 and10-digit mobile national significant numbers; more restrictive allocated-prefix validation is outside this minimal proposal.
- New public accounts require a unique canonical phone and no fabricated email. Email remains the Administrator login identifier and preserved legacy-account information. Do not change `USERNAME_FIELD` globally to phone or alter Admin natural-key/password/MFA semantics.
- Record a public identity kind distinguishing legacy email from phone demo, and an explicit demo-OTP completion timestamp. **Do not populate `phone_verified_at` from demo verification** or reuse `email_verified_at` as phone proof. Profile/API/UI say «نمایشی؛ مالکیت شماره تأیید نشده است». Phone and proof/source markers are read-only to the public API. Coach credential status remains separate and unverified by default.

### OTP, sessions and API

- Keep existing request routes, and D18 verification POSTs under `/api/v1/auth/session/`. Request payload changes from `email` to `phone`; registration retains the original Athlete/Coach role. Reject mixed/unexpected identity fields. Verification still accepts the opaque challenge ID and entered code; it cannot accept a replacement phone/role or choose the demo policy.
- Keep real CSPRNG8-digit codes,300second expiry, single use,5wrong attempts,60second resend cooldown,5/15min and20/day per canonical identifier/purpose,20/15min and100/day per trusted IP, and shared30/15min verification IP limit. Keep fail-closed dependency errors and existing trusted-proxy rules. New namespace is tied to identity/channel; do not clear old counters as a migration shortcut.
- Extend challenge context/digest/serialization/locking to bind channel, canonical phone, purpose, original role, subject and demo scope. Never send a phone challenge to SMTP. Preserve old email challenge/outbox rows and ciphertext; new public phone routes reject old-channel challenges. No arbitrary challenge-code lookup endpoint or refresh endpoint returns an OTP.
- Only the explicitly enabled local demo request response may include transient `demo_otp`, alongside the existing generic202envelope/challenge/expiry. It is the actual code for that newly generated challenge. Give all syntactically valid account states the same response-field structure, including decoy challenges for missing/inactive/forbidden/out-of-fixture subjects; disclosure must not reveal eligibility. A decoy's matching code never authenticates or creates an account.
- Render the code only beneath that form, with a persistent Persian demo warning. Keep it only in component/request memory; clear on expiry, resend replacement, navigation and verification success. Do not auto-submit it or treat its visibility as verification success. Use no local/session storage, analytics, URL parameter, console logging or ordinary exception capture for the code.
- Preserve atomic challenge consumption + User + matching profile + session creation; PostgreSQL uniqueness must resolve concurrent number variants without orphans. Preserve current-session replacement, old access/refresh rejection, independent-session isolation, failed-OTP preservation, CSRF, cookie Path/attributes, Q27-A, reload/logout and cross-tab/stale-response protections. Existing account UUIDs and JWT subject/session IDs do not change.
- Adapt own-account/profile/dashboard response types to nullable legacy email, canonical phone and explicit proof/source. Do not add phone/email editing, account linking, recovery bypasses, permissions or later-phase fields.

### Demo security boundary

1. Default disclosure off. Require an explicit server flag **and** a dedicated local-phone-demo profile/database identity **and** a private, explicit synthetic-number allowlist. Generic `FCP_ENVIRONMENT=demo`, DEBUG, a frontend env var, request Host or a query parameter is insufficient.
2. Provision a new isolated phone-demo database/volume and fixture identities after approval; leave existing development/demo/professor volumes intact. Loopback-only gateway binding, local Host/Origin checks, existing trusted-proxy/CSRF policy, no direct published backend/database ports and no tunnel/public deployment. Do not mistake the internal Caddy peer IP for the original browser IP. Host/root control remains a trust boundary.
3. Numbers outside the fixture allowlist cannot create/authenticate phone-demo accounts, even if they enter their decoy code. Do not copy real user data into this profile. No assumption that a valid-looking example range is unassigned or safe to contact; no SMS is sent.
4. Deployed/production settings and their Admin/operations/migration/worker wrappers must reject any disclosure-enabled configuration at startup, even with several flags set. Public request handlers must not include a demo code outside the dedicated mode. PostgreSQL-authoritative eligibility must reject phone-demo identities in deployed mode, including copied database rows, otherwise-valid JWTs and refresh credentials.
5. Without a real SMS adapter, deployed phone registration/login is unavailable and fails closed with a common service-unavailable response; do not simulate delivery or claim verified ownership. Existing protected/Admin services need not become unavailable. A future SMS provider and trusted promotion of demo identities require separate reviewed work; do not implement them here.
6. Never persist plaintext OTPs in evidence, traces, screenshots, videos, HARs, logs, reports or demo manifests. Current encrypted temporary storage may be retained only where genuinely needed; no new plaintext code table/cache. Prefer response-only ephemeral disclosure, retaining the existing digest for verification. Browser suites disable tracing/video/body dumps; clear/hide the code before approved screenshots, label intentional redaction if masking is required. Retain assertions/counts rather than secret-bearing response bodies, including on failure.

## Safe schema/migration proposal — explicit approval needed

The current User has non-null unique `email`, `user_public_email_verified`, public unusable-password and category/flag constraints. The manager, service eligibility, serializer and Admin natural-key lookup assume an email. `OTPChallenge` has non-null `email`, email/purpose indexes and encrypted mail outbox fields. Simply renaming email would corrupt meaning.

Recommended non-destructive **expand migration with targeted constraint amendments** (not a claim that every change is purely additive):

1. Add nullable canonical phone, public identity kind and demo completion/proof metadata. Backfill only new identity-kind metadata for existing public rows as legacy email; preserve all existing columns/values, UUIDs, profiles, roles, verification times, credentials and sessions. Administrator rows keep their email login and no public phone identity.
2. Permit NULL email for newly created phone-only users, retaining normalized unique non-null emails and requiring a valid non-null email for every Administrator/legacy-email identity. Use SQL NULL, never empty-string/fake email placeholders. Add PostgreSQL unique canonical phone (multiple NULL legacy rows allowed), format CHECK and explicit kind/contact/proof/category consistency constraints. Replace only the old public-email prerequisite with the explicit legacy-email OR demo-phone invariant; preserve password/category/flags/name checks.
3. Expand OTPChallenge with channel/nullable canonical phone, retain historical email columns/outbox rows and channel-label them email. Add channel/contact context checks/indexes; change service/digest consumers together. No rewriting historical HMACs, ciphertext or pending subjects. Old email challenges remain historical and cannot establish sessions through the phone flow.
4. Rehearse fresh and populated **isolated synthetic** databases: snapshot row/relationship/constraint identities before and after, prove preservation, duplicate-number rejection/concurrency, correct NULL behavior and Administrator authentication. Stop on unexpected shape/data violations; do not auto-clean rows. Before any approved existing-environment migration, take a protected backup and verify the migration target. No migration runs in this proposal.
5. Forward preservation is the rollback plan: keep old data/archives and roll forward to fix issues. After new phone rows exist, an automatic down-migration that removes columns or reenforces email-only constraints would lose data/fail; it is not authorized. Reverting to an old binary also needs compatibility review.

**Legacy access decision for review:** retain existing valid legacy-email sessions until their normal expiry/revocation under their original rules. The redesigned public entry points become phone-only; existing email-only accounts are not assigned a guessed phone, merged, deleted or automatically re-enrolled. Consequently, after their sessions expire they cannot sign in through the new UI. Recommend preserving them for historical/demo-data integrity, with no new legacy fallback UI or account-linking feature. If continued email sign-in is required, the owner must approve that compatibility scope before cutover. This access consequence is not silently waived by preservation of database rows.

## Professional interface direction

Keep Next.js App Router, React, CSS Modules, local Vazirmatn and existing auth state/services. No new UI framework/library is necessary. Build a coherent small set of layout/typography/spacing/color/surface/form/navigation patterns rather than independent page skins: deep ink/teal, restrained lime accent, neutral surfaces, clear headings, useful whitespace and role-aware navigation. Final palette is subject to contrast checks, not invented compliance claims.

- Registration/login: responsive branded entry layout, clear two-stage phone/code flow, role choice, loading/cooldown/error feedback and prominently bounded demo disclosure. LTR phone/code islands within Persian RTL; input labels, error association, focus progression and live status.
- Completion: focused onboarding with current persisted account identity and one editable name field; no invented extra steps/progress. Profile editing: clear read-only identity/proof and Coach status, meaningful save/loading/error states and return navigation.
- Athlete/Coach dashboards: cohesive responsive account shell, genuine greeting/name/role/status, profile and logout actions. Different role heading/status, shared design language; no fake workout charts, payments, chat, plans, coach browsing, engagement counts or disabled controls implying implemented later-phase features.
- Verify360/768/1440widths, readable200%zoom, keyboard-only operation, visible focus, semantic headings/labels, reduced motion and no color-only errors. Proposed measurable text contrast:4.5:1 ordinary text,3:1 large text per [W3C guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html); this is a bounded test target, not a claim of comprehensive WCAG certification. Consistent validation/loading/empty states use real backend outcomes.

## Actual impact inventory

| Area | Inspected files / required work after approval |
| --- | --- |
| Identity/schema | `backend/apps/accounts/models.py`, `services.py`, `validation.py`; new migrations after0004; manager/clean/eligibility/contact invariants. Check shared model string/display assumptions and `backend/apps/admin_security/admin_site.py` read-only listing with nullable public email; keep Admin email authentication/backend and security epochs intact. |
| OTP/API | `backend/apps/public_auth/{models,otp,verification,serializers,api,schema,delivery}.py`; new migrations after0002. Preserve session primitives in `sessions.py`/`authentication.py`, update eligibility dependencies and verify regressions. `backend/config/urls.py` keeps existing D18 paths. |
| Runtime/security | `backend/config/settings/{base,local,production,administration,operations,migration}.py`, shared secret/exception/cache/proxy handling, `scripts/prepare-local.mjs`, Compose/Caddy overlays and private synthetic fixtures; add a dedicated guarded mode without changing Admin authentication. |
| Frontend | `frontend/src/features/auth/{OTPRequestForm,OTPVerification,AccountDetails,RestrictedAccount,NameForm,LogoutControl,AuthProvider,publicSession,otpRequests}` plus CSS Modules/global styles; register/sign-in/completion/profile/athlete-dashboard/coach-dashboard routes and consistent home navigation. |
| Tests | Accounts validation/schema tests; public-auth request/verification/limiter/delivery/session tests; host configuration safety; Vitest number/Unicode/type tests; browser helpers and all public registration/login/profile/restoration/logout/coordination/demo suites; Admin regressions. Old inbox helpers are not phone proof. |
| Delivery | SRS/spec/checklist/technical plan, D18 cross-reference/new decision records, Use Case/Activity/physical ERD/migrations/API/OpenAPI, setup/demo fixtures/guides, actual screenshot capture and report renderer/HTML/PDF/input hashes,019manifest/release identity. Keep original evidence immutable and version-qualified. |

## All44 acceptance-set impacts (stable mappings retained)

`Amend` means normative wording needs revision0.3 review; `Regress` preserves the rule but requires current candidate evidence; `Regenerate` requires updated delivery artifacts/evidence. No phone/UI test below has executed.

| Acceptance | Requirement | Proposed treatment |
| --- | --- | --- |
| P1-AC-01 | P1-FR-01 | Regress shared identity/category/flags and new identity-kind constraints; no dual roles. |
| P1-AC-02 | P1-FR-02 | Amend public phone normalization/rejection; retain Admin/legacy email normalization. |
| P1-AC-03 | P1-FR-03 | Amend canonical phone database uniqueness/concurrency; preserve non-null email uniqueness. |
| P1-AC-04 | P1-FR-04 | Amend pending context to phone/channel/demo scope; no premature User. |
| P1-AC-05 | P1-FR-05 | Amend atomic phone-demo creation; challenge completion is not phone ownership. |
| P1-AC-06 | P1-FR-06 | Amend existing-phone protection; preserve legacy/Admin identities without linking. |
| P1-AC-07 | P1-FR-07 | Amend narrow demo disclosure exception; retain expiry/limits/consumption/decoys. |
| P1-AC-08 | P1-FR-08 | Amend valid-phone state matrix/generic response/code-field parity and limits. |
| P1-AC-09 | P1-FR-09 | Amend email-only delivery to local visible real OTP, no SMS ownership claim; production fail-closed. |
| P1-AC-10 | P1-FR-10 | Amend existing eligible phone-demo login, preserve role/profile/completion; legacy access policy explicit. |
| P1-AC-11 | P1-FR-11 | Regress memory-only JWT; include transient OTP non-persistence checks. |
| P1-AC-12 | P1-FR-12 | Regress cookie-only restoration and absolute expiry for phone account. |
| P1-AC-13 | P1-FR-13 | Regress authoritative session/owner checks and deployed rejection of demo identity. |
| P1-AC-14 | P1-FR-14 | Regress immediate revocation, independent sessions, CSRF and no resurrection. |
| P1-AC-15 | P1-FR-15 | Regress actual redesigned completion and backend restrictions. |
| P1-AC-16 | P1-FR-16 | Amend profile fields:phone/proof source, nullable legacy email; no fake verification badge. |
| P1-AC-17 | P1-FR-17 | Regress persisted name-only edit through redesigned form. |
| P1-AC-18 | P1-FR-18 | Regress Unicode/ZWNJ/code-point validation and accessible feedback. |
| P1-AC-19 | P1-FR-19 | Regress both redesigned dashboards with real data and backend role gates. |
| P1-AC-20 | P1-FR-20 | Regress Coach credential status independent of demo OTP. |
| P1-AC-21 | P1-FR-21 | Regress controlled Admin provisioning after shared User migration; email/password rules unchanged. |
| P1-AC-22 | P1-FR-22 | Regress Admin password/session/MFA/CSRF; no phone-based Admin login. |
| P1-AC-23 | P1-FR-23 | Regress unchanged protected TOTP enrollment/replay/session gate. |
| P1-AC-24 | P1-FR-24 | Regress unchanged password-plus-single-use recovery-code authentication. |
| P1-AC-25 | P1-FR-25 | Regress unchanged operator resets, epochs and session invalidation. |
| P1-AC-26 | P1-FR-26 | Regress secret-free audits and protected records. |
| P1-AC-27 | P1-FR-27 | Amend mailbox-loss guidance to explicit phone/demo/legacy limitations; no number reassignment/recovery feature. |
| P1-AC-28 | P1-FR-28 | Amend email-specific public/Admin examples to phone/public vs email/Admin separation. |
| P1-AC-29 | P1-FR-29 | Amend read-only fields to include phone/proof/kind; retain role/ownership/completion protections. |
| P1-AC-30 | P1-FR-30 | Amend eligibility for demo identity/mode; retain revoked/inactive/storage failure denial. |
| P1-AC-31 | P1-NFR-01 | Regress real modular full-stack flow; architecture unchanged. |
| P1-AC-32 | P1-NFR-02 | Regress shared origin, forwarded-header and no-cache boundaries. |
| P1-AC-33 | P1-NFR-03 | Amend polished coherent responsive RTL/accessibility/phone states with actual visual checks. |
| P1-AC-34 | P1-NFR-04 | Regress CSRF/cookie security/HTTPS and disclosure mode rejection. |
| P1-AC-35 | P1-NFR-05 | Regress isolated PostgreSQL constraints/concurrency; no real-data test target. |
| P1-AC-36 | P1-NFR-06 | Regress fresh/populated expand migration and regenerate actual ERD; EXT-01 unresolved. |
| P1-AC-37 | P1-NFR-07 | Amend permitted transient disclosure vs forbidden evidence/log/storage exposure; synthetic/deployed isolation. |
| P1-AC-38 | P1-NFR-08 | Amend dedicated phone-demo startup/configuration; inbox not a phone-flow prerequisite. |
| P1-AC-39 | P1-DEL-01 | Regenerate request/response/proof/disabled-production OpenAPI and actual call evidence. |
| P1-AC-40 | P1-DEL-02 | Regenerate SRS/diagrams/schema/decision docs with old/new distinction. |
| P1-AC-41 | P1-DEL-03 | Regenerate executed amended tests; old email passes are historical, not phone evidence. |
| P1-AC-42 | P1-DEL-04 | Amend professor demo from inbox receipt to visible local OTP and explicit limitation. |
| P1-AC-43 | P1-DEL-05 | Regenerate secret-safe real redesigned screenshots, offline report and print PDF; new human check. |
| P1-AC-44 | P1-DEL-06 | Regenerate full44reconciliation/eight deliverables/manifest/checkpoint; no academic/Git acceptance inference. |

## Proposed implementation order and review gates

Use the already approved observable seams: pure normalization/Unicode, real API/security, isolated PostgreSQL migration/concurrency, shared-origin browser, unchanged operator/Admin integration, configuration/delivery inspection. Add no private-internal mock seam. These are proposed amendment work packages, **not published new tickets**; review the sequence with the proposal before assigning further permanent ticket IDs.

1. **Identity expansion and compatibility rehearsal** — blocked by proposal/legacy-policy approval. Additive fields/targeted constraints + actual populated/fresh PG preservation checks; keep the current application running while introducing the schema. No authentication cutover yet.
2. **Integrated redesigned phone registration** — blocked by1. Implement guarded local-demo disclosure and a cohesive accessible registration/completion/dashboard path for both roles, real transaction/session behavior and end-to-end/security tests. Establish shared visual primitives within this visible slice.
3. **Integrated redesigned returning login and profile** — blocked by2. Complete sign-in/profile/navigation/loading/errors, D18 replacement, restoration/logout/cross-tab/late-response regression; exact legacy cutover approved in1. No production demo fallback.
4. **Cumulative verification and renewed delivery** — blocked by2/3. Run relevant backend/PostgreSQL/frontend/build/security/Admin/browser suites, independent Standards/Spec review and corrections; update docs/ERD/OpenAPI/demo/safe captures, regenerate018HTML/PDF/offline/print and obtain its real human check; then019all44manifest/checkpoint reconciliation.

Review decisions: approve or revise (a) format/digit policy, (b) isolated allowlisted demo-only authentication and deployed unavailability until SMS exists, (c) legacy-email preservation with no new login after existing sessions expire, (d) expand/constraint migration and work-package order. These are concrete unresolved implementation-policy choices, not a new requirements interview. No credentials/provider are needed to build the local demo after approval; real SMS is an external dependency only for future real ownership verification.

## Risks and unchanged boundaries

Visible codes permit anyone with access to the controlled demo to use its fixture identities: intentional simulated ownership, not real secure phone verification. Wrong environment/configuration or importing demo identities could otherwise cause takeover; fail-closed startup/request/eligibility tests are mandatory. Requiring email on new phone rows would force fabricated identities; globally switching Django's login field would jeopardize Admin. Automatic linking would risk identity loss/takeover. Dropping historical columns/rows is unnecessary and unauthorized. Production phone authentication without delivery cannot be honestly accepted.

EXT-01/EXT-02 remain unresolved. No maps, coaching transactions, payments, chat, plans, analytics, medical data, SMS-provider integration, identity migration/linking, self-service number change, refresh rotation or reuse detection is introduced. No old test count is presented as evidence of these proposed changes. Stop for owner review before publishing the new breakdown, changing application code or executing migrations.

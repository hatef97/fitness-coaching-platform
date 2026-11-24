# Fitness Coaching Platform — Phase 1 Software Specification

> Approved local-demo usability amendment, 2026-11-24: [prospective v0.1.2](phase-1-patch-012-demo-phone-usability.md) supersedes the earlier sample-phone restriction only. Stable requirement IDs, production rejection and OTP/session safeguards remain. New amendment evidence is tracked separately from historical passes.

> Approved maintenance amendment v0.1.1 (2026-11-24): only guarded local demo request limits/retry feedback/operator tooling change; see [patch contract](phase-1-patch-011-demo-limits.md). Stable44requirement/acceptance IDs and all other security rules remain. Original v0.1.0 acceptance is historical; patch verification is separate and passed; see docs/verification/v0.1.1/README.md.

> **Delivery status2026-11-24 (normative requirements unchanged):** CP1-01technicalimplementation/reconciliation and ownerhuman018review are complete within their scopes; current acceptance is [42technicalpasses +2academicqualifications](../releases/phase-1-acceptance.json). Historical planning/pending notices below retain provenance and are superseded for implementation status. Q27-A/D18/all44IDs unchanged. EXT-01/02unresolved; no unqualifiedacademic/professoracceptance orPhase2.

> **CP1-01 APPROVED / contractv1.0,2026-11-23:** Owner authorizes the reviewed phone-demo/UI amendment subject to stricter synthetic-only disclosure and legacy cutover safeguards. [Approved addendum](phase-1-amendment-01-phone-ui-proposal.md#binding-approval-addendum--cp1-01-v10) supersedes earlier proposal notices and affected email-only/UI wording. Implementation/evidence are in progress, not acceptance.44stable pairs/D18/Q27-A/Admin security remain;018humanreview and019finalacceptance are pending.



**Status:** Revision0.3 approved for CP1-01 implementation on2026-11-23, subject to its synthetic-only demo, legacy cutover and final human/academic gates. Historical planning-only statements below do not revoke this authorization.  
**Specification revision:** 0.3 (CP1-01 approved amendment; previous0.2history retained), incorporating the approved specification-review refinements; initial draft prepared 2026-11-21.  
**Application release:** Original email candidate/evidence remains historical. Amended implementation and actual verification are tracked in the durable progress checkpoint; phone/UI acceptance and professor acceptance are not established by this specification.  
**CP1-01 authority:** The18revised normative rows and approved amendment addendum supersede affected email-only/UI wording and old interview/proposal annotations below. Unchanged requirements and all44IDs remain. Historical user stories/decision ledger describe their original context, not phone verification evidence.

**Scope:** Authentication, account management, basic profiles, protected dashboards, initial Django administration, and supporting infrastructure.  
**Companion document:** [Phase 1 acceptance checklist](phase-1-acceptance-checklist.md).

## Problem Statement

Athletes and Coaches need polished Persian RTL phone-based account entry, the correct private dashboard and owned basic profiles. The local university demo exercises a real expiring challenge with visible OTP for every syntactically valid Iranian mobile in that guarded environment; it does not establish phone ownership. Public users cannot access another person's profile, change category, obtain Administrator privileges or use a revoked session.

Administrators need controlled account provisioning and access to an initial administration interface protected by a password and a second factor. Losing a password or authenticator must not introduce an unaudited bypass.

The professor needs a runnable, integrated frontend and backend whose behavior can be inspected and reproduced. API-only work, frontend mockups, planned tests, and undocumented setup are insufficient Phase 1 deliverables.

## Solution

Deliver a cohesive Persian RTL Next.js frontend integrated with Django REST and PostgreSQL through one browser-facing origin. Public registration/login use canonical Iranian phone identities with strictly controlled local demo OTP and explicit non-ownership proof. Without an approved real SMS mechanism, production phone authentication remains unavailable. Django Admin retains dedicated email/password accounts, Django sessions and mandatory TOTP or an approved single-use emergency code.

The amended demonstration initiates phone registration, displays the real code only for a guarded local demo challenge, validates it on Django, atomically creates the account/matching profile/session, completes the name, enters the correct dashboard, edits the profile, restores after reload and logs out with immediate revocation. Separate Admin provisioning/MFA/recovery and unauthorized-access checks remain. Legacy identities/data/current sessions are preserved; real/unconfirmed affected users block an existing-environment cutover for separate compatibility review.

### Authority, approval status, and interpretation

- **Approved requirement:** Explicitly approved interview behavior or a requirement from the authoritative project rules and reference PDFs within Phase 1 scope. These requirements use the word **must** and have stable requirement IDs below.
- **Proposed technical design:** A design suggestion that has not been approved. It is labeled **Proposed** and must not be converted into a requirement or an implementation choice silently.
- **Planning decision:** A bounded implementation choice still to be resolved before the affected implementation and executable acceptance tests are finalized. No numerical defaults are implied.
- **External dependency:** An academic clarification requiring an authoritative answer. A draft can identify it without claiming compliance.

Explicit interview approvals refine the original rules' open-decision register for this specification. The original rules file has intentionally not been edited. The phases PDF takes precedence over the detailed specification for semester scope and schedule. Approved interview choices select the documented Python backend alternative and add administrator MFA and recovery security to Phase 1. They do not expand Phase 1 into coaching transactions.

### Vocabulary and actors

| Term | Meaning in this specification |
| --- | --- |
| Guest | An unauthenticated visitor; not a persistent User category. In Phase 1, may use the public account-access interfaces. Coach browsing is not included. |
| User | One shared custom Django identity with stable UUID and exactly one semester category. CP1-01 public identities use unique canonical phone and explicit demo proof; preserved legacy/Administrator identities retain normalized non-null unique email. No fabricated contacts or account linking. |
| Athlete / Coach | Mutually exclusive public account categories. Each has its required role-specific profile. A Coach account is not automatically a verified professional. |
| Administrator | A dedicated privileged account category with no Athlete or Coach business role. Public OTP authentication never authenticates it. |
| Authorized Deployment Operator | A person explicitly authorized to manage the deployment and perform controlled provisioning or recovery; this is operational authority, not an additional public account category. |
| Pending Registration | Expiring, server-controlled context containing canonical phone, purpose/channel, selected public role and guarded synthetic demo verification state. It is not a persistent User account or ownership proof. |
| Basic Profile | The authenticated owner's Phase 1 information: editable display name and the approved read-only account/status information. |
| Public Session | Server-tracked authentication state with a unique session identifier associated with public access JWTs and refresh capability. |
| Profile Complete | A valid display name has been persisted for the public account. It is separate from demo confirmation, genuine contact ownership verification and coach credential verification. |
| Professor | The academic reviewer who starts, inspects, demonstrates, and verifies the delivered release using its documentation and evidence. |

### Approved Phase 1 functional requirements

Source notation: **P** = phases PDF, **S** = detailed specification PDF, **Q** = explicitly approved interview answer. Page numbers refer to the source PDFs. Full source links and the interview decision ledger appear in Further Notes. The acceptance IDs resolve to the companion checklist; they describe required evidence, not completed tests.

#### Identity, registration, and public authentication

| ID | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P1-FR-01 | Use one shared custom User model. Each User must be exactly Athlete, Coach, or Administrator. Public registration selects Athlete or Coach only, with the category enforced on the backend. Administrators must have neither public business role. Keep category and Django staff/superuser flags consistent; flags alone must not establish an authorized Administrator identity. Do not implement dual-role accounts or unrestricted role switching. | Q4, Q6, Q18 | P1-AC-01 |
| P1-FR-02 | Normalize public Iranian mobile numbers from national09 plus9digits or international+989 plus9digits to one ASCII E.164 value. Normalize Persian/Arabic decimal digits, trim outer spaces, reject internal whitespace/separators/control/bidi characters and unsupported formats. Preserve Administrator/legacy email normalization and non-null uniqueness. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-02 |
| P1-FR-03 | Enforce canonical phone uniqueness in PostgreSQL for phone-registered public identities, including concurrent creation and equivalent input variants. Preserve existing UUIDs/emails/non-null email uniqueness; legacy/Admin phone may be NULL. New phone accounts require no fabricated email. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-03 |
| P1-FR-04 | Public registration initiation creates only an expiring purpose/channel-bound pending phone challenge, never a persistent User. Bind the original Athlete/Coach category and synthetic demo scope; verification cannot replace the identity/category. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-04 |
| P1-FR-05 | Only successful consumption of a current eligible single-use phone OTP may atomically create a public User, matching role profile and session. Prevent duplicate identities/orphans under concurrency. Local demo completion is recorded separately and must never assert phone/SIM ownership or populate genuine phone/email verification timestamps. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-05 |
| P1-FR-06 | Registration for an existing phone must not overwrite/link/reassign its User/category/profile/security or silently sign it in. Preserve legacy email/Admin data without guessed phones, fake emails or merges. Login uses its separate purpose-bound flow. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-06 |
| P1-FR-07 | Generate/validate real unpredictable8digit public OTPs with300second expiry, single use,5wrong attempts and approved request/verification throttles. In the exact guarded local phone-demo, every syntactically valid Iranian mobile may receive transient demo disclosure; outside that environment no OTP value is disclosed. Invalid/expired/reused/ineligible attempts create no account/session and preserve any current valid session. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-07 |
| P1-FR-08 | For syntactically valid phones return common202status/envelope/generic wording across missing, existing, inactive and forbidden account states, with independent syntax errors. In the guarded demo, code-field behavior is account-state-independent for every valid input, including nonauthenticating decoys; invalid syntax remains rejected. Preserve rate controls and practical anti-enumeration checks. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-08 |
| P1-FR-09 | Use a dedicated explicitly enabled isolated local university phone demo accepting every valid Iranian mobile with trusted-proxy-safe loopback access. Display the actual newly generated challenge OTP beneath its form without paid SMS. This is demonstration, not phone ownership. Reject disclosure configuration in deployed/production mode; production phone authentication remains unavailable until an approved genuine SMS mechanism exists. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-09 |
| P1-FR-10 | Existing eligible phone-demo Athlete/Coach accounts sign in through a separate purpose-bound phone OTP flow, preserving category/profile/completion. Reject wrong/expired/reused/ineligible credentials and Admin identities. Existing confirmed synthetic legacy data/sessions remain, but new login is phone-only after approved cutover. Any real/unconfirmed account losing login blocks its environment cutover for owner decision. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-10 |
| P1-FR-11 | Issue short-lived public access JWTs associated with the corresponding unique server-side session. Keep access tokens only in browser application memory and send them as Bearer authorization headers to Django APIs. Never persist them in localStorage, sessionStorage, IndexedDB, or other persistent browser storage. | Q20, Q21 | P1-AC-11 |
| P1-FR-12 | Store public refresh tokens exclusively in appropriately secured HttpOnly cookies; never return them in JSON or expose them to frontend JavaScript. Restore authentication after page reload through a protected refresh operation. Invalid or expired refresh sessions must return the user to sign-in and must not reactivate revoked sessions. Lifetimes, token format/library, rotation, and concurrency semantics remain open; Q27 is not approved. | Q20, Q21 | P1-AC-12 |
| P1-FR-13 | Every authenticated public API request must validate JWT signature and standard claims, expiration, associated session existence and active status, and applicable User permissions and resource ownership. Fail closed if session validity cannot be reliably established. JWT validity alone does not authorize a request. | Q21 | P1-AC-13 |
| P1-FR-14 | Successful logout must atomically revoke the current public session, reject all subsequently validated access JWTs from that session, invalidate its entire refresh capability, clear the refresh cookie with matching attributes, clear frontend memory, and return the user to sign-in. Revoked sessions must never reactivate. Other independent sessions remain isolated. Logout must remain CSRF-protected. This does not promise cancellation of already-authorized in-flight work. | Q20, Q21 | P1-AC-14 |

#### Profiles, onboarding, and dashboards

| ID | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P1-FR-15 | After registration verification, redirect the authenticated public User to dedicated profile completion. Until a valid display name is persisted, restrict business access to reading their own basic account/profile information, updating their own display name, refreshing the session, and logout. Explicitly allow narrowly scoped authentication/security bootstrap operations strictly required for those permitted flows, such as CSRF token acquisition where necessary. Document the exceptions explicitly; they must not bypass authentication, category, ownership or completion controls, authorize normal dashboards, or expose protected business resources. Enforce the restriction on Django and preserve it across login, logout, and refresh. Normal role-specific dashboard access becomes available after successful completion. | Q7, Q12, Q14; approved specification review | P1-AC-15 |
| P1-FR-16 | Return only the authenticated owner basic persisted profile: display name, canonical phone where present, nullable preserved legacy email, role, explicit identity/proof source and demo-completion versus genuine ownership state. Never label demo OTP as verified phone ownership. Coach credential status appears only for Coaches and remains independent. No later-phase data. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-16 |
| P1-FR-17 | Allow authenticated public Users to update only their own display name through a real Django REST operation. Validate and persist it, return the resulting state, and retain it across reload and later login. Another User's identity or profile reference supplied by the client must not change the effective owner. | Q7, Q12 | P1-AC-17 |
| P1-FR-18 | Apply the same authoritative display-name validation during completion and later updates: accept Unicode/Persian/Latin/mixed text; trim outer whitespace; preserve normal internal spaces and ZWNJ; require 2–80 Unicode code points and at least one Unicode letter or digit; reject line breaks, control characters, explicit bidi formatting controls, and punctuation/whitespace/invisible-only names. Allow ordinary punctuation and duplicate names. Treat values as untrusted plain text, never raw HTML, and provide clear Persian validation feedback. Next.js counting must match Django. | Q15 | P1-AC-18 |
| P1-FR-19 | Provide protected, distinct Athlete and Coach dashboards using backend identity, category, permissions, completion state, and persisted account information. Direct route visits and crafted API requests must not cross category boundaries. Dashboards must not present nonexistent coaching features, fictional statistics, or mock account data as implemented behavior. | Q7, Q11, Q12, Q14 | P1-AC-19 |
| P1-FR-20 | New Coaches must not receive verified-coach status automatically. Credential-verification status is controlled by the backend and read-only in the public API. Do not implement credential submission, approval, or public coach visibility workflows in Phase 1. | Q7, Q12 | P1-AC-20 |

#### Initial administration, recovery, and authorization

| ID | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P1-FR-21 | Provision dedicated Administrators only through an authorized, controlled administrative process such as Django management commands. Public registration must not create or promote them. Validate account-category/permission consistency, enforce strong password validation and secure hashing, and provide a controlled initial MFA bootstrap. Operators must not pass passwords or secrets through command arguments, shell history, or logs. | Q4, Q18, Q25, Q26 | P1-AC-21 |
| P1-FR-22 | Use Django's built-in password authentication and session framework for the initial Django Admin interface. Require the correct Administrator category and appropriate Django permissions, not staff/superuser flags alone. Apply login rate limiting, secure deployed cookies/HTTPS, CSRF protection, and the mandatory second-factor gate before any privileged functionality. Public JWTs and public authentication sessions do not authorize administration. | Q4, Q18, Q25 | P1-AC-22 |
| P1-FR-23 | Require authenticator-app TOTP for Administrator MFA from Phase 1. Generate secrets securely, protect them at rest, allow secure controlled enrollment, and do not expose them after enrollment. Deny privileged access before enrollment and second-factor verification. Enforce rate limits, replay prevention, and appropriate MFA session controls. Use an established maintained implementation rather than implementing TOTP cryptography from scratch; dependency and parameters remain open. | Q25 | P1-AC-23 |
| P1-FR-24 | Provide securely generated, protected-at-rest, single-use Administrator emergency recovery codes. Present them only at their initial permitted presentation; never log or subsequently disclose them. Emergency authentication must require both a valid password and an unused valid recovery code. Reuse, invalid codes, and missing-password attempts must not grant privileged access. | Q25, Q26 | P1-AC-24 |
| P1-FR-25 | Restrict Administrator password/MFA resets to explicitly authorized deployment operators through controlled management commands or equivalent authenticated operations, after appropriate identity and authorization verification. Provide no public reset endpoints. Password reset must invalidate Administrator sessions. MFA reset must invalidate previous TOTP credentials, recovery codes, and sessions, and require controlled re-enrollment before privileged access. Recovery must never create a password-only bypass. | Q25, Q26 | P1-AC-25 |
| P1-FR-26 | Audit Administrator recovery actions with target account, authorized operator, action, timestamp, and outcome, without passwords, TOTP secrets, or recovery codes. Record sensitive administrative security actions in accordance with the reference's audit requirement. Secure the records and test authorized/unauthorized outcomes. A general audit dashboard is not part of Phase 1. | Q26; S pp. 2, 7 | P1-AC-26 |
| P1-FR-27 | Explain public phone-demo limitations in Persian: visible OTP does not verify possession; no alternative recovery, number/email reassignment, linking or self-service identity change is added. Preserve valid legacy sessions under original rules and document confirmed synthetic legacy re-login loss; require separate compatibility approval for real/unconfirmed affected users. Privacy/revocation duties remain. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-27 |
| P1-FR-28 | Keep public phone/demo authentication separate from Administrator email/password/TOTP/recovery in both directions. Public OTP cannot create/authenticate/promote an Administrator, and flags alone never confer Admin authority. Use separate synthetic public/Admin identities; no phone identity change to Admin authentication. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-28 |
| P1-FR-29 | Enforce role/owner/completion/read-only identity on Django independent of UI. Public payloads cannot change phone/email, identity/proof/demo timestamps, role, Coach verification, flags or permissions. Forged references must not mutate/expose other accounts. No public identity reassignment. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-29 |
| P1-FR-30 | Recheck current account eligibility/permissions and authoritative session state on authenticated operations. Phone-demo identities may authorize only in the dedicated approved local demo/test context; copied rows/JWT/refresh proofs cannot authorize deployed access. Preserve fail-closed storage/key errors, inactive/revoked denial and generic frontend behavior. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-30 |

### Approved non-functional and infrastructure requirements

| ID | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P1-NFR-01 | Use a Django/DRF Modular Monolith with separate Django apps and well-defined service boundaries. Django owns business rules, authoritative validation, authentication, authorization, and persistence. Next.js/React/TypeScript owns UI, navigation, forms, and presentation. All Phase 1 frontend journeys must use real backend APIs and persistence. Django Channels is the approved future real-time framework, not a Phase 1 chat requirement. | Q1, Q7, Q11; P pp. 1, 4 | P1-AC-31 |
| P1-NFR-02 | Use one reproducible browser-facing origin per development, demo, and deployed environment while Next.js and Django remain separate processes. Route frontend pages/assets, Django APIs, and Django Admin/assets correctly. Securely handle forwarded headers and prevent sensitive authenticated/session-response caching. Preserve an extension point for future Channels WebSocket routing without introducing real-time features now. | Q17 | P1-AC-32 |
| P1-NFR-03 | Deliver a coherent polished Persian RTL public interface using Next.js/React/TypeScript/CSS Modules/localVazirmatn: redesigned registration/login/OTP/completion/profile/Athlete/Coach dashboards, responsive navigation/cards/forms/loading/errors and genuine data. Verify360/768/1440widths,200%zoom, keyboard/focus/labels/status/reduced-motion and readable4.5:1ordinary/3:1large text contrast. No fabricated analytics or later-phase functionality. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-33 |
| P1-NFR-04 | Protect applicable state-changing cookie-authenticated operations, including refresh, logout, and administration, against CSRF. Use appropriate HttpOnly/Secure/SameSite attributes and cookie scope; require HTTPS in deployed environments. Shared origin does not replace CSRF. Configure applicable CORS, trusted proxy behavior, security headers, and cache prevention consistently. Exact environment settings must be settled and tested during planning. | Q4, Q17, Q20; S p. 7 | P1-AC-34 |
| P1-NFR-05 | Use PostgreSQL for development, professor demos, staging/production when applicable, and database-backed tests. Use isolated test databases that never modify other environment data; do not substitute SQLite for PostgreSQL-dependent behavior. Pure non-database unit tests remain database-independent. Prefer reproducible Docker-based local PostgreSQL. | Q16 | P1-AC-35 |
| P1-NFR-06 | Use version-controlled Django migrations only for structures needed by approved phase functionality, preserving integrity and compatibility. Maintain a physical ERD matching actual tables/fields/relationships/constraints and distinguish domain tables from framework tables. Count the custom User as a domain entity. Maintain a separate semester conceptual ERD with unimplemented entities labeled Planned and unresolved relationships explicit. Do not pad or merge tables to meet 12. Follow the detailed reference's UUID domain-identifier requirement without imposing it on Django framework tables. | Q5, Q8, Q22; S p. 5; P p. 3 | P1-AC-36 |
| P1-NFR-07 | Protect sensitive data/secrets with authoritative validation, safe database access, output escaping and restricted records. Permit only transient explicitly guarded synthetic-demo OTP display; never persist OTP/authentication material in ordinary logs/traces/videos/screenshots/reports/evidence/browser storage. Clearly separate demo completion from real ownership; use no production credentials/data. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-37 |
| P1-NFR-08 | Supply reproducible isolated PostgreSQL/Redis/shared-origin application setup plus a dedicated loopback-only synthetic phone-demo profile with explicit server disclosure configuration; sample manifests are test fixtures only. A local inbox may remain for historical email infrastructure but is not phone delivery or ownership evidence. Document configuration safely and fail closed outside approved demo contexts. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-38 |

### Mandatory Phase 1 delivery requirements

| ID | Required deliverable | Source | Acceptance |
| --- | --- | --- | --- |
| P1-DEL-01 | Updated API documentation with the required Swagger/OpenAPI presentation, real operations, request validation, authentication/CSRF behavior, response meanings, and failure conditions. Document commands and contracts against the actual release; do not invent routes or working commands in advance. | P p. 3; delivery contract | P1-AC-39 |
| P1-DEL-02 | SRS v1.0 after review, relevant Use Case and Activity diagrams, updated architecture decisions, physical and conceptual ERDs, database/migration documentation, and technical/academic setup and verification documentation. Clearly separate implemented, planned, and unresolved items. | P p. 3; Q7, Q8; delivery contract | P1-AC-40 |
| P1-DEL-03 | Actually execute appropriate unit, API/integration, PostgreSQL migration/constraint/concurrency, security, and browser E2E tests. Retain commands, environment/configuration, execution date, release/source identification, real outcomes and output references; distinguish manual verification, failures, skipped checks, and unexecuted work. | P p. 3; Q7, Q16, Q19–21, Q25–26; delivery contract | P1-AC-41 |
| P1-DEL-04 | Provide a reproducible integrated professor demonstration with synthetic phone accounts, actual guarded visible OTP, registration/login/completion/profile/dashboards/restoration/logout, separate unchanged secure Admin/MFA/recovery, safe setup/startup and explicit non-ownership/production-unavailable limitations. No paid SMS, shared production secrets or old email evidence as phone proof. | CP1-01v1.0 owner approval2026-11-23 | P1-AC-42 |
| P1-DEL-05 | Deliver a professional self-contained Persian RTL professor HTML report: phase scope/objectives, implemented requirements/features, frontend pages/backend modules, technical decisions, architecture/database changes, real screenshots, executed test results, security verification, run/evaluation steps, limitations, issues, and remaining work. Embed required assets; make it responsive, printable, and readable offline without a running app or CDN. Never fabricate evidence or expose secrets in screenshots. | Q7, Q23, Q24, Q26; delivery contract | P1-AC-43 |
| P1-DEL-06 | Preserve all eight deliverables of the four-phase cumulative delivery contract, including previous accepted functionality, requirement-to-evidence acceptance checklist, actual version/source identification and release checkpoint. A task is not a phase. Mark Phase 1 incomplete while requirements, evidence, demo, documentation, report, or acceptance gates are unmet. No automatic commit, tag, push, publication, or professor-acceptance claim is authorized. | Project rules; Q7, Q11, Q12 | P1-AC-44 |

## User Stories

These stories describe the approved Phase 1 behavior; requirement IDs and the acceptance checklist provide the enforceable detail.

1. As a Guest registering as an Athlete, I want to select the Athlete category, so that my account receives the correct profile and access.
2. As a Guest registering as a Coach, I want to select the Coach category, so that my account receives the correct profile without claiming verified-coach status.
3. As an applicant, I want capitalization and surrounding email whitespace handled consistently, so that they do not accidentally create another identity.
4. As an applicant, I want to verify my email before a User account is created, so that another person cannot reserve an account and role for my address merely by submitting a form.
5. As an applicant, I want my original role selection bound to verification, so that verification cannot create an unexpected account category.
6. As an applicant, I want repeated or simultaneous verification handled safely, so that only one consistent User/profile pair can exist.
7. As an existing User, I want registration attempts to leave my account unchanged, so that they cannot overwrite my profile or authenticate someone through the wrong flow.
8. As a public user, I want short-lived single-use verification codes, so that an expired or consumed code cannot authenticate another attempt.
9. As a public user, I want abuse controls on code requests and verification, so that attackers cannot freely brute-force my authentication.
10. As a public user, I want account-request responses that do not disclose account existence or category, so that my account information remains private.
11. As an applicant, I want clear email-format errors independent of account existence, so that I can correct invalid input safely.
12. As a Professor, I want email OTPs delivered to a local test inbox, so that I can demonstrate the real verification journey without paid services.
13. As an Athlete, I want email OTP sign-in from another device, so that I can access my existing account without a platform password.
14. As a Coach, I want email OTP sign-in to preserve my account and role, so that login does not alter my professional verification state.
15. As a newly registered public user, I want a dedicated profile-completion page, so that I understand what is required before entering my dashboard.
16. As an incomplete-profile user, I want access to my own profile and logout, so that I can complete onboarding or end the session safely.
17. As a returning incomplete-profile user, I want the same completion restriction after login or refresh, so that onboarding rules remain consistent.
18. As a public user, I want Persian, Latin, or mixed-language display names and ZWNJ support, so that my name is represented correctly.
19. As a public user, I want clear validation errors for invalid display names, so that I can correct them without losing account control.
20. As a public user, I want display names to be non-unique, so that another person's name does not prevent me using my own.
21. As an Athlete, I want to view and update only my own persisted basic profile, so that my account information remains private and accurate.
22. As a Coach, I want to see my backend-controlled verification status, so that the application does not imply that registration verifies credentials.
23. As an Athlete, I want a protected Athlete dashboard, so that my account has a functioning role-appropriate entry point.
24. As a Coach, I want a protected Coach dashboard, so that I can enter the correct interface without accessing another role's private functionality.
25. As a public user, I want session restoration after reload, so that I do not need a new OTP for every page reload while my session remains valid.
26. As a public user, I want tokens kept out of persistent browser storage, so that retaining a session does not require storing JavaScript-readable tokens on disk.
27. As a public user, I want logout to revoke the server session immediately, so that previously issued tokens cannot authorize subsequent requests from that session.
28. As a public user, I want independently authenticated sessions to remain isolated, so that ending one does not accidentally end another.
29. As a public user, I want revoked or unverifiable sessions rejected, so that a token cannot bypass server-side session controls.
30. As a public user without mailbox access, I want accurate guidance about Phase 1 recovery limits, so that I am not promised an unavailable recovery path.
31. As an Authorized Deployment Operator, I want controlled Administrator provisioning, so that public registration cannot create privileged identities.
32. As an Administrator, I want password authentication followed by a second factor, so that a password alone does not open privileged functionality.
33. As a newly provisioned Administrator, I want controlled TOTP enrollment before privileged access, so that setup cannot become an MFA bypass.
34. As an Administrator, I want invalid or replayed TOTP codes rejected, so that a captured code is not reusable.
35. As an Administrator, I want protected single-use emergency recovery codes, so that I have a controlled second-factor alternative when necessary.
36. As an Authorized Deployment Operator, I want audited password/MFA recovery with session invalidation, so that recovery does not preserve old access or create a password-only bypass.
37. As an Administrator, I want public OTP and administrative authentication kept separate, so that email-code access cannot confer my privileges.
38. As a Persian-speaking public user, I want responsive RTL pages with readable LTR identifiers, so that forms and account information work on my device.
39. As a Professor, I want every journey to use real frontend/backend integration, so that the demonstration proves working behavior rather than mocked screens.
40. As a maintainer, I want PostgreSQL-backed migration and concurrency tests isolated from other data, so that verification is representative and safe to repeat.
41. As a Professor, I want physical and conceptual ERDs to distinguish delivered and planned entities, so that I can judge the actual database honestly.
42. As a Professor, I want documented APIs, SRS, and relevant diagrams, so that I can understand the software engineering decisions and verify consistency.
43. As a Professor, I want executed test evidence tied to the release, so that passing claims can be reproduced.
44. As a Professor, I want a self-contained Persian RTL HTML report with real screenshots and run instructions, so that I can inspect the phase offline and evaluate the application separately.
45. As a project owner, I want academic ambiguities and unapproved technical choices labeled clearly, so that neither a draft nor implementation is mistaken for approved compliance.
46. As a project owner, I want an identified cumulative release and acceptance checklist, so that a completed task cannot be mistaken for a completed phase.

## Implementation Decisions

### Approved architecture and technology baseline

| Concern | Approved decision and boundary |
| --- | --- |
| Workflow | T3 Code, Codex, and AI Hero Skills; proceed through the agreed workflow. No Spec Kit or Claude Code. The requirements baseline is approved for technical planning and ticket preparation, but this document-update action does not generate tickets or authorize implementation. |
| Backend | Django and Django REST Framework; a Modular Monolith with separate Django apps and explicit service boundaries. Python/Django experience is the documented reason for selecting the permitted Python alternative. |
| Real time | Django Channels when real-time functionality is introduced. No Phase 1 chat, socket authorization implementation, or Socket.IO requirement. |
| Frontend | Next.js, React, TypeScript; real Django APIs for all Phase 1 functionality. No business-rule or permission authority delegated to frontend checks. |
| Administration | Initial Django Admin with dedicated password-authenticated, MFA-verified Administrator sessions. Final custom administration UI is undecided. |
| Database | PostgreSQL across database-using environments and isolated database-backed tests; version-controlled Django migrations. Exact database settings remain open. |
| Routing | One browser origin per environment, separate processes, secure routing of frontend, API, and administration traffic. Future socket routing is a planning concern only. |
| Public sessions | Memory-only access JWTs, HttpOnly refresh cookies, server-tracked session validity checked per request, immediate current-session revocation. Rotation is unapproved. |
| Localization | Persian RTL public UI from Phase 1; mixed-direction content and responsive layouts. Initial Django Admin locale remains open. |

### Required responsibility boundaries

These are logical responsibilities, not a finalized list of Django apps, deployment units, or new microservices. Their physical allocation is a planning decision.

| Responsibility | Backend obligations | Frontend or operator interaction |
| --- | --- | --- |
| Identity and account category | Canonical email, uniqueness, category invariants, eligibility, public/admin isolation | Registration role selection; read-only identity/status display |
| Public OTP and pending registration | Safe issuance/verification, expiry, single use, rate controls, original role binding, atomic account/profile creation | Registration and sign-in forms, verification forms, local inbox demo |
| Public sessions | Access JWT validation, refresh cookies, session lookup, restoration, revocation, CSRF and race-safe state transitions | In-memory access state, authorized requests, reload restoration, logout |
| Basic profiles and dashboard access | Owner-only reads/updates, name validation, current completion/category authorization, read-only status | Completion page, account/profile page, role-specific protected dashboards |
| Administrator authentication and MFA | Password/session authentication, TOTP enrollment/verification, recovery-code consumption, privilege gates | Initial administration login and MFA screens; no public OTP reuse |
| Administrative security operations | Authorized provisioning/recovery, state invalidation, protected audit records | Controlled operator procedure; exact verification/safeguards planned before implementation |
| Infrastructure | PostgreSQL, reference-required Redis foundation, shared routing, configuration, email delivery boundary | Reproducible development/demo setup; no direct production secret exposure |

### Required pages and interface states

Names below identify capabilities, not approved URL paths or a fixed component hierarchy.

| Page or state | Required behavior and backend dependency |
| --- | --- |
| Public registration | Persian email and Athlete/Coach selection; normalized server validation; generic initiation result; no public Administrator option |
| Registration verification | Verify the pending registration; cannot replace its role; establish account/session only after backend success |
| Public sign-in and verification | Separate existing-account OTP flow; generic request response; no Administrator OTP authentication |
| Profile completion | Persist a valid display name through the authenticated API; remain restricted on failure; allow only the permitted own-profile/session flows and narrowly scoped necessary authentication/security bootstrap; no dashboard bypass or later-phase fields |
| Athlete dashboard | Correct category and complete profile required; real current account data, navigation, and logout |
| Coach dashboard | Same protections for Coach; display true unverified credential state without implementing credential review |
| Own basic profile | Show approved read-only data and edit only display name; server validation messages presented clearly in Persian |
| Session restoration and failure | Restore through the CSRF-protected refresh flow without persistent browser tokens; invalid/expired sessions lead to sign-in; loading/failure must not expose protected data |
| Initial administration | Django password login followed by mandatory second factor; enrollment/recovery-code states must not bypass the privilege gate |
| Authentication guidance | Explain email-only OTP, local-demo behavior, and the approved public-recovery limitation without exposing account existence |

Frontend pages must reflect API outcomes, not optimistic claims of account creation, persistence, verification, successful revocation, or privilege acquisition. A backend denial must remain effective after direct navigation or a crafted request.

### Logical API and command contracts

Actual paths, HTTP methods/status numbers, serializer keys, CSRF transport, and exact error codes must be selected and documented during technical planning. The following semantic contracts are required and must not be replaced with mocks.

| Operation | Inputs or authority | Observable contract |
| --- | --- | --- |
| Initiate public registration | Email and selected public category | Expiring pending context only when eligible; generic public response; no persistent User or automatic existing-account login |
| Verify public registration | Code plus its server-bound registration context | Valid verification creates User/profile atomically and establishes the public session; original role cannot change; failures/replays do not create or modify accounts |
| Request/verify public sign-in | Email and code/context appropriate to login | Generic request response; verification authenticates only an eligible existing public account and preserves its state |
| Read current account/profile | Valid public session | Owner's approved fields and truthful completion/status information; no cross-account reads |
| Update current display name | Valid public session and candidate name | Authoritative validation, owner-only persistence, clear errors, no read-only-field mutation |
| Authorize role-specific dashboard data | Valid session, matching category, complete profile | Allow only the corresponding public User; reject bypasses regardless of frontend route checks |
| Refresh public session | Refresh cookie and applicable CSRF proof | New usable access capability only for a valid active session; no refresh token in JSON; invalid/revoked sessions do not revive |
| Logout current public session | Current session's approved authentication context and CSRF proof | Atomic revocation, cookie clearing, no future access/refresh from that session; other sessions remain independent |
| Administrator login/enrollment/verification | Dedicated Administrator, password, controlled enrollment or valid second factor | No privilege until category, permissions, password, and MFA gates are satisfied; reject replay and public authentication substitutes |
| Provision/reset Administrator | Verified authorized operator | Controlled account/credential changes, required session/old-factor invalidation, mandatory re-enrollment where applicable, safe auditing |

Public authentication validation must not expose account state through endpoint-specific error branches contrary to the generic-response policy. Exact verification error taxonomy and rate-limit response behavior must be reviewed alongside those protections. Do not add routes solely to demonstrate a negative test; test unauthorized behavior at actual supported interfaces.

Whole-address lowercasing is the approved application policy, acknowledging that some technically valid email local parts can be case-sensitive. It is not a claim that all email providers treat local parts identically.

### Database and state requirements

The following is a **planned logical model**, not an implemented schema or physical ERD. No migrations currently establish it.

| State or entity | Required invariant | Planning boundary |
| --- | --- | --- |
| Custom User | One normalized email; one account category; appropriate verification/eligibility/permission state; domain identity follows the reference UUID requirement | Exact fields, category encoding, uniqueness constraint, and constraints enforcing flag consistency |
| Athlete profile | Belongs to exactly its required Athlete User; created atomically with that User | Field placement and physical relationship/constraint details |
| Coach profile | Belongs to exactly its required Coach User; initially not credential-verified | Field placement and physical relationship/constraint details |
| Display name | Persisted, owner-editable, approved validation; completion depends on a valid persisted value | Whether shared name data is located on User or a related profile; no duplicate sources of truth |
| Pending registration / OTP state | Expiring, single-use verification context; original public category cannot be replaced | Storage technology, challenge representation, consumption/cleanup and resend policy |
| Public session state | Unique identifier, subject association, validity/revocation state, refresh capability; cannot revive after logout | Storage, expiry model, token format, race handling; no assumption that refresh rotation is approved |
| Administrator authentication/MFA state | Category/permission-consistent identity, password verification, protected TOTP and recovery-code state, MFA verification state | Maintained library, secret protection/key handling, exact framework/application schema |
| Administrative security audit | Target/operator/action/time/outcome as required, with no secret values | Storage and access controls; no Phase 1 audit dashboard |

The custom User counts as a business-domain entity even though it participates in Django authentication. Framework-generated session/group/permission tables must be documented separately. Classification of application-owned authentication support structures and the actual table count must be made explicit in the schema documentation; neither this table nor a library's model count proves compliance with the academic 12-table requirement.

The semester conceptual ERD may identify later coaching entities for context, but every unimplemented entity and relationship must be labeled Planned or Unresolved. It does not authorize later-phase migrations. No map/location entities or PostGIS may enter the semester implementation through this diagram.

Atomicity must protect User/profile creation and session revocation. The planning design must make concurrent email creation, OTP consumption, refresh/logout races, and recovery-code consumption testable on PostgreSQL. The policy for work already authorized before logout remains open; no retroactive cancellation guarantee is implied.

### Security and parameter boundaries

The approved security outcomes above are mandatory. Numerical values and mechanisms below are deliberately not invented: OTP format/expiry/retries, rate limits, JWT and refresh lifetimes, cookie names/paths/attributes by environment, token signing/validation configuration, CSRF acquisition and validation, MFA period/window/session rules, password policy, recovery-code format, cryptographic secret protection, and operator identity verification.

Technical planning must define these before dependent implementation and record how acceptance tests exercise their boundaries. A parameterized test requirement is not evidence of a chosen parameter or a passed test. A production-mode configuration review may be demonstrated without authorizing deployment; never claim live production verification from local-only results.

### Interview approval ledger

| Interview item | Status carried into this specification |
| --- | --- |
| Q1 / D01 | Approved Django + DRF and future Channels; Next.js initially remained proposed. |
| Q2 / D15 | Approved passwordless OTP for public accounts, secure OTP controls, JWT/refresh-cookie sessions. |
| Q3 / D15 | Approved email-only OTP; SMS deferred; local inbox required; Mailpit only a candidate. |
| Q4 / D15 | Approved Administrator passwords, Django auth/sessions, controlled provisioning and shared User; refined by Q18, Q25, Q26. |
| Q5 / D04 | Approved separate domain/framework table accounting; custom User is a domain entity; exact 12-table meaning unresolved. |
| Q6 / D04, D15 | Approved mutually exclusive Athlete/Coach roles; deferred dual-role behavior. |
| Q7 / D05 | Approved integrated Phase 1 account/profile/dashboard/admin scope and full academic delivery; later coaching features excluded. |
| Q8 / D04 | Approved incremental migrations, actual physical ERD, and Planned semester conceptual ERD. |
| Q9 / D04, D15 | Approved one User per email across categories, database-enforced case-insensitive uniqueness. |
| Q10 / D15 | Approved whole-address lowercase/trim policy, validation, no provider-specific alias folding. |
| Q11 / D01 | Approved Next.js + React + TypeScript and responsibility boundaries. |
| Q12 / D05 | Approved display-name-only editing, read-only identity/status, no sensitive/professional fields or self-service email/role changes. |
| Q13 / D04, D15 | Approved verification-before-User creation, original role binding, atomic User/profile creation, existing-account protection. |
| Q14 / D05 | Approved post-verification completion gate enforced on backend across sessions. |
| Q15 / D05 | Approved Unicode display-name rules, 2–80 code points, ZWNJ preservation, safe output, clear errors. |
| Q16 / D01, D04 | Approved PostgreSQL everywhere it is needed, isolated database tests, no SQLite substitution, preferred Docker-based local setup. |
| Q17 / D01, D15 | Approved shared browser origin, separate processes, secure routing, no sensitive caching, CSRF preserved. |
| Q18 / D04, D15 | Approved dedicated Administrator category, no mixed public/admin roles, permission/flag consistency and authentication isolation. |
| Q19 / D15 | Approved account-state-independent request responses and practical enumeration checks. |
| Q20 / D15 | Approved memory-only access JWTs and exclusive HttpOnly refresh cookies, restoration and browser-security tests. |
| Q21 / D15 | Approved immediate current-session server-side revocation, fail-closed validation, session isolation and race tests; future WebSocket extension is not Phase 1 work. |
| Q22 / D04 | Professor has supplied no clarification of 12 tables; retain an external academic dependency, not a waiver or an illustrative-count assumption. |
| Q23 / D16 | Approved Persian RTL public UI, responsive layouts, mixed-direction support; Admin locale and design system open. |
| Q24 / D15 | Approved no alternative public recovery for mailbox loss in Phase 1, while respecting still-valid sessions and separate privacy obligations. |
| Q25 / D15 | Approved mandatory Administrator TOTP MFA, secure enrollment/recovery codes, tests and demo; additional Phase 1 scope. |
| Q26 / D15 | Approved operator-controlled Administrator recovery, no public reset endpoints, invalidation, re-enrollment and secret-free audits. |
| Q27 / D15 | **Unanswered / unapproved.** Refresh rotation and reuse-triggered revocation must not be treated as approved requirements. |

## Testing Decisions

### Repository baseline and test seams

Repository inspection found project instructions, reference PDFs, and installed skills, but no application code, existing tests, project glossary, or project ADRs. There is no application testing prior art or existing seam to reuse. Installed skill examples are not application tests.

**Approved primary seam — browser integration:** exercise the application through the shared browser-facing entry point with real Next.js, Django, PostgreSQL, and local email receipt. Test complete observable user journeys rather than React component internals, ORM implementation details, or private service methods. This matches the approved real-integration requirement and provides the professor's main demonstration boundary.

**Approved supporting seams:** API/security integration through supported HTTP interfaces; PostgreSQL constraint, migration and concurrency integration; operator and Administrator MFA integration; focused pure behavior tests; and configuration and delivery verification. Use real Django/PostgreSQL for crafted authorization requests, expired/forged tokens, duplicate submission, and synchronized concurrency scenarios that normal UI controls cannot express. Use focused pure tests for deterministic normalization/validation and the controlled operator/Admin interface where a browser is not the relevant boundary. Do not invent production endpoints only to enable tests.

The project owner explicitly approved these testing seams in the specification review, completing the skill's seam-review step. Test frameworks, fixture mechanics, exact configuration and execution procedures remain technical planning decisions. Approval of the seams is not evidence that tests have been implemented or executed.

### Required coverage and quality

- Test external outcomes: data returned, persisted state, authorization decisions, session validity, mail delivery, visible UI behavior, audit events, and reproducibility.
- Parameterize Athlete and Coach journeys rather than assuming success for one proves both. Include Administrator/public isolation and inactive/ineligible cases.
- Verify PostgreSQL constraints and atomicity using isolated test databases, including concurrent normalized-email creation, verification, recovery-code consumption, and logout/refresh races.
- Test normalization consistently across initiation, verification, lookup, and Administrator provisioning; test case variants, outer versus embedded whitespace, malformed email, and preservation of dots/plus tags. Internationalized-email fixtures depend on the selected policy.
- Test display-name boundaries of 1/2/80/81 code points, blank and invisible-only input, Persian/Latin/mixed text, ZWNJ, punctuation, bidi/control rejection, output escaping, and frontend/backend counting parity. Exact Unicode classification fixtures must preserve the approved ZWNJ exception and avoid an accidental ASCII-only validator.
- Test expired, wrong, and consumed OTPs; registration role binding; duplicate registration against every category; no accidental sign-in through registration; configured throttling and generic-request response consistency.
- Measure observable enumeration behavior across the approved account-state matrix using a documented practical method. Do not claim mathematical constant time or invent an unapproved latency threshold.
- Test access expiration, signature/claim failures, active/revoked/unverifiable session states, ownership, completion persistence, current-session logout, other-session isolation, CSRF rejection, cookie behavior, and no persistent browser token storage.
- For incomplete profiles, test that narrowly scoped necessary authentication/security bootstrap operations work for permitted flows without permitting normal dashboards, unrelated operations, or protected business-resource disclosure. Acquiring CSRF material must not change profile-completion state or confer additional access.
- Test password and MFA gates through direct privileged requests, not only login screens. Cover unenrolled/unverified access denial, invalid and replayed TOTP, password-plus-recovery-code authentication, code reuse/concurrency, unauthorized recovery, old-factor revocation, session invalidation, re-enrollment and audit secrecy.
- Verify public Persian RTL journeys, direction isolation, responsive layouts, real persistence, reload restoration, navigation, and clear validation/failure messages in browser E2E tests and documented visual/usability checks.
- Run migration checks and validate the physical ERD against the implemented schema. Keep test data isolated from development/demo/deployed data. Pure unit tests need no PostgreSQL when they do not access it.
- Separate real email-inbox integration from controlled expiry/time or failure fixtures. Test fixtures and synthetic inputs must not be represented as production verification.

The companion checklist contains one observable acceptance scenario set for each of the 44 requirements. All evidence is currently absent. Test counts, performance targets, coverage percentages, passing results, and screenshots must not be invented. All applicable checks must actually pass before Phase 1 is declared ready for professor review; unresolved planning gates cannot be hidden as skips.

## Out of Scope

- Maps, spatial/location-based coach discovery, PostGIS, Leaflet, proximity searches, and map-specific tables for the entire current semester.
- Public coach discovery/profiles, credential submission/review/public verification workflows, professional biographies/specialties, and service packages in Phase 1.
- Coaching requests/engagement state machines, shopping carts/invoices, payments, escrow, refunds, settlements, and financial ledger implementation. Later academic payments must remain sandbox/mock; Phase 1 has no payment integration.
- Body photographs, medical information, measurements, advanced assessments, sensitive file uploads, programs, nutrition/supplement workflows, progress tracking, reviews, ranking, and chat/WebSocket features.
- Dual-role accounts, mixed administrator/public accounts, unrestricted role switching, SMS authentication, bilingual public UI, and a custom administration frontend.
- Alternative public-account recovery, email transfer/reassignment, self-service email changes, and public Administrator password/MFA reset endpoints.
- Automatic implementation of Q27 rotation/reuse detection, a public-user “logout all devices” action, authenticated SSR/BFF, or additional account-management screens merely because they were discussed. These remain unapproved additions or planning topics; their absence is not a Phase 1 failure unless scope is explicitly changed. Required invalidation of Administrator sessions during approved recovery operations remains in scope.
- Final production deployment, production credentials, automatic commits/tags/pushes/publication, ticket generation, and implementation during this document-update action. Deployed-mode security requirements still apply when configuring/testing the eventual release.

The conceptual ERD's identification of Planned later entities is documentation context, not permission to implement their tables or workflows. Phase 1 profile and session limitations do not remove existing privacy/deletion obligations; later-phase procedures require their own specification.

## Further Notes

### Sources and traceability

- [AGENTS.md](../../AGENTS.md): operational workflow and change-control instructions.
- [Project rules](../PROJECT_RULES.md): unchanged four-phase delivery contract, evidence requirements and original decision register.
- [Project phases PDF](../references/project-phases.pdf): semester scope/exclusions on p. 1; panels and administrative boundaries on p. 2; four-phase deliverables/acceptance on p. 3; security/architecture features on p. 4.
- [Project specification PDF](../references/project-specification.pdf): roles/privacy/product panels on p. 2; later collaboration/chat context on p. 3; later scoring on p. 4; data model on p. 5; architecture and Python alternative on p. 6; security and old schedule on p. 7; deployment, evidence/demo and future work on p. 8.
- [to-spec skill](../../.agents/skills/to-spec/SKILL.md): document structure, no-interview synthesis, test-seam review, and tracker-publication convention.
- Current interview approvals Q1–Q26, as recorded above, the user's Phase 1 drafting instructions, and the subsequent specification-review approval. The review approves the requirements/acceptance mapping and testing seams, clarifies P1-FR-15, and requires delivery-risk planning without reducing scope. Q27 remains unapproved.

### Bounded technical-planning decisions

The requirements baseline is approved for technical planning and ticket preparation, but this approval does not settle the TP decisions or establish implementation readiness. Close each relevant item before its implementation and final executable verification. Record the chosen values/mechanisms and their rationale; seek focused approval if the choice changes scope or approved user-visible/security behavior. This is a planning register, not a request for another foundational interview.

| ID | Open decision | Required planning output / dependent work |
| --- | --- | --- |
| TP-01 | Public OTP format, expiry, limits, resend/parallel-challenge semantics, verification error taxonomy and temporary storage | A documented secure configuration and consumption model supporting original role binding, single use, enumeration controls and acceptance boundary tests |
| TP-02 | Refresh format/library, lifetimes, renewal/expiry model, rotation/reuse behavior, simultaneous tabs, retries and logout races | Session lifecycle and race-policy review. Q27 remains Proposed; choose/approve behavior explicitly before refresh implementation. No invented grace period or forced reuse-revocation requirement |
| TP-03 | Cookie scope/attributes per environment, CSRF acquisition/validation, relevant CORS and proxy trust, public versus Admin cookie separation | Browser integration/security contract and runnable configuration, including explicitly documented narrowly scoped bootstrap exceptions for incomplete profiles; no protected business-resource or dashboard bypass; deployed HTTPS without a local-demo-only security bypass leaking into deployment |
| TP-04 | Server-side public-session storage, consistency/failure behavior, token claim/signature configuration and in-flight operation policy | A design meeting immediate revocation and fail-closed checks without promising retroactive cancellation; exact lookup/cache/storage mechanisms selected |
| TP-05 | MFA/password dependencies and parameters, TOTP secret protection/key handling, recovery-code protection, bootstrap and operator verification/safeguards | Controlled enrollment/recovery procedure with replay, single-use, invalidation and audit tests; no public or password-only bypass |
| TP-06 | Physical User/profile/support-state schema, precise email uniqueness/category constraints, Unicode email support, migration compatibility and audit storage | Actual schema proposal and database-backed tests; no speculative table count or unrelated entity merging |
| TP-07 | Versions, local containers, Redis responsibilities, reverse proxy, paths/ports, TLS, static assets and environment configuration | Reproducible shared-origin development/demo plan. No need for production hosting purchase, chat infrastructure, or speculative background jobs |
| TP-08 | Local email tooling and provider adapter/configuration for real deployment | Select/review Mailpit or an equivalent local inbox; document isolation from production and safe demonstration |
| TP-09 | UI/font/components, Admin locale, browser/API/unit test tools, exact viewports and practical security measurement methods | Testable RTL presentation and evidence plan without assuming Tailwind, Playwright, Jest, a Python test framework, or an Admin locale is already selected |
| TP-10 | Final route/method/response/serializer contracts, current-user bootstrap and dashboard payloads, logging/retention and release packaging | OpenAPI contract, consistent client integration, safe evidence and real startup/test instructions, all confined to approved Phase 1 behavior |

### Phase 1 delivery risk and implementation decomposition

**Delivery risk:** The approved Phase 1 scope combines public OTP registration, transactional account/profile creation, server-tracked JWT sessions with immediate revocation, separate Administrator password/TOTP/recovery controls, real frontend integration, Persian RTL usability, and substantial verification and academic evidence. Their interactions create implementation and verification complexity that could leave the phase partially integrated or insufficiently evidenced if approached as a large batch.

**Recommended mitigation:** Decompose implementation planning into small, dependency-aware, end-to-end vertical slices. Each slice should integrate the relevant frontend, Django behavior, persistence and tests, with corresponding documentation/evidence updates; operator-only work should use its approved command/Admin boundary rather than inventing a frontend. Close each slice's relevant TP decisions before implementation and verify its observable behavior through the approved seams. This is a planning recommendation, not generated tickets or authorization to implement.

Decomposition must not remove security or academic requirements, move approved Administrator MFA/recovery work out of Phase 1, or weaken the cumulative Full-Stack contract. A completed slice is not a completed phase: all 44 requirements and their acceptance mappings remain in force for the final delivery gate.

### Proposed choices, not requirements

- Testing seams are approved as recorded in Testing Decisions; the following technical candidates and proposals remain unapproved.
- **Preferred candidate only:** Mailpit for local email receipt.
- **Candidate only:** An established Django MFA library such as django-otp; no dependency is selected or installed here.
- **Unapproved Q27 proposal:** Rotate refresh tokens on successful refresh and revoke a session on reuse outside an approved concurrency policy. The required logout revocation behavior stands independently of that proposal.
- Other technical defaults must be proposed in planning, not inferred from the older TypeScript backend stack or hardcoded into the specification.

### External academic dependencies

| ID | Unresolved matter | Required handling |
| --- | --- | --- |
| EXT-01 / D04 | The university's 12-table ERD interpretation: no professor clarification exists beyond the PDFs | Do not assume 12 physical business tables are required in Phase 1, that 12 is illustrative, or that the requirement is waived. Keep the incremental actual/planned ERDs and separate framework accounting. Flag for professor confirmation before finalizing database design and claiming academic compliance; update scope/acceptance if the answer changes them. |
| EXT-02 / D06 | The phases PDF's early-Bahman final-delivery wording conflicts with its table ending 25 Dey | Record the conflict and obtain academic calendar confirmation before claiming a final deadline. The printed Phase 1 reference schedule is weeks 7–8, 16–29 Aban 1405; it has not been silently rebased and is not evidence of work started or completed on those dates. This does not block drafting functional requirements. |

### Phase acceptance and review gate

The eight-deliverable cumulative contract is unchanged. Phase 1 is ready for professor review only after the approved scope is implemented, frontend/backend integration works, required tests actually pass, prior accepted behavior is preserved, documentation/report are updated, startup/demo is reproducible, and the version plus requirement-to-evidence checklist are complete. Academic compliance remains qualified while EXT-01 is unresolved. A schedule assumption cannot be reported as an approved deadline.

The project owner has approved this requirements specification and its requirement-to-acceptance mapping for technical planning and ticket preparation, including the P1-FR-15 clarification and approved testing seams. This approval is not proof of implementation, test execution, academic acceptance or unconditional implementation readiness. Technical planning must close the relevant TP items before dependent implementation. Scope additions or changes to approved behavior require review. The current action is limited to these document updates; ticket generation and implementation require a subsequent user instruction.

### Skill publication and seam-review status

No project issue tracker or project triage vocabulary was configured in the repository inspected for this task. The installed skill says: “If not, tell the user to run `/setup-matt-pocock-skills`.” That setup remains necessary before the skill's tracker publication and `ready-for-agent` labeling can be performed. These local documents do not establish a local issue tracker by implication.

Requirements and testing seams are approved for technical planning and ticket preparation. The current instruction authorizes only updating the specification and checklist, then stopping for review; no tracker issue, `ready-for-agent` label, ticket, commit, tag, push, or deployment is created by this action. Tracker setup and relevant TP decisions remain unresolved, and requirements approval must not be reported as implementation readiness or academic acceptance.

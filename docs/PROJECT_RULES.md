# Fitness Coaching Platform: permanent project rules

## 1. Purpose and authority

This bachelor's software engineering project connects athletes with verified fitness coaches and manages assessment, coaching requests, acceptance, payment, program delivery, communication, completion, and reviews. These rules govern development and academic delivery. Establishing these rules does not initiate a project phase or certify implementation or acceptance.

Use these references together:

1. [Project phases](references/project-phases.pdf): authoritative for current-semester scope, the exactly four delivery phases, their schedule, deliverables, and verification criteria.
2. [Project specification](references/project-specification.pdf): authoritative detail for requirements, architecture, data, security, and business rules, subject to the semester scope above.

Explicit user instructions establish the workflow and delivery contract recorded here. Where the PDFs conflict with each other, apply the phases document for semester scope and schedule. Where a contradiction remains within a document or a business rule is ambiguous, record the question with its source and seek resolution through a future `grill-with-docs` session. Do not silently choose a rule, treat an example as a fixed requirement, or present a proposal as an accepted decision.

The [README](../README.md) is the sole current-project-status entry point. It links the active approved contracts, execution records and stable release evidence; historical candidate/progress records retain their assembly-time meaning. The [approved development workflow](agents/development-workflow.md) governs authorization, autonomous execution, verification tiers and fresh-thread recovery. Neither entry point changes functional requirements or authorizes starting a phase.

## 2. Proportionate engineering and readiness

The owner approved the five workflow improvements from the [Phase 2 retrospective](retrospectives/phase-2-retrospective.md) on 2026-12-14. The objective is a functional, maintainable and reproducible university project: working product journeys, Persian RTL usability, meaningful tests and cumulative academic delivery. This process refinement changes no approved Phase 1/2 behavior, product guarantee, requirement/acceptance ID or mandatory delivery gate.

Use the simplest sufficient implementation within the delivered architecture. Every new abstraction, infrastructure component or operational guarantee must serve an approved requirement and observable acceptance criterion. Prefer existing modules and ordinary services/transactions. A simpler mechanism may replace unnecessary machinery only within approved scope; changing a product or security guarantee still needs explicit owner approval. CP2-01's particular approved trade-offs do not silently generalize to another phase.

Use the environment, Codex-only AI Hero Skills sequence and navigation in [AGENTS.md](../AGENTS.md). The [development workflow](agents/development-workflow.md) is the single execution reference for consolidated approval, autonomous work, bounded dependency evaluations, proportionate verification/independent review, escalation and academic report preparation. Link its shared rules rather than repeating them in each plan or ticket.

Implementation is ready only when the affected behavior, real prerequisites and verifiable acceptance criteria are sufficiently defined and the required planning/implementation authorization is granted. Unrelated unresolved questions do not block eligible independent work. Conflicting requirements or material scope/architecture/security changes return to the affected decision before dependent implementation. Ordinary technical choices and in-scope corrections remain autonomous under the covering grant.

All eight deliverables, cumulative regressions, actual independent review, report/manual gates, source/recovery verification and separately authorized Git operations remain mandatory as defined below. Grouped planning or review does not waive individual ticket criteria, predecessor verification, required findings/corrections or truthful completion. No phase starts merely because this workflow is approved.

Read applicable installed skill instructions; report an unavailable skill/tool rather than claiming it ran. Installed/shared skills remain unchanged in ordinary project work. Do not use Spec Kit, Claude Code or another AI development agent.

## 3. Semester scope and architecture

- Use a **Modular Monolith** with clear service and module boundaries. Keep users, coaching, engagements, programs, communications, finance, and scoring responsibilities distinct within that architecture.
- Architecture review established the Phase 1 baseline: Django/DRF, Next.js/React/TypeScript/CSS Modules/Vazirmatn, PostgreSQL, Redis and Caddy in a Modular Monolith. Preserve the [delivered architecture](architecture/phase-1-delivered-architecture.md), subject to the later approved amendments linked from the README. Earlier PDF technology alternatives are historical candidates, not a reason to reopen the stack or introduce future components before their requirements are approved.
- Exclude maps and location-based coach discovery for the entire current semester. This includes the spatial discovery module, PostGIS, Leaflet, map rendering, and proximity searches. Do not reintroduce them through the older specification or its defense checklist.
- Enforce authentication, authorization, and resource ownership on the backend for HTTP requests, socket events, and file access. Frontend visibility controls do not establish permission.
- Protect sensitive athlete information through the assessment/access separation, consent, private file storage, validated uploads, appropriate auditing, and restricted access described in the references. Resolve ambiguous access and retention policies before implementing dependent behavior.
- Use sandbox/mock payment integration for the academic demonstration. Payment outcomes must be verified by the backend; maintain the documented idempotency and immutable financial-ledger requirements. Do not claim that a simulated gateway performs real escrow or settlement.
- Build security controls when the corresponding feature is introduced. The final security-hardening phase does not postpone earlier authentication, authorization, privacy, or payment safeguards.

The references define four user roles: guest, athlete, coach, and administrator. Public discovery is limited to approved coaches. The detailed behavior and limits of each role must be reflected in specifications and acceptance criteria. Dual-role accounts and other deferred features require an explicit scope decision before implementation.

## 4. Exactly four delivery phases

The following schedule reproduces the phase table on page 3 of the phases document. Dates are in the Persian calendar, year **۱۴۰۵**. The inconsistent final-deadline wording elsewhere in that document remains open in decision D06; this table does not resolve it.

| Phase | Schedule as printed | Main requirements and named deliverables | Named acceptance checks |
| --- | --- | --- | --- |
| 1 | Weeks 7–8; ۱۶–۲۹ آبان | Requirements analysis; Use Case and Activity diagrams; conceptual/logical ERD described as 12 tables; containerized PostgreSQL and Redis; JWT and refresh-token authentication using an httpOnly cookie. Deliver SRS v1.0, migrations, an authentication service, and Swagger API documentation. | Registration/login unit tests, schema-validation tests, and correct migration execution. |
| 2 | Weeks 9–11; ۳۰ آبان–۲۰ آذر | Engagement state machine; role/resource authorization against IDOR; two-level JSONB assessment; sandbox/mock payment adapter; secure MinIO uploads with file-signature validation. Deliver the state engine, escrow module, immutable ledger, and temporary signed-file access. | Simulated unauthorized-access tests showing that user A cannot access user B's data, and financial transaction verification with idempotency keys. |
| 3 | Weeks 12–13; ۲۱ آذر–۴ دی | Socket.IO and Redis Pub/Sub chat bound to an active engagement; structured exercise/nutrition programs and file delivery; Bayesian ranking and experience scoring; administrator credential-review and settlement workflows with audit logs. | Chat concurrency and network-disconnection tests, Bayesian calculation tests, and administrator approval-flow tests. |
| 4 | Weeks 14–16; ۵–۲۵ دی | Final security hardening; rate limiting and CORS; Docker Compose/Caddy deployment with HTTPS; realistic seed data and three demo accounts; sequence diagrams and final academic documentation; end-to-end tests and defense preparation. | Release-checklist completion, service health monitoring through `/health`, and a successful continuous demo. |

These summaries do not replace the PDFs or the common delivery contract below. Every phase must include an integrated frontend that exercises its backend capabilities. A backend service, a frontend mockup, or a documentation package alone cannot complete a phase. Define missing frontend allocation and prerequisite sequencing during planning rather than treating this table as permission to omit them.

Use the current four-phase schedule instead of the older specification's week-12 MVP milestone. Do not add delivery phases or silently move committed scope between phases. Here, **committed scope** means the agreed scope for a phase; it does not authorize a Git commit.

## 5. Mandatory contract at the end of every phase

Every phase release must contain all eight deliverables:

1. **Working cumulative full-stack application:** an integrated frontend and backend implementing the phase's agreed scope.
2. **Preserved accepted functionality:** previously accepted features remain functional, with relevant regression evidence.
3. **Updated technical and academic documentation:** requirements, technical decisions, relevant diagrams, database design and migrations, API documentation, setup/configuration instructions, and academic material updated to match the delivered application.
4. **Real automated test results and reproducible verification instructions:** actual executed results and enough information to repeat the checks.
5. **Professor's HTML report:** a professional, self-contained Persian RTL report satisfying section 6.
6. **Reproducible demo:** appropriate sample data and demo accounts, documented prerequisites and startup instructions, and steps to demonstrate the delivered scope.
7. **Phase acceptance checklist:** each requirement and acceptance criterion mapped to verifiable evidence, with failures and gaps visible.
8. **Identified version and release checkpoint:** a stable release identifier and a reproducible identification of the source and delivered artifacts, governed by section 9.

Frontend, backend, documentation, tests, report, and demo must describe the same release. Later releases extend earlier accepted behavior. Report deliberate changes to previously accepted behavior and obtain agreement on the changed scope; do not hide regressions as new behavior.

## 6. Professor's Persian RTL HTML report

Produce a report for **each phase**, covering that phase's work and explaining how to evaluate the cumulative release. It must include:

- Phase objectives, agreed scope, exclusions, and release identifier.
- Implemented features and requirements, with their acceptance status.
- Frontend pages and backend modules included in the release.
- Architecture decisions and changes, database changes, and relevant diagrams.
- Real screenshots captured from the working application identified in the report.
- Actual executed automated test results and their verification context.
- Security verification relevant to the phase, including limitations and failed or unexecuted checks.
- Step-by-step instructions for the professor to set up, start, access, demonstrate, and evaluate the release, including sample data and appropriate demo accounts.
- Known limitations, unresolved issues, and remaining work, clearly distinguished from completed features.

### Presentation and offline requirements

- Use Persian content and right-to-left layout with appropriate HTML language and direction attributes. Keep commands and technical identifiers readable within RTL content.
- Make the report responsive, printable, and readable offline.
- Embed screenshots, diagrams, styles, and any required fonts or scripts in the HTML. Core content and navigation must not depend on a CDN, external assets, a running application, or an internet connection.
- Make essential report content available in print and without interactive controls. Explain network-dependent application prerequisites in the run instructions rather than implying that the application itself is necessarily offline-capable.
- Keep the report readable independently of the conversation and earlier phase reports. Identify prerequisites, commands, demo steps, and evidence clearly enough for the professor to evaluate the stated release.

### Evidence integrity

Never fabricate screenshots, test results, implementation status, or successful verification. Mockups do not count as application screenshots. A planned test, an unexecuted command, or a successful command exit without confirming the intended behavior does not establish acceptance.

Label failed, blocked, skipped, or unexecuted checks accurately. If screenshots, tests, or other required evidence are missing, record the gap and mark the phase incomplete. Do not use an earlier release's evidence as proof of the current release without identifying its origin and establishing its applicability.

## 7. Test results, verification, and traceability

For each relevant automated test run, retain the command, release/source identification, execution date, environment and necessary configuration, actual outcome, and meaningful output or an evidence reference. Report pass/fail/skip counts when the runner provides them. Explain failures and skipped checks rather than counting them as passes.

Verification instructions must state prerequisites, configuration without exposing secrets, database setup/migrations, sample-data setup, startup steps, test commands, expected observable behavior, and relevant troubleshooting. Document the backend, frontend, and dependencies needed to reproduce the result. Keep commands aligned with the actual delivered implementation.

Use the phase document's named verification checks plus the agreed criteria for that phase. Include relevant regression, authorization, privacy, payment, chat, deployment, and recovery checks as required by the delivered scope and specification. Do not invent performance thresholds or business-policy values; define them through the workflow when needed.

Maintain an acceptance checklist using this structure or an equivalent with the same information:

| Requirement / source page | Acceptance criterion | Delivered feature or artifact | Verification command or procedure | Actual evidence and release | Status / unresolved gap |
| --- | --- | --- | --- | --- | --- |

Distinguish automated evidence from manual verification. A manual demo complements required automated tests; it does not replace them. Failed or unverified acceptance criteria remain visible.

## 8. Definition of Done and professor-review readiness

A task may be complete while its phase remains incomplete. A phase is ready for professor review only when **all** of the following are verified:

- The agreed phase scope is implemented.
- Frontend and backend work together in the delivered release.
- Required tests have actually passed.
- Previously accepted functionality has not regressed.
- Technical and academic documentation is updated.
- The application can be started and demonstrated using the supplied instructions and sample data.
- The Persian RTL HTML report and reproducible verification instructions are ready.
- The acceptance checklist maps all committed requirements to sufficient evidence.
- The version and release checkpoint are clearly identified.
- All eight deliverables in section 5 are present and consistent.

If any condition is unmet, explicitly mark the phase **incomplete** and identify the missing work, failed verification, or blocking question. Do not infer completion from elapsed time, finished tickets, a successful build, or a partial demo. Professor acceptance, if given, is a separate event and must not be claimed without evidence.

## 9. Versioning, Git history, and release control

Preserve Git history and existing user work. Do not rewrite history or discard work to prepare a release.

Explicit user approval covering the action is required before committing, tagging, pushing, or publishing. Do not infer approval from a completed task, a request to prepare a release, or these standing rules. Reuse approval already granted within its stated scope.

For subsequent academic phases, use a dedicated development branch and prefer meaningful commits at coherent verified milestones, once those Git operations are explicitly authorized. Use annotated tags for verified academic releases and verified external recovery checkpoints at important releases. Preserve stable tags and published history; do not rewrite history, push or deploy without explicit covering authorization. These workflow rules authorize no Git mutation by themselves. See [Git workflow](agents/development-workflow.md#git-and-release-workflow).

Prepare the release contents and evidence for review before requesting any necessary final approval. Identify a proposed version separately from an established release checkpoint. Record the actual source revision and artifact/version identifiers when established; do not invent a commit hash, tag, publication, or approval. A release checkpoint need not be a Git tag, but it must identify reproducible delivered contents. If an intended checkpoint action is awaiting approval, report it as pending.

Record known defects and limitations alongside the checkpoint. Keep demo/staging credentials and synthetic sample data distinct from production credentials and real sensitive athlete data.

## 10. Decisions and scoped amendments

The dated execution grants/holds below are historical Phase1/2 records, read with their later explicit approvals and final release evidence linked from README. They preserve the scope of each decision; they do not reopen closed gates, supersede the current workflow or authorize a new phase. Product decisions and unresolved academic qualifications remain authoritative within their recorded scope.

**CP2-01 boundary (owner approval2026-11-26; storage update2026-12-02):** CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible tickets. Owner subsequently approved the exact SILO substitution in ADR0010; the earlier blocked/evaluation-only condition is historical. Do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority. The amendment and ADR0009 define the approved simplified mechanisms. Preserve30day retention, effective-deletion-derived7day backup deadline and current manifest coverage of all five revocation outcomes. EXT-03 professor confirmation remains separate; [current clean pinned installation evidence](verification/p2-024/clean-pinned-storage-install.json) does not claim a fresh registry pull, signature, attestation or verified offline binary redistribution package.

Phase 2 requirements clarification and the [final reconciliation](requirements/phase-2-reconciliation.md) are formally approved, including all [Q01–Q17 and clarifications](requirements/phase-2-clarification.md); grill-with-docs is complete. The owner explicitly authorized the [to-spec specification](specifications/phase-2-specification.md), [acceptance contract](specifications/phase-2-acceptance-checklist.md) and independent specification review, then a review stop. Approved test boundaries include real isolated browser/API/PostgreSQL/Redis/MinIO and operational recovery with synthetic data and Phase1 regressions. The owner subsequently **formally approved the specification/acceptance contract; to-spec is complete**, and separately authorized [technical planning](specifications/phase-2-technical-plan.md) with independent review. The owner subsequently approved the technical plan and technical ADRs and authorized to-tickets decomposition and review. The owner subsequently formally approved the exact28-ticket decomposition and authorized individual local publication; [all28 issues and dependency/milestone index](../.scratch/phase-2/README.md) are published. to-tickets is complete. The owner subsequently granted consolidated agent implementation through025 and coherent reviewed local development commits on existing phase-2. [Current execution checkpoint](implementation/phase-2-progress.md) records actual progress.026 exact academic artifact judgment and028 final release authority remain human gates; branch switching/history rewriting/tags/remotes/push/deployment remain prohibited. Later-phase/academic qualifications below remain scoped; the README is the current-status entry point.

The table preserves the original reference-analysis questions. Phase 1 portions
of D01, D05, D15 and D16 now have owner-approved answers in the
[specification](specifications/phase-1-specification.md) and
[G1–G6 technical plan](specifications/phase-1-technical-plan.md#15-approved-tp-resolution-map-safeguards-and-review-handoff):
Django/DRF and Next.js in a Modular Monolith; integrated basic account/dashboard
and controlled Admin scope; public email OTP and Q27-A non-rotating sessions;
Administrator password/TOTP/recovery policies; and Persian RTL/testing settings.
The owner authorized P1-003–P1-019 implementation on 2026-11-22. These decisions
do not reopen the requirements interview or imply implemented/verified behavior.
Later-phase policy portions remain open. D04/EXT-01 (12-table interpretation) and
D06/EXT-02 (academic deadline) remain unresolved. Retain the original conflicts
below as their provenance and resolve actual blockers before dependent work.

Current-status qualification, approved by the owner after the Phase 1 retrospective: EXT-01 and EXT-02 are owner-controlled academic matters and **are not technical blockers to Phase 2 development**. Do not invent a table-count requirement, deadline or professor approval. The table below preserves decisions at their recorded stage: public email was superseded by CP1-01, sample-phone membership by v0.1.2, and the implemented v0.1.1–v0.1.3 patches are now stable tagged releases. Use the README's current-contract links and actual Git state rather than treating historical candidate/Git-prohibition wording as a new unresolved decision or permission.

| ID | Decision / open question | Source and reason |
| --- | --- | --- |
| D01 | Which backend framework and overall stack will architecture review select? Which ORM, private-storage option, proxy, and test tools follow from that selection? | Specification p. 6 proposes NestJS and explicitly offers Django/DRF/Channels, plus several component alternatives. Stack selection remains open. |
| D02 | Does chat activate after coach acceptance, or only after successful payment makes the engagement active? What may each state read or send? | Specification p. 3 contains both descriptions; phases pp. 3–4 bind chat to an active engagement. |
| D03 | **Phase 2 APPROVED Q04/Q08/Q10/Q11, 2026-11-25:** no-delivery period end is unfulfilled; active pre-delivery cancellation/closure requires full mock refund, preserved immutable non-medical history, revoked access and released capacity; no coach escrow release. Integer IRR/whole-toman UI ×10, snapshot invoice, no added fee/tax line/discount/commission, penalty, partial refund, discretionary adjudication or automatic payout. Backend verifies payment identity/invoice/amount/currency/status. Committed ordering/deadlines decide races; late verified charges are refunded without reopening/reclaiming capacity. Unknown payments block another attempt; durable pending refunds never imply confirmed completion; independent extra payments are accurately recorded/refunded without duplicate effects. Actual delivery/release/settlement and future commission remain Phase 3. | Original period-end release contradiction is resolved by explicit owner approvals and source precedence. [All approved answers](requirements/phase-2-clarification.md), [financial-boundary ADR](adr/0003-closed-engagement-financial-obligations.md). |
| D04 | Which physical tables belong in the semester MVP, and how is the 12-table ERD target reconciled with the detailed model? | Phases p. 3 names 12 tables; specification p. 5 groups more physical tables and includes location and progress entities. Map entities are excluded; other boundaries need agreement. |
| D05 | **APPROVED Q01/Q05, 2026-11-25:** minimal directory/professional profiles and coach-owned package management; controlled eligible synthetic demo coaches with explicit qualification provenance, no automatic verification. Public profile fields and package title/type/description/day-duration/price/promised revisions are fixed in Q05; no public phone/email or fabricated credentials/history/ratings/reviews. Commercial terms snapshot at request; old engagements/invoices cannot be repriced. Used packages stay traceable and may be deactivated. Actual delivery/revisions and full credential approval stay Phase 3; Phase 1 Admin bootstrapping stays delivered. | Original sequencing gap: specification p. 2 and phases pp. 2–3 need request/payment before Phase 3 review. Approved [Q01](requirements/phase-2-clarification.md#approved-round-1-decisions), [Q05](requirements/phase-2-clarification.md#approved-round-2-decisions), [snapshot ADR](adr/0002-request-commercial-terms-snapshot.md). |
| D06 | Is final academic delivery on ۲۵ دی or in early بهمن? How does the institution map the stated dates to week 16? | Phases p. 1 says early Bahman; its p. 3 phase table ends on 25 Dey. The older specification p. 7 also has a superseded week-12 MVP target. |
| D07 | **Phase 2 APPROVED Q04/Q06–Q08/Q11/Q13/Q17, 2026-11-25:** real lifecycle/no fake delivery; centralized/documented 72h response, 48h backend payment confirmation, period from confirmed activation using snapshotted 24h days. Exact deadlines deny eligibility despite late cleanup. Approved withdrawal/rejection/reasoned cancellation and full-refund terminal rules apply. Payment races follow D03; capacity/renewal follow D08. Inactive participant, revoked demo-coach eligibility or under-18 athlete closes affected open engagements with system reason, revoked access/links, released capacity and full refund of confirmed payments. Account/eligibility restoration never reopens them; require new eligible request. Ordinary package deactivation alone leaves old engagements intact. | Source p. 3 example deadlines are now explicit owner policy. [Approved answers](requirements/phase-2-clarification.md), [consolidated transitions](requirements/phase-2-reconciliation.md). No implementation/testing claim. |
| D08 | **APPROVED Q03/Q06, 2026-11-25:** one package/independent financial lifecycle; no cart/aggregated checkout. Multiple coaches and independent training/nutrition allowed, but only one open engagement per Athlete + Coach + Service Type (awaiting response, accepted-unpaid, active). One total coach-capacity limit across types; accepted-unpaid/active occupy slots, awaiting-response requests do not. Reject new requests/acceptances when full and capacity reduction below occupancy; enforce safely under concurrency and release occupied slots on applicable terminal outcomes. Renewal is a new request after previous matching closure; no automatic renewal/subscriptions. | Original cart discrepancy: phases p. 2 versus specification p. 5. Approved [Q03](requirements/phase-2-clarification.md#approved-round-1-decisions), [Q06](requirements/phase-2-clarification.md#approved-round-2-decisions), [commercial-boundary ADR](adr/0001-engagement-commercial-boundary.md). |
| D09 | **Phase 2 services APPROVED 2026-11-25, Q02:** online training and online nutrition only; supplements, in-person services, city filtering and location features excluded from Phase 2. Their allocation elsewhere and progress features are not approved by this decision. Existing dual-role deferral and semester-wide map exclusion remain. | Specification pp. 1–2, 5, 8 names additional possibilities; phases pp. 1–3 emphasizes exercise/nutrition. [Approved Q02](requirements/phase-2-clarification.md#approved-round-1-decisions) resolves the Phase 2 boundary without silently assigning extra features to later phases. |
| D10 | What depth of chat attachments, delivery/read indicators, presence, typing, offline notifications, and plan-linked messages is required in Phase 3? | Specification pp. 3, 8 describes richer chat and staged additions; phases pp. 3–4 specifies core persistent, deduplicated, engagement-bound chat and reconnection verification. |
| D11 | What exact experience-score mappings and Bayesian parameters apply, including review-dimension aggregation, the global mean, and the empty/new-coach case? | Specification p. 4 defines weights and the Bayesian formula but leaves some mappings and parameter choices illustrative or incomplete. |
| D12 | **Phase 2 APPROVED Q09/Q12–Q14, 2026-11-25:** fixed minimal/service-dependent initial fields and optional sensitive data/files; informed recipient/purpose/duration consent, no automatic transfer or supplement questionnaire. 18+ declared-age participation preserves otherwise-active Phase 1 accounts/auth, without birth dates or formal age-verification claim. Drafts private/editable; submitted review summary fixed until activation; active corrections need consent and expose latest shared content only. Sensitive withdrawal revokes that section without ending service; essential-summary withdrawal closes/refunds. All-version deletion immediately denies access, persists obligation/retries and claims completion only after verification. Athlete own-content retention up to 30 days after closure, then purge; relevant encrypted backups age out within seven days after deletion, with deletion records applied before restored availability. Seven-day policy excludes Git/source/academic/Phase 1 artifacts and unrelated data. Preserve necessary non-medical history and use synthetic/non-identifying assessment evidence. | Source S pp. 2, 5, 7 and [owner approvals](requirements/phase-2-clarification.md); explicit product policies, not regulatory-compliance claims. [Medical-data boundary ADR](adr/0004-assessment-access-and-deletion-boundary.md). |
| D13 | **Phase 2 APPROVED Q16:** no application-level Administrator medical/assessment/private-file bypass, including elevated privileges or blanket athlete consent. Existing secure Django Admin permits only specifically permission-controlled read-only commercial/financial/non-sensitive audit projections; no live private links, ledger mutation, arbitrary states or discretionary refunds. Infrastructure operators have a separate technical trust boundary; do not claim technical incapacity without enforcement. Phase 3 moderation/settlement/exceptional-access policy remains separately undecided. | Original S p. 3 reported-message versus p. 5 arbitration evidence ambiguity is outside Phase 2 chat/delivery scope. [Approved Q16](requirements/phase-2-clarification.md#approved-round-3-decisions) closes the Phase 2 access question only. |
| D14 | **Phase 2 outcome APPROVED Q12/Q13/Q15/Q17:** prior access links cannot bypass current owner/associated-coach/session/state/consent authorization. Superseded sensitive content, withdrawn consent, closure or ineligibility revokes applicable access, including old links; signed expiry alone is insufficient. Already-downloaded copies cannot be remotely recalled and this limitation is disclosed. Signing/enforcement mechanism is technical planning, not an unresolved product choice. | S pp. 2–3, 7 and P pp. 2, 4 require short-lived access and termination; [approved round 3](requirements/phase-2-clarification.md#approved-round-3-decisions) fixes the outcome without prematurely selecting implementation. |
| D15 | Is authentication OTP-only or does it also support passwords? Which providers, expiry/retry rules, refresh-session policies, and bootstrap process apply? | Specification pp. 2, 5–7 and phases pp. 2–3 mention OTP, password hashes, JWT, and refresh cookies without a complete combined policy. |
| D16 | **Phase 1 baseline plus Phase 2 Q14/Q15 approved:** existing Persian RTL/design/test/environment safeguards remain. Assessment files are optional JPEG/PNG/PDF only, 10 MiB each, 10 retained and 50 MiB total/engagement, enforced concurrently; no executable/archive/video/HTML/SVG or credential/program files. Private MinIO, actual content validation, safe image/EXIF and PDF download, current authorization, signed revocable access and read auditing are required. 30/7-day privacy policy is D12. Exact mechanisms and executed verification belong to planning/implementation; final deployment/future operational choices remain phase-appropriate. | Original S pp. 3, 7–8 and P p. 3 parameter questions are resolved for the approved scope; [final reconciliation](requirements/phase-2-reconciliation.md) retains complete cumulative academic/evidence obligations without new targets. |
| D17 | **Phase 2 prerequisite APPROVED 2026-11-25, Q01:** controlled provisioning of eligible synthetic demo coaches with explicit qualification provenance; no automatic verified-coach status on registration. Full credential submission, review and Administrator approval remain Phase 3; their qualification/expiry/rejection/correction rules remain open for that phase. | Specification pp. 2, 4 and phases pp. 2–3 require verification; [approved Q01](requirements/phase-2-clarification.md#approved-round-1-decisions) resolves the immediate sequencing dependency, not real credential acceptance. |
| D18 | **Approved and implemented/verified within P1-006 on2026-11-22:** move only registration/login verification POSTs under `/api/v1/auth/session/`. Preserve cookie Path/security and Q27-A; atomically replace only the valid previous browser session, reject revoked access/refresh proofs, preserve failed-OTP/independent sessions and prevent stale response revival. | Owner explicitly approved the narrow route amendment after independent review/browser reproduction. Original conflict and exact scope: [D18](architecture/p1-006-session-contract-decision.md). No unrelated requirements or44 mappings change. |
| D19 | **CP1-01v1.0 implementation APPROVED2026-11-23:** replace public email OTP with Iranian-phone registration/login and real OTP disclosed only in controlled local synthetic demo. Disclosure is not proof of phone ownership. Preserve Admin email/password/TOTP/recovery, D18/Q27-A and existing data. | [CP1-01v0.1](specifications/phase-1-amendment-01-phone-ui-proposal.md). Canonical-number policy, identity/proof schema, legacy access consequence, dedicated demo isolation and deployed phone fail-closed behavior are approved subject to strict synthetic-only disclosure and real/unconfirmed-user cutover stop. Earlier public email choices are superseded in product direction, with baseline evidence retained. |
| D20 | **CP1-01v1.0 implementation APPROVED2026-11-23:** cohesive professional redesign of Persian RTL registration/login/completion/profile and Athlete/Coach dashboards using real data and the existing frontend architecture; no later-phase features. | [CP1-01v0.1](specifications/phase-1-amendment-01-phone-ui-proposal.md). Shared visual/accessibility patterns and integrated verification order approved; implementation must supply fresh phone/UI evidence.018/019must use a renewed candidate/report/acceptance package. EXT-01/EXT-02remain unresolved. |
| D21 | **APPROVED2026-11-24, v0.1.1 candidate:** bounded request-limit overrides only for the guarded local phone-demo (30s,10/100phone,120/1000IP), Redis-authoritative retry metadata, Persian feedback and host-only scoped request-counter inspection/reset. Preserve production/Admin limits and all OTP/session/data safeguards. | [Approved patch](specifications/phase-1-patch-011-demo-limits.md). Active-demo reset, commit/tag/push/deployment and Phase2 are not authorized; verify reset only in isolated tests. Baseline v0.1.0 tag/commit and historical immutable evidence remain unchanged. Local implementation/tests/review passed; actual results in docs/verification/v0.1.1/README.md. |

When a decision changes phase allocation or acceptance, update the affected specification, tasks, and acceptance checklist together. Keep a trace of the previous contradiction and the authorized resolution. Until resolved, label proposed behavior explicitly and avoid claims that the PDFs require a choice they do not make.

| D22 | **APPROVED 2026-11-24:** remove sample-phone membership restrictions only in the exact guarded local phone-demo; every valid Iranian mobile may receive a real displayed challenge. Both registration and login require explicit OTP entry. Use demo/test Persian copy and retain no-ownership disclosure. | [Prospective v0.1.2 amendment](specifications/phase-1-patch-012-demo-phone-usability.md), P1-025. Supersedes only D19 synthetic-number membership policy. Production phone auth remains unavailable; environment, OTP, rate, session and Admin boundaries remain. No commit/tag/deployment/Phase2 authorized. |

## New implementation dependency decision

| ID | Status / decision needed | Evidence and boundary |
| --- | --- | --- |
| D23 | **RESOLVED2026-12-02:** owner approved SILO at the exact manifest in ADR0010 after ordinary compatibility evaluation; retain SDK7.2.20 and the amended safeguards. No vulnerable original OSS or automatic AIStor fallback. | [Original security finding](verification/p2-001/security-escalation.md) and [ordinary evaluation](verification/p2-004/silo-compatibility/README.md) remain historical evidence. [Accepted ADR0010](adr/0010-proposed-silo-academic-storage.md) authorizes004 integration/dependent implementation. EXT-03 professor confirmation and clean-install/offline final delivery evidence remain outstanding. |
| D24 | **RESOLVED2026-12-03, explicit owner approval:** Preserve Q12. INITIAL optional-field deletion is available only after activation or closure; while REQUESTED/ACCEPTED the owner may explicitly withdraw/cancel and create a new request. Whole INITIAL deletion with acknowledged canonical closure remains available. No pre-activation redaction, new consent/payment lifecycle, automatic optional-deletion cancellation or deadline extension. | [Q12/Q13](requirements/phase-2-clarification.md), [M6](specifications/phase-2-specification.md), [approved field DELETE](api/phase-2-proposed-contract.md). Approved narrow clarification of FR037/FR064/AC037/AC064 and the field DELETE guard; original17decisions/98IDs/72stories/28tickets remain. No approved safeguard is weakened. |

## Approved storage adoption: 2026-12-02

D23 technical decision is RESOLVED by explicit owner approval of [ADR0010](adr/0010-proposed-silo-academic-storage.md): PGSTY SILO RELEASE.2026-11-12T00-00-00Z-distroless, pinned published multi-platform manifest digest a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. Cached Linux/amd64 image ID b66fc699ae680f7fe8a0b5ec374a16fedfc9141da92d07ca845f0e0a8827c09a is a separate identity. MinIO-derived S3 fork, not official MinIO; minio==7.2.20 retained. Existing D23OPEN/evaluation-only text above is historical. Implementation004/017-025 resumed with tests/review;026 exact artifact review mandatory. No release/tag/merge/push/deploy.

**EXT-03: academic storage qualification: OPEN, professor confirmation REQUIRED.** The semester explicitly names MinIO. Owner approved SILO technically and requires this distinction in academic delivery and professor confirmation. Do not invent professor approval; this does not suspend the explicitly authorized implementation. P2-024/025 must disclose status and preserve this qualification. P2-024 must execute clean pinned installation or a verified AGPL-compliant offline installation before final delivery; fresh registry pull/signature/attestation remain unverified until actually demonstrated. EXT-01/02 remain unchanged. No product/privacy/security/financial requirement is weakened.

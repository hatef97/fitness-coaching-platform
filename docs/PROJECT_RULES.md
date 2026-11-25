# Fitness Coaching Platform: permanent project rules

## 1. Purpose and authority

This bachelor's software engineering project connects athletes with verified fitness coaches and manages assessment, coaching requests, acceptance, payment, program delivery, communication, completion, and reviews. These rules govern development and academic delivery. Establishing these rules does not initiate a project phase or certify implementation or acceptance.

Use these references together:

1. [Project phases](references/project-phases.pdf): authoritative for current-semester scope, the exactly four delivery phases, their schedule, deliverables, and verification criteria.
2. [Project specification](references/project-specification.pdf): authoritative detail for requirements, architecture, data, security, and business rules, subject to the semester scope above.

Explicit user instructions establish the workflow and delivery contract recorded here. Where the PDFs conflict with each other, apply the phases document for semester scope and schedule. Where a contradiction remains within a document or a business rule is ambiguous, record the question with its source and seek resolution through a future `grill-with-docs` session. Do not silently choose a rule, treat an example as a fixed requirement, or present a proposal as an accepted decision.

The [README](../README.md) is the sole current-project-status entry point. It links the active approved contracts, execution records and stable release evidence; historical candidate/progress records retain their assembly-time meaning. The [approved development workflow](agents/development-workflow.md) governs authorization, autonomous execution, verification tiers and fresh-thread recovery. Neither entry point changes functional requirements or authorizes starting a phase.

## 2. Engineering workflow and readiness

Use the environment, agent, and ordered AI Hero Skills workflow defined in [AGENTS.md](../AGENTS.md). Apply the following completion conditions to its stages:

| Stage | Required outcome before advancing |
| --- | --- |
| `grill-with-docs` | Inspect relevant reference pages, challenge assumptions, identify scope and dependencies, and record answered and unanswered questions. Resolve questions that block the work being planned. |
| `to-spec` | Define the agreed behavior, scope exclusions, business rules, relevant security requirements, and verifiable acceptance criteria, with references to the source requirements and resolved decisions. |
| `to-tickets` | Produce bounded tasks with dependencies, acceptance criteria, and verification expectations. Include the documentation and delivery work required for the phase. |
| `implement` | Implement the defined scope and integrate frontend and backend. Execute appropriate verification and retain its real results. |
| `code-review` | Review against the agreed specification and engineering rules. Resolve findings affecting correctness, security, or acceptance before claiming completion. |
| `retro` | Record lessons, remaining work, and proposed process improvements after review. A retrospective does not itself authorize scope expansion or publication. |

Implementation readiness applies to the affected work: its requirements, dependencies, and acceptance criteria must be sufficiently defined to distinguish correct behavior from incorrect behavior. Unrelated open questions may remain recorded, but a blocking ambiguity must be resolved before dependent implementation starts. When evidence changes a requirement, return to the relevant earlier stage and update the specification and tasks.

Read recorded decisions before asking grouped consequential questions; resolve ordinary technical details autonomously. After the specification, acceptance criteria, technical plan and tickets are approved, one explicit implementation authorization covers eligible tickets and normal in-scope review/test corrections. Follow the workflow's independent review and escalation rules; approval is not required between routine tickets. Skill steps never override explicit authorization boundaries or required human delivery gates.

Read applicable skill instructions when executing a stage. If a required skill cannot be found or used, report the limitation rather than silently substituting a different workflow. Installed skills remain unchanged unless the user explicitly authorizes their modification. Skill availability does not authorize using Spec Kit, Claude Code, or another AI development agent.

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

## 10. Open decisions for a future grill-with-docs session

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
| D03 | Exactly when is escrow released, especially if a period ends without a delivered plan? What refund, dispute, commission, currency/rounding, and manual-settlement rules apply? | Specification p. 5 permits release after first delivery or period end; phases pp. 1, 3 emphasize holding funds until delivery. Several financial-policy values are unspecified. |
| D04 | Which physical tables belong in the semester MVP, and how is the 12-table ERD target reconciled with the detailed model? | Phases p. 3 names 12 tables; specification p. 5 groups more physical tables and includes location and progress entities. Map entities are excluded; other boundaries need agreement. |
| D05 | When will public coach listings, profiles, packages, initial coach approval, administrator bootstrapping, and the necessary frontend journeys be delivered? | Specification p. 2 and phases pp. 2–3 require these supporting capabilities, but prerequisite features are not fully allocated. The request/payment journey precedes the scheduled Phase 3 approval workflow. |
| D06 | Is final academic delivery on ۲۵ دی or in early بهمن? How does the institution map the stated dates to week 16? | Phases p. 1 says early Bahman; its p. 3 phase table ends on 25 Dey. The older specification p. 7 also has a superseded week-12 MVP target. |
| D07 | What are the exact state transitions, timeouts, cancellation permissions, capacity-reservation rules, renewal behavior, and outcomes when no plan is delivered? | Specification p. 3 provides principal paths and example deadlines, not a complete executable policy; phases pp. 3–4 require deterministic server-controlled transitions. |
| D08 | Is the purchase flow one package per engagement, or a multi-item cart? How are invoices and engagements related? | Phases p. 2 mentions a cart, while specification p. 5 centers the data model on an engagement with a selected package. |
| D09 | Are supplement programs, progress tracking/charts, in-person service options, and non-map city filters required this semester? When, if ever, are dual-role accounts included? | Specification pp. 1–2, 5, 8 includes or defers these features; phases pp. 1–3 emphasizes core coaching and exercise/nutrition. Only map/location-based discovery is explicitly excluded by the current scope. |
| D10 | What depth of chat attachments, delivery/read indicators, presence, typing, offline notifications, and plan-linked messages is required in Phase 3? | Specification pp. 3, 8 describes richer chat and staged additions; phases pp. 3–4 specifies core persistent, deduplicated, engagement-bound chat and reconnection verification. |
| D11 | What exact experience-score mappings and Bayesian parameters apply, including review-dimension aggregation, the global mean, and the empty/new-coach case? | Specification p. 4 defines weights and the Bayesian formula but leaves some mappings and parameter choices illustrative or incomplete. |
| D12 | Which assessment fields are required, optional, or service-dependent? What consent, deletion, retention, backup, and dispute-evidence policies apply? | Specification pp. 2, 5, 7 describes two-level assessments, permanent deletion, data minimization, and backups without fully reconciling their lifecycles. |
| D13 | What messages and sensitive files may administrators inspect during moderation or financial arbitration, and under which audit rules? | Specification p. 3 limits chat visibility to reported messages, while p. 5 refers to chat evidence for arbitration; phases p. 2 requires dispute handling and auditing. |
| D14 | How will access terminate immediately at engagement end when temporary signed URLs may already have been issued? | Specification pp. 2–3, 7 and phases pp. 2, 4 require short-lived file links and access termination; the exact enforcement mechanism is undefined. |
| D15 | Is authentication OTP-only or does it also support passwords? Which providers, expiry/retry rules, refresh-session policies, and bootstrap process apply? | Specification pp. 2, 5–7 and phases pp. 2–3 mention OTP, password hashes, JWT, and refresh cookies without a complete combined policy. |
| D16 | What verification thresholds, file limits, retention periods, deployment environments, recovery targets, and application language/RTL requirements are mandatory? How are demo accounts separated from production cleanup? | Specification pp. 3, 7–8 and phases p. 3 describe controls and demo/release requirements without all operational values. Persian RTL is mandatory for reports; the product's localization policy is not settled. |
| D17 | What qualification criteria, expiry handling, rejection/correction rules, and public-visibility changes apply to coach credentials? | Specification pp. 2, 4 and phases pp. 2–3 require verification and score recalculation; exact operational rules need agreement. |
| D18 | **Approved and implemented/verified within P1-006 on2026-11-22:** move only registration/login verification POSTs under `/api/v1/auth/session/`. Preserve cookie Path/security and Q27-A; atomically replace only the valid previous browser session, reject revoked access/refresh proofs, preserve failed-OTP/independent sessions and prevent stale response revival. | Owner explicitly approved the narrow route amendment after independent review/browser reproduction. Original conflict and exact scope: [D18](architecture/p1-006-session-contract-decision.md). No unrelated requirements or44 mappings change. |
| D19 | **CP1-01v1.0 implementation APPROVED2026-11-23:** replace public email OTP with Iranian-phone registration/login and real OTP disclosed only in controlled local synthetic demo. Disclosure is not proof of phone ownership. Preserve Admin email/password/TOTP/recovery, D18/Q27-A and existing data. | [CP1-01v0.1](specifications/phase-1-amendment-01-phone-ui-proposal.md). Canonical-number policy, identity/proof schema, legacy access consequence, dedicated demo isolation and deployed phone fail-closed behavior are approved subject to strict synthetic-only disclosure and real/unconfirmed-user cutover stop. Earlier public email choices are superseded in product direction, with baseline evidence retained. |
| D20 | **CP1-01v1.0 implementation APPROVED2026-11-23:** cohesive professional redesign of Persian RTL registration/login/completion/profile and Athlete/Coach dashboards using real data and the existing frontend architecture; no later-phase features. | [CP1-01v0.1](specifications/phase-1-amendment-01-phone-ui-proposal.md). Shared visual/accessibility patterns and integrated verification order approved; implementation must supply fresh phone/UI evidence.018/019must use a renewed candidate/report/acceptance package. EXT-01/EXT-02remain unresolved. |
| D21 | **APPROVED2026-11-24, v0.1.1 candidate:** bounded request-limit overrides only for the guarded local phone-demo (30s,10/100phone,120/1000IP), Redis-authoritative retry metadata, Persian feedback and host-only scoped request-counter inspection/reset. Preserve production/Admin limits and all OTP/session/data safeguards. | [Approved patch](specifications/phase-1-patch-011-demo-limits.md). Active-demo reset, commit/tag/push/deployment and Phase2 are not authorized; verify reset only in isolated tests. Baseline v0.1.0 tag/commit and historical immutable evidence remain unchanged. Local implementation/tests/review passed; actual results in docs/verification/v0.1.1/README.md. |

When a decision changes phase allocation or acceptance, update the affected specification, tasks, and acceptance checklist together. Keep a trace of the previous contradiction and the authorized resolution. Until resolved, label proposed behavior explicitly and avoid claims that the PDFs require a choice they do not make.

| D22 | **APPROVED 2026-11-24:** remove sample-phone membership restrictions only in the exact guarded local phone-demo; every valid Iranian mobile may receive a real displayed challenge. Both registration and login require explicit OTP entry. Use demo/test Persian copy and retain no-ownership disclosure. | [Prospective v0.1.2 amendment](specifications/phase-1-patch-012-demo-phone-usability.md), P1-025. Supersedes only D19 synthetic-number membership policy. Production phone auth remains unavailable; environment, OTP, rate, session and Admin boundaries remain. No commit/tag/deployment/Phase2 authorized. |

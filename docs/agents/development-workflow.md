# Approved academic development workflow

Approved by the owner following the [Phase 1 retrospective](../retrospectives/phase-1-retrospective.md), 2026-11-25. This guide defines process, not new functional requirements or authorization to begin a phase. [README.md](../../README.md#current-project-status) is the sole current-project-status entry point; [PROJECT_RULES.md](../PROJECT_RULES.md) retains the mandatory delivery contract.

## Authority and focused clarification

Read current status, relevant approved scope/decisions and the current authorization before asking questions. Explicit owner amendments supersede affected earlier decisions; retain earlier records as history. A missing ADR or old pending/candidate note does not reopen a documented approval. Distinguish confirmed requirements, proposals and assumptions.

Ask only consequential questions, grouping related decisions with recommendations, trade-offs and observable examples. Research repository/framework facts independently. Never ask the owner to repeat an already documented decision. Resolve ordinary technical implementation details within the approved contract autonomously.

| Decision | Responsibility |
| --- | --- |
| User-visible product rules or material scope/acceptance changes | Owner approval before dependent implementation. |
| Academic interpretation, schedule and professor acceptance | Owner-controlled; record actual authority without inventing values or approval. EXT-01/02 are unresolved qualifications, not technical Phase 2 blockers. |
| Significant architectural changes or security-boundary changes | Explain evidence/alternatives and obtain owner approval. Preserve the existing modular monolith and auth design absent such approval. |
| Ordinary implementation, approved-scope refactoring, fixture/test corrections and confirmed in-scope review fixes | Agent resolves autonomously under the implementation authorization. |

Specification, acceptance criteria, technical plan and ticket breakdown may be reviewed as one coherent packet once consequential decisions are clear. Keep their purposes distinct: behavior, proof, implementation/seams and bounded execution. Use links instead of copying common policy. Read actual installed skill instructions; if an invocation tool or required skill is unavailable, disclose the limitation and do not claim it ran. Do not modify installed/shared skills.

## Autonomous ticket loop

Start only after the phase's specifications, acceptance criteria, technical plan and tickets are approved **and one consolidated implementation authorization covers execution**. Such authorization covers normal work and corrections across the approved dependency frontier; it does not implicitly authorize Git, publication, deployment or destructive actions.

For each eligible ticket:

1. Read its complete scope, requirements, dependencies, completion criteria and relevant approved seams. Inspect current implementation and confirm actual prerequisite outcomes, not just readiness labels.
2. Mark implementation in progress. Implement the approved scope with the appropriate installed skills, using behavior-first TDD where applicable and real frontend/backend integration.
3. Execute affected verification and relevant security/authorization checks. Record actual failures, skips and limitations; fixture corrections do not waive product acceptance.
4. Perform independent code review against Standards and Spec using the installed review guidance. Give reviewers a fixed baseline, actual changed/untracked files, relevant requirements and known findings; a source review is not an executed test.
5. Fix confirmed in-scope findings autonomously and rerun affected checks. Obtain a fresh focused independent recheck for substantial security/state corrections. Routine small corrections need no new owner approval. If independent review is unavailable, record the limitation and use source-level review, but do not claim independence or silently waive a required independent-review completion gate.
6. Update relevant documentation, ticket evidence/status and the execution checkpoint. Mark complete only after actual ticket criteria are satisfied and required findings resolved. Do not accept unresolved Critical/High findings or required verification failures.
7. Continue automatically to the next eligible ticket in dependency order. At a vertical-slice boundary, record delivered features, actual integration results, review resolutions, documentation updates, risks and a short retrospective. Slice closure does not establish academic phase completion.

## Escalation and stopping

Stop dependent work and request owner input for:

- Material changes to approved product requirements or acceptance.
- Significant architectural changes or changes to security boundaries.
- Destructive operations or irreversible data changes.
- Genuine external blockers, including missing required access/credentials.
- Operations outside the existing authorization.
- Conflicting requirements that cannot be resolved from existing documents/approvals.

Record the active ticket, exact blocker, completed work, verification state, decision or operation required, affected services/data and next safe action. Continue independent authorized work when safe; do not proceed with a blocked dependent action. Ordinary implementation challenges, test fixes, refactoring and confirmed in-scope review corrections are not routine approval gates. Runtime/context limits require a truthful continuation checkpoint, not a false completion claim.

## Verification tiers

| Stage | Verification |
| --- | --- |
| Ordinary changes/tickets | Meaningful regression at the changed seam; affected unit/API/SQL/UI tests, relevant security/authorization checks, independent review, fixes and affected reruns. Use actual PostgreSQL for database behavior. Build/typecheck when affected. |
| Integration milestones | Applicable vertical-slice frontend/backend tests, constraints/migrations, important user journeys, role/ownership/IDOR negatives, responsive RTL states and relevant concurrency/failure paths. |
| Formal academic release | Comprehensive cumulative regressions, all prior delivered features, fresh/populated migration checks, production builds/typechecking, relevant real-browser/security checks, acceptance reconciliation, actual evidence and reproducibility/recoverability. Complete all PROJECT_RULES delivery gates. |
| Final checkpoint preparation | Verify source/artifact hashes and evidence applicability, targeted late corrections, hygiene/privacy, report/print/manual gates, data preservation and recovery. Do not rerun OTP-consuming demonstrations solely to commit an unchanged verified candidate. |

After a small change, rerun affected checks; broaden when changed risk, failures or uncertain applicability justify it. Keep comprehensive cumulative gates before formal delivery. Reuse earlier results only with explicit release/source identity and demonstrated applicability. Never add overlapping counts into a fictitious full-suite result.

Preserve PostgreSQL test isolation, marked test targets/roles, constraints, ownership/IDOR, concurrency, backend authorization, CSRF, session expiry/revocation, memory-only access JWTs, Administrator safeguards and demo/production boundaries. Preserve OTP expiry, single use and verification attempts. Do not substitute SQLite, weaken security, consume arbitrary live quotas or manipulate clocks/Redis to make tests pass.

Existing commands are defined in [frontend/package.json](../../frontend/package.json), [backend/pyproject.toml](../../backend/pyproject.toml) and the linked setup/evidence records. There is no newly added lint/CI command. Use existing test-target preparation and exact applicable Compose overlays from those records; do not guess a database target. Internal precommit verifiers may intentionally depend on a historical candidate HEAD and private operator context; distinguish them from content checks and public-clone reproducibility.

Evidence must identify command, date, environment, source/release, outcome and meaningful output. Prefer unused per-run paths and compact indexed summaries. Keep failed/partial runs explicit. Protect codes/tokens/MFA material from traces, DOM/error reports, screenshots and logs; use controlled nonsecret sentinels for reporter privacy tests. Never silently change immutable evidence. See the [documented diagnostic incident](../verification/cp1-01/cumulative/browser-privacy-incident.md).

## Docker and environment reliability

The [Phase 1 recovery assessment](../verification/cp1-01/recovery/README.md) observed a global OOM on a 2 GiB Hyper-V Docker VM. Memory pressure is supported as a contributor; the exact trigger of every control-API timeout is not proven. Do not relabel an inconclusive timeout as a confirmed daemon, WSL or container failure.

- Before expensive work, inspect available host/VM memory, disk, engine responsiveness, workspace sharing and expected project/test isolation using lightweight bounded probes. Avoid repeated requests against an unresponsive daemon.
- On constrained environments, serialize image builds, full PostgreSQL suites and heavy browsers. Start only required owned services; do not bulk-start historical stacks. Reuse unchanged images and source-matched evidence rather than rebuilding unrelated services.
- If temporary pauses of owned stateless applications are authorized and necessary, record the exact services and prior state; restore them afterward and check health. Do not stop unrelated workloads or data services merely to free capacity.
- Keep separate development/demo/test credentials, networks, databases and volumes. Preserve accounts, sessions, counters, private files and external backups. Test guards must fail closed on an incorrect target.
- Engine/Desktop/WSL/host restarts, resource-setting changes and other disruptive recovery need explicit covering approval. Never prune/reset/delete volumes, recreate private secrets, force-remove workloads, or use Redis FLUSHALL/FLUSHDB as a workaround.

These are operating rules, not changes to Compose/runtime configuration. No current Docker health or quota availability is inferred from historical records.

## Current status, checkpoints and fresh-thread recovery

Maintain the README's current-status section as the one top-level authority. It links the active approved contract and the phase execution checkpoint. The execution checkpoint is the detailed running record, not a second competing project-status page; label historical sections and preserve prior release evidence. Do not append another section called “current” after each resume.

A current execution checkpoint should contain last completed/current ticket, current authorization/contract links, actual prerequisites, source/evidence identity, executed checks/results, review findings, blocker/dependency and next eligible action. Link older detail. Update on ticket/slice closure and before a context/runtime stop. Separate implementation completion, technical phase delivery, human report review and professor acceptance.

In a fresh thread, recover context in this order:

1. Read [AGENTS.md](../../AGENTS.md), [README status](../../README.md#current-project-status), [PROJECT_RULES](../PROJECT_RULES.md) and this workflow; inspect actual Git status/branch/refs without assuming recorded identities are current. Identify the owner's latest authorization before acting.
2. Read the relevant semester scope and approved architecture/decision links from the README. For the Phase 1 baseline, use its specification, acceptance, technical plan and later amendment links together; do not reopen Q27-A or obsolete email/allowlist choices.
3. Consult the [Phase 1 release checkpoint](../releases/phase-1-v0.1.3-git-checkpoint.md), [retrospective](../retrospectives/phase-1-retrospective.md) and relevant current execution checkpoint. For this handoff, the [Phase 1 progress record](../implementation/phase-1-progress.md) is history; no Phase 2 checkpoint/tickets are established by this task.
4. Read the next authorized ticket and only the source, review/evidence index and decisions needed for its prerequisites or risk. Inspect deeper logs/screenshots/history when a concrete question requires them. Do not preload every conversation, test artifact or old report.
5. Summarize baseline, authorized action, unresolved consequential decisions, known limitations and next verification. If Phase 2 definition is separately authorized, begin focused clarification then; this process update authorizes no such work.

Use focused searches, bounded UTF-8 reads and batched independent calls; keep dependencies and mutations sequential. A concise handoff plus primary-source links is preferable to repeated full history dumps.

## Incremental academic delivery

Maintain evidence and documentation at the same time as implementation:

- At ticket closure, map each affected acceptance clause to the delivered behavior, actual tests/reviews and source identity. Note required SRS/API/schema/migration/diagram/demo/report changes and any remaining manual check.
- At slice integration, update those affected documents and diagrams, verify rendered meaning, record real important UI states and capture secret-free screenshots from the integrated application. Reuse the existing Hamghadam design system; preview major new journeys early without requiring approval of every ordinary visual detail.
- Before the phase release, reconcile all clauses, regenerate the cumulative report from verified inputs, reproduce setup/demo, verify offline Persian RTL/mixed LTR and print, and obtain required human review. Freeze the exact reviewed pair; identify later derivatives/supplements explicitly. Do not reconstruct evidence from prose or treat old email tests as proof of phone behavior.

Every formal phase delivery retains runnable integrated frontend/backend; prior functionality; updated SRS/technical/API documentation; database documentation and diagrams; real test/review evidence; reproducible professor demonstration; actual screenshots; a professional self-contained Persian RTL HTML report; print-ready PDF where required; acceptance reconciliation; and a verified stable source/artifact checkpoint. The eight deliverables and all gates in PROJECT_RULES remain mandatory. Routine development commits do not require a full PDF release ceremony.

## Git and release workflow

For each subsequent academic phase, use a dedicated development branch and prefer smaller meaningful commits at coherent verified milestones. This standing strategy **does not itself authorize branch creation or commits**. Obtain explicit Git authorization covering those operations; a consolidated implementation grant alone is insufficient unless it explicitly includes them.

Preserve existing stable tags. Create annotated tags for cumulatively verified academic releases and verified external recovery checkpoints at important releases, once authorized. Allowlist intended branch/release refs in delivery bundles/publication; exclude T3 runtime refs, runtime secrets, databases and backups from repository uploads. Verify manifest hashes against the correct release snapshot and recover files into a new unused destination. A source bundle is not a private-data backup.

Do not rewrite published history, replace stable tags, push, publish or deploy without explicit covering authorization. Publishing is separate from technical delivery; verify remote branch SHA and annotated tag object/peeled target independently when publication is authorized. Preserve technical-versus-professor acceptance distinctions.

## Deferred work and authorization boundary

CI/GitHub Actions, new lint tools/dependencies, branch protection/settings, shared/global skill edits, enterprise infrastructure and architectural/auth/UI redesign are not implemented by this process task. Public publication, the incomplete historical privacy audit and licensing/metadata choices remain owner-managed follow-ups. They do not block authorized local technical work. EXT-01/02 remain academic qualifications, with no invented count/date or professor acceptance.

This update implements retrospective R01–R11 process/documentation practices and the approved future R12 Git strategy. R13 CI, R14 tooling and R16 collaboration/settings/license work are deferred; R15 is documented as a separate owner publication responsibility, not executed. R17/R18 safeguards remain in force. The retrospective stays an unchanged historical proposal/evidence source; this owner-approved guide is the operational instruction.

Current task-specific authority is recorded in the README and the owner's latest instruction. This guide alone authorizes neither Git mutations nor a new phase. The approved documentation checkpoint and local `phase-2` branch preparation do not authorize Phase 2 requirements, planning, tickets or implementation.

# Approved academic development workflow

Approved after the [Phase 1 retrospective](../retrospectives/phase-1-retrospective.md), 2026-11-25, and refined by the owner's approval of the five [Phase 2 improvement areas](../retrospectives/phase-2-retrospective.md), 2026-12-14. This guide governs execution methods; it changes no product guarantee, acceptance criterion or delivery obligation and grants no phase start or Git authority. [README.md](../../README.md#current-project-status) is the sole status entry; [PROJECT_RULES.md](../PROJECT_RULES.md) defines the delivery contract.

## Authority and focused clarification

Read current status, relevant approved scope/decisions and the current authorization before asking questions. Explicit owner amendments supersede affected earlier decisions; retain earlier records as history. A missing ADR or old pending/candidate note does not reopen a documented approval. Distinguish confirmed requirements, proposals and assumptions.

Ask only consequential questions, grouping related decisions with recommendations, trade-offs and observable examples. Research repository/framework facts independently. Never ask the owner to repeat an already documented decision. Resolve ordinary technical implementation details within the approved contract autonomously.

| Decision | Responsibility |
| --- | --- |
| User-visible product rules or material scope/acceptance changes | Owner approval before dependent implementation. |
| Academic interpretation, schedule and professor acceptance | Owner-controlled; record actual authority without inventing values or approval. EXT-01/02 are unresolved qualifications, not technical Phase 2 blockers. |
| Significant architectural changes or security-boundary changes | Explain evidence/alternatives and obtain owner approval. Preserve the existing modular monolith and auth design absent such approval. |
| Ordinary implementation, approved-scope refactoring, fixture/test corrections and confirmed in-scope review fixes | Agent resolves autonomously under the implementation authorization. |

Prepare specification, acceptance criteria, a concise technical plan and tickets as one coherent approval packet once consequential decisions are clear. Preserve their distinct purposes and traceability; link shared decisions instead of duplicating policy. Resolve ordinary technical details autonomously. Reopen only the affected decision when a real contradiction or material change appears; reviewing a packet does not skip any readiness or approval gate.

Read actual installed skill instructions; if an invocation tool or required skill is unavailable, disclose the limitation and do not claim it ran. Do not modify installed/shared skills.

## Simplicity and bounded dependency evaluation

Use existing modules, ordinary services/transactions and the smallest mechanism that meets approved observable behavior. Prioritize a working Persian RTL journey with real data and reproducible setup. A new abstraction, distributed component or operational guarantee needs a concrete approved requirement; anticipated commercial scale alone is insufficient. CP2-01's approved limits remain specific to its contract, not permission to weaken another guarantee.

Before making the critical path depend on a new external service:

1. Record the required operations, supported local environment, artifact/license/source availability and a small evaluation scope with a stopping condition. Choose a bounded effort within the authorized task, not an invented academic deadline.
2. Exercise the minimum representative supported API path and relevant isolation using existing tools. Record artifact identity, normal compatibility, installation/recovery prerequisites, known material advisories and license/provenance limits. Keep functional proof distinct from adoption approval, security certification and professor acceptance.
3. Finish with either evidence that the stated criteria passed within explicit limits, or an exact blocker/decision/next action. At the stopping condition or repeated external failure, stop that evaluation and continue eligible independent work. Do not loop through new builds/probes or expand into specialized research/source builds without demonstrated need and covering authority.

This boundary never permits an unsuitable dependency, missing mandatory test or unresolved material security finding to pass. Substituting a named required technology or changing an architectural/security boundary still follows the owner-decision rules above.

## Autonomous ticket loop

Start only after the phase's specifications, acceptance criteria, technical plan and tickets are approved **and one consolidated implementation authorization covers execution**. Such authorization covers normal work and corrections across the approved dependency frontier; it does not implicitly authorize Git, publication, deployment or destructive actions.

For each eligible ticket:

1. Read its complete scope, requirements, dependencies, completion criteria and relevant approved seams. Inspect current implementation and confirm actual prerequisite outcomes, not just readiness labels.
2. Mark implementation in progress. Complete a small working user journey with the existing UI/backend before adding general abstractions; use the installed skills and behavior-first TDD at applicable seams.
3. Execute affected verification and relevant security/authorization checks. Record actual failures, skips and limitations; fixture corrections do not waive product acceptance.
4. Perform independent Standards and Spec review using the installed guidance. A small related group of eligible tickets may share one fixed-baseline review that explicitly covers each ticket's scope, evidence and changes. Preserve ticket IDs/dependency eligibility and close each only after its required verification/review/corrections pass; grouping never waives predecessor checks or independent coverage. A source review is not an executed test.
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

Serialize runners sharing a disposable PostgreSQL target. Plan OTP-consuming browser runs around actual quota/retry limits; fixture or environment failures require diagnosis, not another overlapping full run. Select meaningful behavior/security regressions at the changed seam; avoid tests that merely mirror implementation or add coverage without checking a required outcome.

Preserve PostgreSQL test isolation, marked test targets/roles, constraints, ownership/IDOR, concurrency, backend authorization, CSRF, session expiry/revocation, memory-only access JWTs, Administrator safeguards and demo/production boundaries. Preserve OTP expiry, single use and verification attempts. Do not substitute SQLite, weaken security, consume arbitrary live quotas or manipulate clocks/Redis to make tests pass.

Existing commands are defined in [frontend/package.json](../../frontend/package.json), [backend/pyproject.toml](../../backend/pyproject.toml) and the linked setup/evidence records. There is no newly added lint/CI command. Use existing test-target preparation and exact applicable Compose overlays from those records; do not guess a database target. Internal precommit verifiers may intentionally depend on a historical candidate HEAD and private operator context; distinguish them from content checks and public-clone reproducibility.

Prefer a small deterministic check for repeated mechanical mistakes such as UTF-8 handling, command paths, broken evidence links or missing report content. Reuse existing commands before proposing new tooling. Installing a lightweight local guard/hook needs covering authorization; keep expensive PostgreSQL/browser suites at their verification tier rather than every commit. This process update installs no hook, linter, dependency or CI configuration.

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

Maintain one active status block in README and one concise execution checkpoint linked to it. Link detailed evidence rather than copying history; a ticket/evidence index records command, source, outcome and limitations once. Label and preserve historical material; do not create competing “current” summaries or duplicate the full contract/acceptance ledger at every routine step.

A current execution checkpoint should contain last completed/current ticket, current authorization/contract links, actual prerequisites, source/evidence identity, executed checks/results, review findings, blocker/dependency and next eligible action. Link older detail. Update on ticket/slice closure and before a context/runtime stop. Separate implementation completion, technical phase delivery, human report review and professor acceptance.

In a fresh thread, recover context in this order:

1. Read [AGENTS.md](../../AGENTS.md), [README status](../../README.md#current-project-status), [PROJECT_RULES](../PROJECT_RULES.md) and this workflow; inspect actual Git status/branch/refs without assuming recorded identities are current. Identify the owner's latest authorization before acting.
2. Read the relevant semester scope and approved architecture/decision links from the README. For the Phase 1 baseline, use its specification, acceptance, technical plan and later amendment links together; do not reopen Q27-A or obsolete email/allowlist choices.
3. Follow README to the latest delivered release, approved amendments, relevant retrospective and active execution checkpoint. Consult older phase evidence only for a concrete prerequisite or regression; a dated phase-start hold is not a new decision.
4. Read the next authorized ticket and only the source, review/evidence index and decisions needed for its prerequisites or risk. Inspect deeper logs/screenshots/history when a concrete question requires them. Do not preload every conversation, test artifact or old report.
5. Summarize baseline, authorized action, remaining consequential decisions and next verification. Resume within the existing grant without asking for routine permission again; if no phase/task start is authorized, stop at that boundary.

Use focused searches, bounded UTF-8 reads and batched independent calls; keep dependencies and mutations sequential. A concise handoff plus primary-source links is preferable to repeated full history dumps.

## Incremental academic delivery

Maintain evidence and documentation at the same time as implementation:

- At ticket closure, map each affected acceptance clause to the delivered behavior, actual tests/reviews and source identity. Note required SRS/API/schema/migration/diagram/demo/report changes and any remaining manual check.
- At slice integration, update those affected documents and diagrams, verify rendered meaning, record real important UI states and capture secret-free screenshots from the integrated application. Reuse the existing Hamghadam design system; preview major new journeys early without requiring approval of every ordinary visual detail.
- During an authorized delivery increment, inspect a representative report section, real screenshot/caption, actual architecture/ERD/lifecycle diagram and printed page early. Check Persian/LTR readability, natural pagination, copyable HTML commands and API/setup/test reproduction content before final assembly. A preview is not phase acceptance or an extra owner approval gate.
- Before release, reconcile all clauses and assemble the cumulative report from verified inputs; reproduce setup/demo, verify offline/print and obtain required human review. Freeze the exact approved HTML/PDF pair. Subsequent changes require a newly identified pair and applicable renewed review; never regenerate a frozen pair merely to update status. Separate final release records explain historical candidate labels. Do not reconstruct evidence from prose or treat old email tests as proof of phone behavior.

Every formal phase delivery retains runnable integrated frontend/backend; prior functionality; updated SRS/technical/API documentation; database documentation and diagrams; real test/review evidence; reproducible professor demonstration; actual screenshots; a professional self-contained Persian RTL HTML report; print-ready PDF where required; acceptance reconciliation; and a verified stable source/artifact checkpoint. The eight deliverables and all gates in PROJECT_RULES remain mandatory. Routine development commits do not require a full PDF release ceremony.

## Git and release workflow

For each subsequent academic phase, use a dedicated development branch and prefer smaller meaningful commits at coherent verified milestones. This standing strategy **does not itself authorize branch creation or commits**. Obtain explicit Git authorization covering those operations; a consolidated implementation grant alone is insufficient unless it explicitly includes them.

Preserve existing stable tags. Create annotated tags for cumulatively verified academic releases and verified external recovery checkpoints at important releases, once authorized. Allowlist intended branch/release refs in delivery bundles/publication; exclude T3 runtime refs, runtime secrets, databases and backups from repository uploads. Verify manifest hashes against the correct release snapshot and recover files into a new unused destination. A source bundle is not a private-data backup.

Frozen report input hashes bind their identified release snapshot. Later authorized process-document changes may advance branch HEAD; verify old inputs against the original tag/commit, preserving the original manifests and artifacts rather than rewriting their hashes.

Do not rewrite published history, replace stable tags, push, publish or deploy without explicit covering authorization. Publishing is separate from technical delivery; verify remote branch SHA and annotated tag object/peeled target independently when publication is authorized. Preserve technical-versus-professor acceptance distinctions.

## Deferred work and authorization boundary

CI/GitHub Actions, new lint tools/dependencies, branch protection/settings, shared/global skill edits, enterprise infrastructure and architectural/auth/UI redesign are not implemented by this process task. Public publication, the incomplete historical privacy audit and licensing/metadata choices remain owner-managed follow-ups. They do not block authorized local technical work. EXT-01/02 remain academic qualifications, with no invented count/date or professor acceptance.

The retrospective records explain the approved process changes; this guide is the execution reference. Historical grant/hold statements keep their dated scope. Current task authority comes from README and the owner's latest instruction. The Phase2 retrospective approval authorizes this documentation-only refinement and one local commit on phase-2; it does not authorize a phase-3 branch, planning or implementation. Any future work requires its own covering grant.

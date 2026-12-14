# Hamghadam — Fitness Coaching Platform

Hamghadam is a university fitness-coaching project with a Persian RTL interface. Phase 1 delivers real account, profile and authentication journeys through an integrated Next.js frontend and Django backend. Current Phase2 work adds real Coach discovery, professional profiles, service packages, capacity, consented initial engagement requests and Coach response/frozen invoices, verified Mock finance, full-refund obligations, funded closure, consent withdrawal and real Mock checkout/atomic activation and financial history/recovery; program and communication features remain future work. The current dashboards use genuine account data without fabricated statistics.

**2026-12-14 release authority:** P2-028 local commits/annotatedtag/sourcebundle/recovery authorized and in progress; [release protocol](docs/releases/phase-2-v0.2.0-git-checkpoint.md). Earlier STOP028 notes below are the pre-authorization checkpoint. No merge/push/deploy/Phase3 authorized.

## Current project status

**This README is the authoritative entry point for current project state.** Approved specifications define behavior; the linked execution checkpoints and immutable release records provide detailed evidence. Older candidate statements retain their historical meaning and do not override this status.

| Item | Current state / authoritative detail |
| --- | --- |
| Stable local release | **v0.1.3**, release commit `ae1e38f4ba46230f8f7dccc39582d675681db106`; documentation/development branches may advance beyond it. Verify actual Git state before work. Annotated v0.1.0–v0.1.3 checkpoints are preserved. |
| Academic phase | Phase1 technical delivery/retrospective complete with26 completed tickets. Phase2 Q01–Q17, specifications, acceptance, technical design and ADR0005–0008 are approved. The owner approved all28 ticket sizes/boundaries/dependencies/classifications/milestones; [28 individual local tickets](.scratch/phase-2/README.md) are published. **CP2-01 v0.2.1 C01-C07 and both C07 corrections finally approved; independent Phase2 implementation resumed. P2-001 through P2-027 complete;27 tickets complete. Owner approved exact29page report2026-12-13; final reconciliation97passed/AC098pending. STOPP2-028 for separate release authorization; Phase2 remains incomplete/stablev0.2.0 not established.** |
| Phase1 acceptance | [44-set reconciliation](docs/verification/p1-019/acceptance-reconciliation.md): 42 technical passes plus two technically verified sets with academic qualifications. Patch evidence supplements the baseline; this is not professor acceptance. |
| Architecture | Approved Django/DRF + Next.js modular monolith; PostgreSQL authority, Redis abuse counters and Caddy shared origin. [Architecture](docs/architecture/phase-1-delivered-architecture.md) is read with the later amendments below. |
| Process checkpoint | The owner approved the retrospective/process improvements and authorized the six-file documentation commit on `main`, then local `phase-2` branch creation from it. Actual commit/branch identities and completion are verified from Git. [Development workflow](docs/agents/development-workflow.md). |
| Handoff boundary / next stage | Owner-approved CP2-01 implementation resumption; [amendment](docs/specifications/phase-2-amendment-01-academic-simplification.md) and [C07 correction checks](docs/verification/phase-2-cp2-01-c07-corrections.md) record the approved amended contract; [v0.2 checks](docs/verification/phase-2-cp2-01-contract-review.md) remain historical evidence. Eligible code/migration/runtime/dependency work is authorized; final release operations remain separately gated. PG/Redis foundation P2-001 is structurally independent of storage; [SILO adoption ADR0010](docs/adr/0010-proposed-silo-academic-storage.md) is owner-approved; P2-004 reviewed foundation complete;026approved/027complete; STOP028 separate release authority. EXT-03 professor confirmation remains open;024 clean pinned cached-artifact fresh-volume installation passed (no fresh registry pull/signature/attestation claim).026ownerartifactgate complete;028releasegate remains. [Recovery checkpoint](docs/implementation/phase-2-progress.md). |
| Academic qualifications | EXT-01 (table interpretation) and EXT-02 (schedule) remain owner-controlled and unresolved. They **do not block Phase 2 technical development**. No table target, deadline or professor approval is invented. |
| Public repository | Intended public repository: [hatef97/fitness-coaching-platform](https://github.com/hatef97/fitness-coaching-platform). Successful publication is not certified here; publication and the incomplete historical privacy audit remain separate owner-managed follow-ups. |

**Exact P2-026 pair approved2026-12-13:** [Persian HTML](docs/reports/phase-2-professor-report.html), [29-page A4 PDF](docs/reports/phase-2-professor-report-print.pdf), [approval and exact identities](docs/verification/p2-026/owner-approval.json). These files and inputs are frozen. Their embedded95/3 narrative is the approved assembly-time snapshot; [P2-027 acceptance supplement](docs/verification/p2-027/acceptance-reconciliation.md) records later status. No stablev0.2.0/professor acceptance or release authority is inferred.

**Final candidate handoff:** [97/98 reconciliation and retained qualifications](docs/verification/p2-027/acceptance-reconciliation.md), [full source/artifact worktree manifest](docs/releases/phase-2-v0.2.0-candidate.json), [proposed v0.2.0 checkpoint/recovery procedure](docs/releases/phase-2-v0.2.0-checkpoint-proposal.md). Actual HEAD remains `dd9a96cf9e1458e7e60932f5e8bc2c72f71c1c1b` with uncommitted report/dossier changes; no final commit/tag/recovery/push/deploy. Docker is currently unavailable; recorded executed evidence is source-qualified, not a new live-health claim. EXT-01/02/03 and missing academic metadata remain explicit.

### Current contracts and context

**Cumulative Phase2 candidate demonstration:** use the [current complete setup and professor journey](docs/demo/phase-2-professor-demonstration.md), [delivered SRS](docs/specifications/phase-2-srs-delivered.md), [delivered architecture](docs/architecture/phase-2-delivered-architecture.md), [full actual32-table physical ERD](docs/database/phase-2-physical-erd.md), [actual API/OpenAPI](docs/api/phase-2-delivered-contract.md) and [P2-024 executed evidence](docs/verification/p2-024/README.md). The older quick-start below is preserved for the stable Phase1 release; it does not enable the new Phase2 storage/worker overlay. Current Phase2 remains a candidate; report approval is recorded, final reconciliation is complete and the mandatory release gate remains pending.

Read the relevant approved contract rather than repeating an already documented decision:

| Need | Entry point |
| --- | --- |
| Delivery rules and semester references | [PROJECT_RULES](docs/PROJECT_RULES.md), [phase reference](docs/references/project-phases.pdf), [detailed reference](docs/references/project-specification.pdf) |
| Phase 1 scope and acceptance | [Specification](docs/specifications/phase-1-specification.md), [acceptance checklist](docs/specifications/phase-1-acceptance-checklist.md), [technical plan / G1–G6 and Q27-A](docs/specifications/phase-1-technical-plan.md), [SRS v1.1](docs/specifications/phase-1-srs-v1.1.md) |
| Phase 2 contract / approved CP2-01 | [CP2-01 v0.2.1 C07 corrections](docs/specifications/phase-2-amendment-01-academic-simplification.md), [Approved Q01–Q17](docs/requirements/phase-2-clarification.md), [approved reconciliation](docs/requirements/phase-2-reconciliation.md), [specification](docs/specifications/phase-2-specification.md), [acceptance contract](docs/specifications/phase-2-acceptance-checklist.md), [specification review](docs/verification/phase-2-specification-review.md), [proposed technical plan](docs/specifications/phase-2-technical-plan.md), [proposed schema/ERD](docs/database/phase-2-proposed-schema.md), [proposed API](docs/api/phase-2-proposed-contract.md), [98-set design coverage](docs/verification/phase-2-technical-coverage.md), [technical-plan review](docs/verification/phase-2-technical-plan-review.md) |
| Approved amendments | [D18 session replacement](docs/architecture/p1-006-session-contract-decision.md), [CP1-01 phone/UI](docs/specifications/phase-1-amendment-01-phone-ui-proposal.md), [v0.1.1 limits/retry](docs/specifications/phase-1-patch-011-demo-limits.md), [v0.1.2 phone usability](docs/specifications/phase-1-patch-012-demo-phone-usability.md), [v0.1.3 navigation](docs/specifications/phase-1-patch-013-auth-navigation.md) |
| Tickets and execution history | [Tracker instructions](docs/agents/issue-tracker.md), [26 permanent Phase 1 tickets](.scratch/phase-1/issues/), [Phase 1 implementation checkpoint/history](docs/implementation/phase-1-progress.md) |
| Phase 2 tickets and recovery | [Complete published index / dependency graph](.scratch/phase-2/README.md), [approved breakdown preserved as history](.scratch/phase-2/breakdown-proposal.md), [requirement/AC/story ownership](.scratch/phase-2/coverage.md), [initial progress and handoff](docs/implementation/phase-2-progress.md), [independent decomposition review](docs/verification/phase-2-ticket-decomposition-review.md), [publication verification](docs/verification/phase-2-ticket-publication.md).P2-001 through P2-027 complete,1not-started(P2-028humanreleasegate),0in-progress,0blocked,27complete; consolidated implementation resumed under CP2-01 v0.2.1. |
| Implementation and API/database detail | [Architecture](docs/architecture/phase-1-delivered-architecture.md), [API/OpenAPI contract](docs/api/phase-1-contract.md), [actual physical ERD](docs/database/phase-1-physical-erd.md), [separate planned conceptual ERD](docs/database/phase-1-planned-conceptual-erd.md) |
| Execution, recovery and lessons | [Development workflow and fresh-thread procedure](docs/agents/development-workflow.md), [Phase 1 retrospective](docs/retrospectives/phase-1-retrospective.md) |

The amendments are ordered: public email authentication is historical; CP1-01 introduced guarded phone-demo authentication, and v0.1.2 removed sample-number membership as an authentication requirement **only in that guarded demo**. v0.1.3 added authentication-aware navigation. Older setup/architecture prose about allowlisted-only authentication is superseded by these approved contracts. No functional requirement is changed by this documentation cleanup.

## Phase 1 capabilities

- Phone registration and login with explicit entry of a real expiring, single-use OTP in the isolated demo; canonical Iranian-number validation and database uniqueness.
- Mandatory profile completion, profile viewing and name editing, separate Athlete/Coach dashboards, responsive Persian RTL navigation and accessible feedback states.
- Memory-only access JWTs, narrowly scoped HttpOnly refresh cookies, CSRF protection, PostgreSQL-authoritative revocation and previous-browser-session replacement, reload and cross-tab handling.
- Independent Administrator password/TOTP authentication, controlled enrollment, emergency recovery codes, operator-controlled recovery and auditing.
- Versioned migrations, API documentation, SRS/UML/ERDs, real verification evidence and offline academic reports.

## Technology stack

| Layer | Implementation |
| --- | --- |
| Frontend | Next.js, React, TypeScript, CSS Modules, locally served Vazirmatn |
| Backend | Django, Django REST Framework, Uvicorn; modular Django apps |
| Data and abuse controls | PostgreSQL and Redis; no SQLite substitution for database verification |
| Local infrastructure | Docker Compose, Caddy shared origin; retained Mailpit/worker for historical email support, not SMS delivery |
| Verification | pytest/pytest-django, Vitest, Playwright, TypeScript and production builds |

Exact dependencies are locked in [backend/uv.lock](backend/uv.lock) and [frontend/package-lock.json](frontend/package-lock.json); container runtimes are pinned in the Dockerfiles.

## Prerequisites

- Windows PowerShell for the documented host commands; Linux-container Docker Desktop/Compose v2 with workspace sharing and a responsive engine.
- Node.js for preparation/frontend tooling, and uv with Python 3.14 for backend/operator tools. The container Dockerfiles pin Node 24.22.3 and Python 3.14.10; historical verification also records its actual host versions.
- Initial network access for dependencies/images, sufficient disk/memory, and free loopback port **8087**. Reading the embedded academic report requires no running application or network.
- Preserve existing `.local` credentials and volumes. A fresh source copy does not contain private configuration or application data. On the observed 2 GiB Docker VM, serialize heavy operations and do not start historical stacks unnecessarily.

## Quick start

Run PowerShell commands from the repository root. Commands below are checked against the existing preparation scripts, Compose files and setup documentation; they were not executed as part of this process-only update.

**First setup:** follow [the complete preparation and migration sequence](docs/demo/phase-1-phone-professor-demonstration.md#prepare-a-fresh-or-preserved-local-profile), including locked dependencies, `node scripts/prepare-local.mjs phone-demo`, private Administrator fixture preparation, image builds, additive migrations and controlled provisioning. Use its complete sequence on a fresh installation; the short resume commands below do not initialize a database or Administrator. Preserve existing private files and do not repeat recovery/provisioning merely to restart an existing demo. Read the current amendments above alongside historical candidate labels in that guide.

**Resume an already prepared v0.1.3 demo:**

```powershell
$FcpDemoArgs = @('--env-file', '.local/phone-demo/compose.env', '-f', 'infra/compose.yaml', '-f', 'infra/compose.phone-demo.yaml', '-f', 'infra/compose.admin.yaml', '-f', 'infra/compose.phone-admin.yaml')
docker compose @FcpDemoArgs config --quiet
docker compose @FcpDemoArgs up -d backend frontend mail-worker gateway
docker compose @FcpDemoArgs ps
```

Stop on a failed command. `up` may recreate application containers if their configuration/image changed; it preserves named volumes. This is a local operator procedure, not permission for an agent to interrupt services outside its task authorization. The resume path assumes images/private state already correspond to the release. Rebuild only affected images after an authorized source change, using the detailed guide.

Open **http://localhost:8087**. A guest can register or sign in; authenticated users reach their role dashboard or mandatory completion page. Use deliberately synthetic data. Register an unused valid test number with the chosen role, request a code, explicitly enter the displayed code and complete the name. After logout, use sign-in and enter a newly requested OTP. Administrator setup/login is independent; never publish its private fixture/access files.

Read-only quota inspection, once the exact local demo is running and the locked backend environment is installed:

```powershell
uv run --project backend --frozen python scripts/manage-phone-demo-otp-limits.py inspect
```

For rate-limit waits and deliberate operator-only reset procedures, read the [OTP operator guide](docs/setup/v0.1.1-demo-otp-limits.md). No active reset is authorized by this README. Never clear Redis, change namespaces/peppers or switch peers to evade limits.

### Demo authentication boundary

Only the explicitly enabled, guarded local phone-demo accepts any syntactically valid Iranian mobile in `09xxxxxxxxx` or `+989xxxxxxxxx` form, including Persian/English digits, normalized to canonical E.164. The real OTP is shown beneath the verification form as **تست برای نسخه دمو**; both registration and login require the user to enter it. No SMS is sent and this **does not prove phone ownership**.

Production phone authentication remains unavailable pending an approved genuine SMS/ownership mechanism. Do not expose the demo through a public address/tunnel or use real personal data. Codes, tokens, passwords, MFA/recovery material and private runtime files must never enter screenshots, logs, reports or Git. Existing expiry, single-use, attempt, rate, CSRF, session and Administrator safeguards remain in force.

## Repository structure

```text
backend/                 Django modules, migrations, tests and locked dependencies
frontend/                Next.js application, CSS Modules and frontend tests
infra/                   Compose profiles, Caddy and PostgreSQL initialization
tests/e2e/               Integrated browser journeys and guarded fixture helpers
scripts/                 Preparation, verification, reporting and operator tools
docs/                    Specifications, decisions, setup, evidence and reports
.scratch/phase-1/issues/  Permanent Phase 1 ticket records
.scratch/phase-2/issues/  Permanent approved Phase 2 tickets; execution needs separate authorization
.agents/skills/          Installed project engineering skills
.local/                  Ignored private runtime state; never publish
```

## Verification, reports and releases

Use the [approved verification tiers](docs/agents/development-workflow.md#verification-tiers). Actual v0.1.3 records report **571 PostgreSQL/backend, 141 host, 83 frontend unit and 13 Chromium tests**, plus production type/build success. Suites overlap; these are recorded results, not reruns or a claim of exhaustive coverage. [Verification and review limitations](docs/verification/v0.1.3/README.md) remain explicit.

- [v0.1.3 checkpoint](docs/releases/phase-1-v0.1.3-git-checkpoint.md), [candidate assembly manifest](docs/releases/phase-1-v0.1.3-candidate.json), [historical release index](docs/releases/README.md).
- Stable release history: v0.1.0 technical delivery; v0.1.1 demo OTP usability; v0.1.2 demo phone usability; v0.1.3 authentication navigation. Assembly-time candidate wording/flags in historical records are preserved; actual tags identify established checkpoints.
- [Final acceptance](docs/releases/phase-1-acceptance.json), [base delivery evidence](docs/verification/p1-019/README.md), [patch evidence](docs/verification/v0.1.3/README.md). Validate each historical manifest against its own tagged snapshot, not files changed by later patches or this documentation work. Internal precommit verifiers are not generic public-clone setup checks.
- [Self-contained Persian HTML report](docs/reports/phase-1-professor-report.html), [final 47-page print PDF](docs/verification/p1-019/final-offline-report/phase-1-professor-report-print.pdf), [immutable human-approved 46-page pair](docs/reports/archive/cp1-01-human-approved-20261124/), [human approval record](docs/verification/cp1-01/cumulative/human-review.json). The base report and subsequent patch supplements are versioned evidence; no new human/professor approval is implied.

The required cumulative academic delivery contract remains intact. Process improvements do not authorize Git operations, modify old release artifacts, start the next phase or claim production readiness. The owner handles public publication, privacy/licensing decisions and academic qualifications separately.

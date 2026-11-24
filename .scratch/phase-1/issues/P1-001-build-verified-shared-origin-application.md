# P1-001: Run a build-verified shared-origin application

**ID:** P1-001
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-00
**Implementation status:** complete
**Blocked by:** None (no ticket dependency; execution still requires explicit user authorization).
**Recommended execution position:** 1 of 19
**Execution authorization:** The owner explicitly authorized P1-001 implementation only. P1-002 and later work, commits, tags, pushes, deployment and release remain unauthorized.
**Implementation evidence:** Foundation source/configuration created; see [architecture](../../../docs/architecture/p1-001-foundation.md).
**Execution evidence:** Foundation verification completed: 28 backend tests, 6 frontend unit tests and 7 real browser tests per development/demo/test environment passed. See [verification](../../../docs/verification/p1-001/README.md) for exact scope, outputs and limitations.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Make the approved stack runnable through one browser-facing origin: a Persian RTL Next.js application shell obtains real Django CSRF bootstrap material through Caddy. Establish the four-app Modular Monolith boundaries and private PostgreSQL, Redis and local Mailpit services without claiming an authentication journey is delivered.

## Exclusions

No registration/login business flow, profile model work, public deployment, BFF, additional services or premature default-User migration. Full PostgreSQL isolation is P1-002; effective abuse-limit spoofing tests finish in P1-005.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Configure Django/DRF under ASGI, environment separation, real CSRF bootstrap/error handling, private service connections, deny-by-default administration and sensitive-response cache policy. Do not run default-User migrations before P1-002 establishes the custom identity.

## Frontend and operator responsibilities

Build the real Persian fa/RTL shell, local Vazirmatn/native semantic controls/CSS Modules, direction-isolated identifiers and a same-origin CSRF-bootstrap interaction. Display no invented account data, statistics or infrastructure status cards.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-NFR-01](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-31](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-02](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-32](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-03](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-33](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-08](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-38](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. Actual red/green observations and final passing results are recorded in the linked verification evidence; these do not establish complete phase acceptance.

- [x] Define the observable shared-origin/build/configuration smoke checks at the already approved browser/API/configuration seams before wiring the application.
- [x] Resolve the complete proposed Python and frontend dependency graphs; check advisories, platform artifacts, React peers and browser-tool compatibility. Record candidate failures without suppressing errors or silently changing pins.
- [x] Establish the approved repository/module boundaries, dependency locks and reproducible development, test and professor-demo service profiles; keep backend and dependency ports private.
- [x] Connect the Persian frontend shell to Django's safe CSRF bootstrap through Caddy; configure route precedence, separate Admin assets, cache headers, explicit hosts and trusted proxy boundaries.
- [x] Run actual Next.js/TypeScript development builds and served-page smoke checks, production builds and served-page smoke checks, explicit type-checking and Django/configuration checks.
- [x] Record reproducible startup/shutdown/build commands, required configuration and actual lock/image/tool identities. Explain local HTTP exceptions and deployed HTTPS safeguards.
- [x] Review dependency/build failures and retain truthful results. No candidate pin or architectural direction change was needed; transient download and tooling configuration failures were corrected without bypassing checks.

## Observable completion conditions

- [x] The frontend and real Django bootstrap work through one origin in development and the built professor-demo profile.
- [x] Actual dependency/security/build/type-check evidence exists, including the proposed Next.js/TypeScript 7 combination; no bypass or unreviewed downgrade is used.
- [x] Private routing, local inbox routing, cache protection and secret separation are exercised; administration grants no interim password-only privileges.
- [x] Setup instructions reproduce the observed state and identify remaining P1-002/P1-003 gates without claiming phase completion.

## Testing and reproducible verification

- Use real browser/API smoke checks through Caddy for Persian attributes, relative requests, bootstrap response/cookie, frontend/Admin asset routing and sensitive-response no-store behavior.
- Exercise local/demo startup plus isolated deployed-mode configuration checks for hosts, HTTPS, cookie settings, debug and inbox exposure; do not deploy.
- Record resolver, advisory, Django check, development/production build and explicit type-check commands and real output. An unresolvable pin is a review blocker, never a successful compatibility result.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Add actual setup/configuration, architecture-boundary and compatibility records for SRS/technical documentation; identify these as implemented/verified only after execution.
- Capture locks, environment/image identities and reproducible commands for later professor-demo and release-manifest work.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved academic dependencies; neither blocks this foundation. Do not infer twelve-table compliance or a confirmed delivery date.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Django/DRF four-app foundation, real CSRF API, integrated Persian RTL Next.js shell and six-service shared-origin infrastructure implemented. See [architecture](../../../docs/architecture/p1-001-foundation.md) and [file inventory](../../../docs/verification/p1-001/files-changed.json). |
| Delivered documentation/diagrams | [Setup](../../../docs/setup/p1-001.md), architecture/routing diagram and executed verification records updated. Account ERD, full academic diagrams and professor report remain later-ticket work. |
| Real application/report screenshots | Real running shell captured at [360px](../../../docs/verification/p1-001/screenshots/foundation-360.png), [768px](../../../docs/verification/p1-001/screenshots/foundation-768.png) and [1440px](../../../docs/verification/p1-001/screenshots/foundation-1440.png). No completed professor report claimed. |
| Automated test results and runner counts | 28 pytest + 6 Vitest + 7 Playwright in each of 3 environments passed; no final failures/skips/flaky results. Actual Node 24 production build and TypeScript 7 checks passed. See [results](../../../docs/verification/p1-001/README.md). |
| Security/configuration/concurrency verification | Real CSRF, trusted gateway/host checks, denied Admin, private ports, isolated config/secrets and read-only service probes passed; audits reported no known dependency vulnerabilities. Production check has one unsilenced HSTS-preload warning. Actual sessions, rate limits and concurrency remain later-ticket scope. |
| Manual/browser/demo/document inspection | Real development and built demo/test browser suites executed; screenshots visually inspected for Persian RTL readability; links/configuration verified. No full accessibility audit or academic acceptance claimed. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | Final verification 2026-11-22 Asia/Tehran (UTC runner dates may be 2026-11-21). [Commands](../../../docs/verification/p1-001/commands.json), [environment/image identities](../../../docs/verification/p1-001/environment.json), [source hashes](../../../docs/verification/p1-001/source-hashes.json), JUnit/JSON outputs and startup instructions retained. All three PostgreSQL schemas have zero public tables; no account migration ran. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- P1-001's documented completion conditions are satisfied. Phase 1 remains incomplete; complete scenario-set acceptance and professor review are not claimed.
- Application database migrations/test isolation (P1-002) and encrypted MFA feasibility (P1-003) remain unimplemented VS-00 work. This foundation satisfies P1-002's P1-001 dependency, but execution still needs explicit owner authorization.
- Local HTTP configurations are not deployed TLS; HSTS preload is not enabled, and the production configuration check visibly reports security.W021. Container OS vulnerability scanning and other host platforms were not verified.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- P1-002 and later tickets remain unauthorized and unchanged; do not start them automatically.

## Comments

At publication, the owner approved the 19-ticket breakdown only, including the stable-ID filename convention, internal checklists and P1-004 sequencing clarification. No implementation or successful verification was claimed at publication.

Subsequently, the owner explicitly authorized P1-001 implementation only. Docker Desktop initially rejected bind mounts; the owner confirmed workspace sharing was enabled, after which mounted validation/startup and real browser checks succeeded.

2026-11-22 — P1-001 foundation implementation completed with the evidence above. The approved candidate dependency pins passed actual builds/type checks; no downgrade was needed. Separate Standards and Spec reviews produced findings that were addressed and verified. Development, demo and isolated test each ran six healthy services. This does not authorize or begin P1-002, establish a release, complete Phase 1 or record professor acceptance. No commit/tag/push/deployment was performed.


2026-11-23 CP1-01 v0.1 scope-amendment record: Shared-origin architecture remains; the public UI direction is amended. Previous build/foundation evidence is historical and requires renewed affected checks. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

# P1-001 executed verification

P1-001 foundation verification is complete. Phase 1 remains incomplete. This record does not mark any complete Phase 1 acceptance scenario set passed, claim professor acceptance, or establish a release. Final runs occurred on 2026-11-22 in Asia/Tehran (runner timestamps include 2026-11-21 UTC).

## Observed results

| Check | Actual result | Evidence |
| --- | --- | --- |
| Locked Python dependencies | uv frozen synchronization succeeded; Python 3.14.10 | backend/uv.lock; setup instructions |
| Backend foundation suite | 28 passed; 0 failures, 0 skips | [JUnit](backend-tests.xml) |
| Frontend pure CSRF behavior | 6 passed; 0 failures, 0 skips | [Vitest JSON](frontend-unit.json) |
| Explicit TypeScript check | Passed: next typegen and tsc --noEmit; no suppressed library checking | [commands](commands.json) |
| Node 24 production compatibility | Passed actual type-check and production build on Node 24.22.3, Next.js 16.4.6, TypeScript 7.0.2 | commands.json: final docker run, including output |
| Development shared-origin browser suite | 7 passed; 0 failed, skipped or flaky | [development JSON](development-e2e.json) |
| Built demo shared-origin browser suite | 7 passed; 0 failed, skipped or flaky | [demo JSON](demo-e2e.json) |
| Isolated built test browser suite | 7 passed; 0 failed, skipped or flaky | [test JSON](test-e2e.json) |
| Service connections, all three environments | Unprivileged fcp_app; zero public tables; Redis PING true; SMTP NOOP 250 | commands.json: service probes |
| Compose readiness and host exposure | All 18 containers healthy; only gateways publish loopback 8080/8081/8082 | [captured environment](environment.json) |
| Running Django configuration | No issues, 0 silenced | commands.json: runtime-django-check |
| Synthetic deployed-mode check | Exit 0; **one visible security.W021 warning**, 0 silenced; HSTS preload not enabled | commands.json: production-settings-check |
| Python dependency advisory audit | No known vulnerabilities reported | [pip-audit JSON](backend-audit.json) |
| Frontend dependency advisory audit | 0 known vulnerabilities reported | [npm audit JSON](frontend-audit.json) |

The final Node 24 command reran type-checking and the production compiler in a network-disabled container, rather than treating a cached Docker layer as fresh compiler execution. Earlier real host Node 22 and Docker development/demo/test builds also succeeded. Pins were not downgraded; no build/type/security error was ignored. Advisory audits are time-specific dependency checks and do not certify container operating systems or prove the absence of vulnerabilities.

## What the tests establish

The browser suite uses pinned Playwright Chromium headless shell 159.0.8154.6, real Next.js and Django processes, and Caddy. It checks the Persian fa/RTL shell, the button's genuine same-origin CSRF request, successful UI state, empty persistent browser storage, private/no-store API responses, HttpOnly SameSite=Strict CSRF cookie, unsafe-request rejection, denied administration, genuine Django Admin CSS, inbox routing, hostile Host rejection, Persian 404, and no horizontal overflow at widths 360, 768 and 1440.

Backend/configuration tests cover safe bootstrap, CSRF proof requirements, trusted gateway/Host/scheme validation, secure-profile cookie behavior, denied Admin routes, Persian Admin CSRF errors, genuine static assets, migration guards, absence of models/default User, and rejection of unsafe deployed-mode inputs. Configuration tests exercise all three preparation profiles, separate networks, reserved dynamic pools and secret-preserving idempotence. A direct real request from a non-gateway private peer was also rejected with 400.

The service probe performs read-only PostgreSQL queries, Redis PING and SMTP NOOP, without email delivery or table creation. Backend pytest tests are database-free; test settings specify a synthetic, unconnected PostgreSQL target. The separate test Compose project has its own network, credentials, database and volumes. Actual account constraints, migrations, database test-role safeguards and concurrent registration tests remain P1-002 and later work.

Real screenshots of the built test shell are retained at [360px](screenshots/foundation-360.png), [768px](screenshots/foundation-768.png) and [1440px](screenshots/foundation-1440.png). The corresponding demo screenshots were visually inspected for readable Persian layout. This is scoped visual inspection, not a complete accessibility audit or a finished professor report.

## Failures observed and resolved

- Test-first runs failed because the Django project/CSRF endpoint and frontend API helper were absent. They passed after implementation.
- A missing no-store header on rejected gateway requests was caught by a test; private-response middleware now wraps the rejection path.
- The migration guard initially lacked Django's autodetector command interface; the fail-closed commands now subclass the actual Django commands.
- Root E2E imports initially failed type/module resolution. Explicit tsconfig mapping and compatible module configuration fixed this without fake types or skipped type checking. Vitest config uses .mts.
- Docker Desktop rejected bind mounts with `user declined directory sharing`. The owner enabled workspace sharing; validation and actual mounted startup succeeded. No denial was bypassed.
- Public image pulls initially returned authentication errors; retries succeeded. Frontend npm ci hit EIDLETIMEOUT; a cached retry with bounded fetch retries/longer timeout succeeded using the same lockfile and versions.
- Full Chromium download timed out/reset. Supported pinned headless-shell installation with a 120000ms connection timeout succeeded; the running browser version was checked.
- Development startup found a gateway IP collision with automatic allocation. A separate dynamic pool now excludes the fixed gateway; only this project's network was recreated, preserving named volumes.
- A real database connection failed because SQL trim retained the generated secret's trailing newline. SQL now trims CR/LF consistently with Django; development/demo infrastructure roles were repaired without deleting data or creating schema. The fresh isolated test environment initialized correctly.
- Review found an inbox Host/DNS-rebinding boundary, overly broad production-origin acceptance, an omitted shared-directory reload watch and an English default 404. These were corrected and covered by final checks.
- One exploratory Node fetch Host override returned 502 and was not treated as successful Host-boundary evidence. An explicit HTTP Host probe and final Playwright hostile-Host tests returned the intended 400.

## Standards

The separate Standards review identified three findings: reject hostile Host values before exposing the local inbox, reject wildcard/invalid deployed origins, and watch shared backend code in development. All three were fixed. Relevant configuration and real browser tests passed.

## Spec

The separate Spec review identified three findings: the shared inbox Host boundary, English default not-found page and stale ticket evidence. The boundary and page were fixed; ticket and setup/verification records were reconciled with execution. Standards: 3 findings addressed. Spec: 3 findings addressed. No independent second review is claimed.

The repository has no initial commit/HEAD. A normal committed diff/merge-base review was unavailable; the installed workflow's reviews inspected bounded P1-001 source against the ticket and protected-input baseline. No commit was created to manufacture a review baseline. Small findings were fixed directly.

## Reproduction, identity and limits

Follow [setup](../../setup/p1-001.md). [commands.json](commands.json) retains captured final commands, exit results and outputs; it is not exhaustive shell history. [environment.json](environment.json) records selected non-secret tool/runtime versions, image digests and container identities. [source-hashes.json](source-hashes.json) identifies source/configuration/test contents. [files-changed.json](files-changed.json) lists this task's files, excluding generated local secrets/caches/dependencies. These are verification records, not a release manifest, tag or checkpoint.

HSTS preload remains false, and Caddy emits redundant forwarding-header override warnings. Neither warning is hidden. No public domain, live TLS deployment, production email delivery, container OS vulnerability scan, Linux/macOS host startup, actual authentication, session/JWT, User schema, MFA or full academic acceptance was executed or established. The forwarding boundary is exercised; Redis abuse-limit enforcement is P1-005 and is not claimed here.

Administration always denies access; no password-only bypass was introduced. P1-002 owns the custom User/schema; P1-003 owns the encrypted MFA feasibility gate. EXT-01 (12-table interpretation) and EXT-02 (academic deadline) remain unresolved. No phase completion, professor acceptance, commit, release or deployment is claimed.

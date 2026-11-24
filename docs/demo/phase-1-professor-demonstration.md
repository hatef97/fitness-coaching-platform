# Reproduce the cumulative Phase 1 professor demonstration

Candidate: uncommitted Phase 1 application through015, reconciled016documentation and017verification/setup. This guide uses the separate **professor-demo** project at **http://localhost:8086**. The older demo at8081 and all existing data/secrets are preserved. EXT-01 (12-table interpretation) and EXT-02 (deadline) remain unresolved. Demonstration success does not imply professor acceptance or complete Phase1 academic delivery.

## Prerequisites and private state

Use this repository, Docker Desktop with Linux containers/Compose v2 and workspace sharing, Node for preparation/Playwright, and uv/Python for locked backend checks. Actual host verification: Docker20.10.17, Compose2.7.0, Node22.22.0, uv0.13.7; application containers use pinned Python3.14.10 and Node24.22.3. Application locks are `backend/uv.lock` and `frontend/package-lock.json`; exact hashes/images/digests are in017/tool-lock-image-identity.json. Initial dependency/image/browser downloads require network access. Mailpit and locally vendored application/font/Swagger assets remove any paid email/SMS/CDN requirement from the running local demonstration.

Run from the repository root. On a new host, install locked dependencies and the required Chromium browser:

```powershell
uv sync --project backend --frozen
Push-Location frontend
npm.cmd ci
npx.cmd playwright install chromium
Pop-Location
node scripts/prepare-local.mjs professor-demo
uv run --project backend --frozen python tests/e2e/prepare-admin-fixture.py --environment professor-demo --with-recovery
```

The last command creates a new random synthetic Administrator fixture and a separate reset-only operator store, printing only its UUID. Existing secret/store files are preserved. Use the printed `<UUID>-fixture.json` below; never reuse a consumed fixture/grant. It creates no application User until controlled provisioning. The fixture's provisioning store is provision-only, while its new reset store has explicit password/MFA permissions. This automated academic setup uses private synthetic prompt fixtures through real commands and authorization; it is not a claim that a human typed a credential. The owner is the explicitly authorized synthetic demonstration operator. An incompatible pre-existing custom store is not overwritten: use its authorized manual procedure or another clean checkout/profile state.

The new state directory is `.local/professor-demo`, with its own secrets, PostgreSQL/Redis/Mailpit volumes, private subnet172.29.193.0/24 and gateway. Restrict host ACLs to authorized owners; do not publish `.local`, database dumps, private websocket endpoints or access files. The exclusive private files contain synthetic credentials for this local demonstration only, never real production data. Repeated preparation preserves existing secrets; it does not clear abuse counters or reset data. Port8086 must be available for this intentionally restricted test/demo profile.

## Build, migrate and start

```powershell
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml config --quiet
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml build backend operations mail-worker frontend
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml up -d postgres redis mailpit
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml -f infra/compose.migrate.yaml run --rm backend
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml up -d backend frontend mail-worker gateway
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml ps
```

Wait for completed commands and healthy application services before continuing. Open8086and confirm the Persian entry page, `/api/v1/auth/csrf/`, `/admin/login/` and `/_dev/mail/`. Static assets, API and Admin all use this origin; no direct backend/database port is published. DEBUG remains false. On the first fresh017run, zero public tables were observed before the complete migration history applied;18tables and no existing Users were then verified. Later reruns apply only pending versioned migrations. No down -v, flush, DROP, TRUNCATE, reverse migration or overwriting prior demo records is necessary.

The small observed Docker VM has about1.94GiB. Heavy database suites, image builds and cold browser runs were serialized; idle owned app processes were temporarily paused and restored while all data services/unrelated workloads remained intact. Avoid running every historical stack simultaneously during a demonstration. An operator may stop only known idle app processes, record their exact names and restore them afterward; do not stop/delete data services or unrelated projects to make tests pass.

## Provision only the newly prepared synthetic account

From the root, set the nonsecret filename printed during preparation and mount the guarded one-shot fixture driver:

```powershell
$fixture='<UUID>-fixture.json'
$provisionScript=(Resolve-Path -LiteralPath 'tests/e2e/provision-admin-fixture.py').Path.Replace('\','/')
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml --profile operations run --rm --env FCP_DEMO_FIXTURES_ENABLED=1 --volume "${provisionScript}:/checks/provision-admin-fixture.py:ro" operations python /checks/provision-admin-fixture.py $fixture
```

The driver accepts only the exact `demo`/`fcp_professor_demo` target with that explicit one-shot flag, or its original isolated test target. It validates the new UUID-bound synthetic email, then invokes actual `provision_admin` with the private authorized credential, strong password and exact confirmation. It neither enables a public route nor mounts operator authority in web/worker. The missing-flag denial was actually verified. Provisioning writes a new private15-minute single-use grant; finish the following browser procedure promptly. Build/start before provisioning, not during the grant lifetime.

## Run the reproducible application demonstration

From the root, retain `$fixture` above, then:

```powershell
$runStamp=Get-Date -Format 'yyyyMMdd-HHmmss'
$env:FCP_BASE_URL='http://localhost:8086'
$env:FCP_PROFESSOR_DEMO='1'
$env:FCP_ADMIN_FIXTURE=$fixture
$env:PLAYWRIGHT_NO_COPY_PROMPT='1'
$env:FCP_SCREENSHOT_DIRECTORY="../docs/verification/p1-017/screenshots/repeat-$runStamp"
Push-Location frontend
$env:PLAYWRIGHT_JSON_OUTPUT_NAME="../docs/verification/p1-017/repeat-$runStamp-recovery-runner.json"
uv run --project ../backend --frozen python ../scripts/record-verification.py "../docs/verification/p1-017/repeat-$runStamp-recovery.json" -- npm.cmd run e2e -- administrator-operator-recovery.spec.ts --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Recovery demonstration failed; inspect its safe evidence before continuing.' }
$env:PLAYWRIGHT_JSON_OUTPUT_NAME="../docs/verification/p1-017/repeat-$runStamp-returning-runner.json"
uv run --project ../backend --frozen python ../scripts/record-verification.py "../docs/verification/p1-017/repeat-$runStamp-returning.json" -- npm.cmd run e2e -- professor-admin-returning.spec.ts --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Returning Administrator check failed; inspect its safe evidence before continuing.' }
$env:PLAYWRIGHT_JSON_OUTPUT_NAME="../docs/verification/p1-017/repeat-$runStamp-public-runner.json"
uv run --project ../backend --frozen python ../scripts/record-verification.py "../docs/verification/p1-017/repeat-$runStamp-public.json" -- npm.cmd run e2e -- professor-public-demo.spec.ts --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Public demonstration failed; inspect its safe evidence before continuing.' }
Pop-Location
```

These separate commands enforce the necessary order: controlled initial Admin enrollment and both audited operator resets; returning password/TOTP and protected Swagger; Athlete and Coach real registration/completion/edit/reload/login/logout. Playwright filename arguments select tests and do not guarantee execution order, so do not combine the dependent files into a single command. Independent reproduction exposed the earlier ordering claim; its combined run and affected retry remain in017evidence. Every public OTP is delivered through real local SMTP/Mailpit, not an always-valid code. Admin factor generation uses the established authenticator algorithm; returning login waits for a natural new step. Old sessions/factors fail after recovery; an independent public session survives another session's logout. Cookie attributes, empty persistent token storage, actual persisted names and360/768/1440layout are checked. Screenshots avoid grant/QR/code/password states. Actual final results and any rerun failures must be read from the runner; a command example is not itself a pass.

The browser procedure stores each new public account's nonsecret identity in a new private `*-public-demo.json`. After the final MFA enrollment, it retains only that new synthetic account's initial authenticator/code presentation and current password in a new `<UUID>-demo-access.json` under `.local/professor-demo/admin-output`. This enables later human participation without redisclosing secrets through the application. Nothing is printed or embedded in the report. The original and replacement grants remain consumed; code/material from before reset must not be used. Subsequent authorized resets make this retained file stale, so securely record the new initial presentation separately rather than expecting the old file to update.

Use new fixture/evidence names for another complete run. Respect request/account/IP limits and natural cooldown/expiry; never clear Redis, lower limits, force time or bypass a factor. A lost response can leave a code/grant consumed; inspect the documented state and use a fresh authorized procedure, not a database edit. No shared/public seed password is supplied.

## Professor's interactive evaluation

The [selected synthetic account manifest](phase-1-synthetic-accounts.json) identifies the actually created sample Athlete/Coach/Admin without credentials. For a new reproduction, choose one newly created public file per role and the new Admin access filename. The manifest from this candidate is evidence of its actual random dataset, not a claim that another run produces identical UUIDs/secrets.

1. Open `/sign-in` and use the selected Athlete email. Obtain the real eight-digit OTP from `/_dev/mail/`; enter it only in the application. Inspect persisted name/email/role/verification, edit the owned name and reload. Confirm the Athlete dashboard and sign out. Repeat with Coach; credential status remains unverified. Directly visiting the wrong dashboard or sending protected-field mutations must not authorize another category or mutate protected state. Actual adversarial cases have automated backend/browser evidence; do not infer success solely from a hidden button.
2. Register another new Athlete/Coach through `/register`. Before OTP success no persistent User exists; after verification profile completion is required. Try invalid names, normal Persian/ZWNJ/mixed-language text and the mobile/tablet/desktop views. No later-phase business feature is advertised.
3. Open `/admin/login/`. Read only the newly generated synthetic access file locally; enter its current password. A password alone must not open `/admin/accounts/user/`. Add its privately retained secret to an authenticator and use a fresh six-digit step, or use one unused retained recovery code. Never record the QR, secret, password or recovery value in evidence. Inspect read-only permitted accounts and `/admin/api-docs/`; there is no password/MFA editing action or public JWT bypass. Sign out.
4. For operator recovery, use the controlled human hidden-input commands in [015setup](../setup/p1-015.md), selecting the explicitly authorized fresh reset store and independently verified synthetic target. This requires actual operator participation and precise confirmation; the automated reset fixture is not an alternate public recovery service. Password reset preserves the second factor; MFA reset invalidates it and requires a newly issued grant/enrollment. Observe old-session denial and protected audit outcomes, not only command exit. Retain the new initial presentation privately.
5. Read the Persian mailbox-loss guidance: no SMS, alternative mailbox, security questions, public reset or Admin email reassignment exists. A still-valid public session retains only its approved authority. No assessment/medical/payment/chat/map functionality is implemented.

These are human procedures to perform, not a claim that the professor or an external human has already accepted them. Actual automated runs and separate visual/source inspection are in [017evidence](../verification/p1-017/README.md). Protected documentation is permission/MFA-gated; deployed public schema/docs/inbox are excluded. The separate local TLS test profile uses an isolated private CA/context exception, never a global certificate-verification disable or deployment/Internet-provider claim. The extra015WebKit cross-site diagnostic remains a documented limitation; Linux core public/recovery flows passed with unchanged Strict-cookie assertions.

## Repeat verification and preserve evidence

Backend/PostgreSQL, host pure/configuration, frontend unit/type/build, real gateway peer and local TLS commands are retained under017and the earlier setup guides. [Documentation consistency](../setup/p1-016.md) links current SRS/diagrams/schema/API checks. Use isolated test targets only and never run parallel PostgreSQL test suites against the same disposable database. Reproduction artifacts exclude `.local`, dependencies/build caches and private database dumps; secrets are regenerated locally. All actual failures/skips/coverage limits remain visible. The offline Persian report and final acceptance/release reconciliation remain018/019until their own checks pass; no formal academic Phase1acceptance is inferred here.

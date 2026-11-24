# Reproduce the CP1-01 phone/UI professor demonstration

> Approved 2026-11-24 local-demo amendment ([current instructions](../setup/v0.1.2-demo-phone-usability.md)) supersedes earlier allowlisted/sample-only phone policy: every valid Iranian mobile may receive its real challenge in the exact guarded local demo. Registration and login still require explicit OTP entry. Production auth remains unavailable; no migration or security-policy relaxation outside this local number restriction. Prior report/test evidence remains historical, with new evidence under docs/verification/v0.1.2/.

> v0.1.1 maintenance candidate: use [current OTP configuration/operator guide](../setup/v0.1.1-demo-otp-limits.md) for30second cooldown,10/100 phone quotas and120/1000 shared IP quotas, accurate retry feedback and optional scoped reset. Historical100/day waiting observations below describe v0.1.0. Active counters are retained; patch verification is separate. Existing report/acceptance artifacts remain v0.1.0 provenance.

Current local technical delivery: FCP-P1-CP1-01-TECHNICAL-20261124, approvedCP1-01v1.0 with scoped020-023 and final019technicalreconciliation. Use **http://localhost:8087**, dedicated **phone-demo** project/database/volumes. Original development/demo/professor environments and their data are preserved. The historical email guide/manifest remain provenance and do not prove phone authentication. EXT-01/EXT-02 unresolved; this procedure is not academic/professor acceptance.

## Prerequisites and security boundary

Windows PowerShell, Docker Desktop Linux containers/Compose v2 with workspace sharing, Node and uv/Python are required. Actual host: Docker20.10.17/Desktop4.11.1, Compose2.7.0, Node22.22.0, uv0.13.7; locked runtimes/dependencies are in the repository. Initial image/dependency/browser downloads require network access. Reading the final embedded HTML/PDF is offline; running the application requires Docker/data services.

This mode displays a real expiring one-use OTP only for explicitly allowlisted synthetic phones. It **does not verify phone ownership or SMS delivery**. No paid SMS is needed because no SMS is sent. Do not enter real personal data, expose this host through a tunnel/public address, copy a production database, or enable this flag in deployment. Production phone authentication is unavailable pending separately approved real SMS. Admin password/TOTP/recovery is independent. Never capture a live OTP, password, grant, recovery code, QR or authenticator secret in screenshots/logs/reports.

Private material is generated under `.local/phone-demo`, excluded from deliverable checkpoints. Preserve existing files. Do not reset databases/Redis, delete volumes, reverse migrations or overwrite credentials to repeat a demo. Existing valid legacy sessions retain original rules; no old environment has been cut over. Real/unconfirmed affected email-only users require a separate compatibility decision before losing their login path.

The observed Docker VM has2GiB. A globalOOM was recorded during the control-API incident and supports memory pressure as a contributor; the exact cause of the timeout is inconclusive. Start only this candidate, serialize builds/PostgreSQL/browser work and preserve unrelated workloads. Do not bulk-start historical stacks. An engine/WSL restart or resource-setting change requires separate owner approval. See [recovery assessment](../verification/cp1-01/recovery/README.md).

## Prepare a fresh or preserved local profile

Run from the repository root. These commands preserve existing private state; repeated fixture preparation creates a new synthetic Administrator identity, not a reset of an existing one.

```powershell
uv sync --project backend --frozen
Push-Location frontend
npm.cmd ci
npx.cmd playwright install chromium
Pop-Location
node scripts/prepare-local.mjs phone-demo
uv run --project backend --frozen python tests/e2e/prepare-admin-fixture.py --environment phone-demo --with-recovery
$FcpFixtureName = (Get-ChildItem -LiteralPath '.local/phone-demo/admin-output' -Filter '*-fixture.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1).Name
$FcpComposeArgs = @('--env-file', '.local/phone-demo/compose.env', '-f', 'infra/compose.yaml', '-f', 'infra/compose.phone-demo.yaml', '-f', 'infra/compose.admin.yaml', '-f', 'infra/compose.phone-admin.yaml')
docker compose @FcpComposeArgs config --quiet
docker compose @FcpComposeArgs build backend frontend mail-worker operations
docker compose @FcpComposeArgs up -d postgres redis mailpit
docker compose --env-file .local/phone-demo/compose.env -f infra/compose.yaml -f infra/compose.phone-demo.yaml -f infra/compose.migrate.yaml run --rm backend
$FcpProvisionScript = (Resolve-Path -LiteralPath 'tests/e2e/provision-admin-fixture.py').Path.Replace('\','/')
docker compose @FcpComposeArgs run --rm --volume "${FcpProvisionScript}:/checks/provision-admin-fixture.py:ro" operations python /checks/provision-admin-fixture.py $FcpFixtureName
docker compose @FcpComposeArgs up -d backend frontend mail-worker gateway
docker compose @FcpComposeArgs ps
```

Wait for each command to finish successfully; stop on failure. On the original new phone candidate, zero public tables were actually observed before full migrations. A repeat on an existing candidate applies pending migrations only; it is not new clean-install evidence. Only the gateway publishes127.0.0.1:8087; no database/backend/Redis/inbox port is published. `/_dev/mail/` deliberately returns404 in this phone demo. The retained worker handles historical EMAIL/temporary-state maintenance, not SMS or public phone delivery. DEBUG stays false.

The one-shot fixture driver is restricted to the exact synthetic profile/database/flags and calls the real authorized operator command with a newly generated private operator credential. It is not a public provisioning/reset route. Human hidden-input operator procedures remain in the earlier setup docs; never bypass factor/permission/target confirmation for a real account.

## Execute the integrated demonstration in order

These commands are separate because recovery/enrollment must finish before returning TOTP login. Filenames do not establish execution order in a combined Playwright invocation. Keep the nonsecret fixture filename printed/selected above; do not print its contents.

```powershell
$env:FCP_PHONE_DEMO_E2E = '1'
$env:FCP_BASE_URL = 'http://localhost:8087'
$env:PLAYWRIGHT_NO_COPY_PROMPT = '1'
$env:FCP_ADMIN_FIXTURE = $FcpFixtureName
$FcpRunStamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$env:FCP_SCREENSHOT_DIRECTORY = "../docs/verification/cp1-01/cumulative/screenshots/repeat-$FcpRunStamp"
Push-Location frontend
$env:PLAYWRIGHT_JSON_OUTPUT_NAME = "../docs/verification/cp1-01/cumulative/repeat-$FcpRunStamp-operator-runner.json"
node node_modules/@playwright/test/cli.js test 'administrator-operator-recovery\.spec\.ts$' --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Operator demonstration failed; retain its safe evidence.' }
$env:PLAYWRIGHT_JSON_OUTPUT_NAME = "../docs/verification/cp1-01/cumulative/repeat-$FcpRunStamp-admin-runner.json"
node node_modules/@playwright/test/cli.js test 'professor-admin-returning\.spec\.ts$' --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Returning MFA failed; retain its safe evidence.' }
$env:PLAYWRIGHT_JSON_OUTPUT_NAME = "../docs/verification/cp1-01/cumulative/repeat-$FcpRunStamp-public-runner.json"
node node_modules/@playwright/test/cli.js test 'professor-public-demo\.spec\.ts$' --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Public demonstration failed; retain its safe evidence.' }
Pop-Location
```

Recovery affects only that newly prepared synthetic Administrator: password reset preserves MFA; MFA reset invalidates old factors and sessions and requires a new controlled grant/enrollment. Its final password/authenticator/initial unused recovery presentation is retained privately in `<UUID>-demo-access.json` under the same admin-output directory, exclusively for later local human demonstration. Public account metadata is in new `*-public-demo.json` files; no public OTP/token is retained. Do not publish these private files or expect an old access file to survive a later authorized reset.

Real request/verification limits remain. A response429 means wait for the actual rolling-window capacity; do not clear counters, change namespaces, lower ceilings, force clocks or loop automatic retries. A lost verification response can leave a consumed challenge/committed session; use the truthful cleanup/retry flow. Private browser failures are wrapped so strict-locator DOM diagnostics cannot leak code values. A prior harness incident, its containment/redaction and actual negative-reporter regression are [documented](../verification/cp1-01/cumulative/browser-privacy-incident.md).

## Human evaluation of the running candidate

The [current nonsecret sample manifest](phase-1-phone-demo-accounts.json) identifies two actually persisted public accounts and the newly tested Administrator. A new reproduction generates different UUIDs/credentials; select its new private metadata instead of expecting identical sample identities.

1. Open `/sign-in`, enter the selected Athlete phone in national09or+989form, request the real code, read it only beneath that form, enter it and submit. Confirm the university-demo/nonownership warning. Inspect the persisted name/phone/role, edit only the display name, reload, enter the Athlete dashboard and sign out. Repeat with Coach; credential status remains backend-controlled/unverified.
2. For registration use an unused number from the private synthetic allowlist; do not invent a real person's phone. Select the original public role, request and consume its actual code, then complete the name. Existing phone registration does not overwrite/sign in its account; use login for a known sample. Before successful verification no new User exists. Invalid/reused/expired/wrong-purpose challenges do not authenticate. Backend/real browser evidence covers these negative cases separately.
3. Test360/768/1440views and keyboard navigation. Names support ordinary Persian/ZWNJ/mixed Unicode and reject invalid/control-only input. No phone/role/ownership editing, medical/payment/coaching/chat/analytics feature or fake statistics is offered. Wrong-role dashboards and foreign identity fields must fail backend authorization.
4. Open `/admin/login/`. Read the new synthetic access material locally without recording it. A password alone must not open accounts/docs. Add the retained new authenticator secret to an authenticator privately and use a fresh step, or one unused emergency code. No QR/seed/password/code belongs in screenshots. Inspect read-only phone/proof/account views and `/admin/api-docs/`, then sign out. Public JWTs and Admin cookies do not cross-authorize.
5. Losing real phone ownership cannot be recovered by this demo. There is no self-service linking/reassignment/alternate identity bypass. Existing independently valid sessions retain only their approved authority. Production requires separately reviewed genuine SMS/ownership delivery.

## Reproduce isolated verification and local TLS

Prepare separate test-only credentials before PostgreSQL tests. These commands target the marked isolated test cluster and never a demo/development database:

```powershell
node scripts/prepare-database-tests.mjs
docker compose -f infra/compose.test.yaml -f infra/compose.p1003-test.yaml -f infra/compose.p1004-test.yaml -f infra/compose.p1017-test.yaml run --rm test_runner pytest apps tests/test_security.py tests/test_public_contract.py tests/test_database_safety.py -q -o cache_dir=/tmp/pytest-cache
uv run --project backend --frozen pytest backend/tests -q
```

Use the evidence recorder and unused filenames for authoritative retained results. The test hooks refuse runtime targets, wrong roles/markers and reuse/no-migration shortcuts. Creating/dropping the dedicated disposable test target is not permission to delete an application database. Serialize heavy work and record temporarily paused owned apps.

The separately recorded HTTPS rehearsal uses the same synthetic candidate with `compose.phone-tls-test.yaml`, the strict `config.settings.phone_demo_tls`, exact loopback HTTPS origins and a private local Caddy CA. It validates Secure/HttpOnly/Strict/path delivery, nonrotation, restoration, CSRF and logout deletion. Browser certificate exception is confined to that local test; it is not deployment/public-CA proof. No system trust store/HSTS policy is installed. Restore the normal HTTP Admin Compose configuration after the rehearsal; preserve all DB/secrets/limits. Read actual command records rather than applying deployment settings to make the demo disclose codes.

The final self-contained Persian HTML/PDF, source/migration/OpenAPI identities, all44mapping and local release manifest describe this technicaldelivery. Owner018humanPASS covers the exact archived46pagepair; the finalstatus/verificationderivative retains identicalstyle/font/18assets and receives fresh offline/print/inputchecks. Current finalacceptance records42technicalpasses+2academicqualifications; EXT-01/02remainunresolved and professor/academicacceptance is separate. Phase2notstarted.

## Final technical reconciliation and safe verification repeat

Final manifest/checksum: docs/releases/phase-1-release-manifest.json and phase-1-release-manifest.sha256. Validate offline from repositoryroot with `uv run --project backend --frozen python scripts/verify-phase1-release.py`. It checks all44pairs/evidence, eightdeliveryobligations, publicsource/artifacthashes, exacthuman-approvedcopies, unchangedreportstyle/assets and unresolvedEXTs. NoGit/network/databasewrite is needed for thischeck.

Additional currentphone timing is recorded in docs/verification/p1-019/phone-request-timing-observations.json: realDjangoCSRF/PostgreSQL/Redis,36samples and samegenericshape, no statisticalconstant-time claim. Authenticated layout observations cover bothroles/eightstates at360/768/1440 and100%/200%zoom-equivalent CSSviewport/raster scale, not ChromeUIzoom/exhaustiveWCAG. Two mobilewrapping corrections are the only applicationchanges after023; genuineauth/businessbehavior remains unchanged.

For a fresh separately prepared synthetic demo with sufficient untouchedquota, the existing authenticated-surface test defaults to realOTP registration for each role. The019verification used an explicit privilegedlocal-session fixture only for an alreadyOTP-confirmed Athlete account created within this019run, with fourtestedguardrefusals, and realOTPforCoach. This was UIlayout-onlysetup, not newOTP/login proof; noaccountcreation/reset, publicendpoint, namespacechange or limiterbypass. Do not enable that optionalfixture for ordinaryprofessor demonstrations. The main threeordered demo commands above use genuineOTPand independentAdminflows.

Verification consumes the realshared IP15minute/daybudget. Before a liveuniversitydemonstration inspect the finalservice/quotaobservation in docs/verification/p1-019 and wait for its normalserver-clock capacity if needed; do not clearRedis, rotatepepper/prefix, switchpeers/profiles to evade limits, advanceclocks or resetdata. Existingvolumes/secrets/legacyaccounts/backupsremain preserved.

Closure-time operational observation (UTC2026-11-24): sharedOTPrequest100/dayquota was fully consumed by genuine verification. Four-request naturalcapacity was observed for 2026-11-24T18:49:33.483000+00:00. Existingvalidsessions/Adminremainindependent. This is point-in-time information; use a freshread-onlycounterobservation before a laterdemo ratherthan assuming this timestamp remains current. No quotareset/weakening was performed.

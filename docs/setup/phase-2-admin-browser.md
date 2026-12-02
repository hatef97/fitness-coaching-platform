# Isolated Phase2 Administrator browser proof

This procedure extends the existing marked Phase2 synthetic test environment; it is not production Administrator provisioning or storage approval. Use the foundation preparation/migration procedures from [P2-001](../verification/p2-001/cp2-resumption/README.md) and current [checkpoint](../implementation/phase-2-progress.md). Preserve `.local` files, keys, volumes and existing accounts. Restore missing original keys rather than generating replacements. Never start storage or historical stacks as part of this proof.

From repository root, with the existing compatible backend/frontend images and real marked PostgreSQL/Redis already prepared:

```powershell
node scripts/prepare-phase2-browser.mjs
$FcpBrowserArgs = @('--env-file', '.local/phase2-test/compose.env', '-f', 'infra/compose.phase2-test.yaml', '-f', 'infra/compose.phase2-browser.yaml')
docker compose @FcpBrowserArgs config --quiet
docker compose @FcpBrowserArgs run --rm --no-deps browser_fixture python /probe/prepare-phase2-browser.py --collect-admin-static
docker compose @FcpBrowserArgs up -d backend_browser frontend_browser gateway_browser
docker compose @FcpBrowserArgs run --rm --no-deps browser_fixture python /probe/prepare-phase2-browser.py --admin-proof
```

Stop on a failed command. Incremental migrations must already be applied with the existing guarded migrator, never the runtime role. The optional `--admin-proof` command validates the target/database/role marker, creates fresh controlled synthetic actors and an already-enrolled non-superuser Administrator with the four exact existing/new view grants. It creates a cancelled paid sample through real domain services and Mock facts, never direct paid/state/ledger flags. It prints only a fixture basename; credentials and encrypted-factor source stay in the ignored private fixture. No HTTP enrollment bypass is added. Default fixture mode creates no Administrator.

Use the printed basename locally without displaying fixture contents:

```powershell
$env:FCP_BASE_URL = 'http://localhost:8089'
$env:FCP_PHASE2_ADMIN_FIXTURE = (Resolve-Path '.local/phase2-test/browser/<printed-fixture-basename>').Path
$env:PLAYWRIGHT_JSON_OUTPUT_NAME = '../docs/verification/p2-015/<new-run>.report.json'
Push-Location frontend
npm.cmd run e2e -- phase2-administration.spec.ts --workers=1
Pop-Location
```

The real browser uses password and fresh current-time TOTP, exact view permissions and the shared origin. Trace recording is disabled and failures clear the page before safe-stage reporting. Screenshots are taken only after verification, on synthetic commercial/financial pages. Preserve the output's actual outcome; do not infer a pass from fixture creation. Fresh fixtures avoid reused factors; do not reset counters or clocks. The proof requires the expected owned backend container for its private stdin/stdout TOTP helper.

The new browser preparation supports one-time additive MFA-key adoption with the previous intact JWT/limiter pair, then records `browser/keys-initialized.json`. Missing initialized keys, partial legacy pairs and fixture-bearing targets without their keys fail closed. Keep that initialization record with private local state; it contains no secret values. Never delete it to evade recovery checks.

Observed legacy Compose2.7 trouble: a multi-service recreate timed out, although bounded container/exec probes and individual backend recreation worked. Gateway-only dependency orchestration returned `no such service: backend_browser`; the exact owned gateway was inspected and started, without deleting volumes. Diagnose actual state before repeating an operation. Caddy's administrative reload endpoint is intentionally disabled; an authorized restart of **only the owned stateless gateway** loads a changed Caddyfile. Do not restart Docker Desktop or unrelated services merely because this historical workaround exists.

The static mount is exclusively `browser/static`, served at Django's existing `/django-static/`; never mount its parent (which contains private fixture JSON). Check actual stylesheet MIME/loading, not just an arbitrary200. [P2-015 evidence](../verification/p2-015/README.md) records the initial route mismatch and corrected browser proof. Storage/file-version/backup/restoration acceptance and final comprehensive release checks remain future gates.

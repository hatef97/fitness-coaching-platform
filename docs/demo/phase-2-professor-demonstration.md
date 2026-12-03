# Phase2 cumulative professor demonstration

Candidate `v0.2.0-candidate`, source baseline `3de1347bd3cb4456346102cbce83d85496ccc3a2` plus the reviewed P2-024/025 delivery changes. This is not a stable release, professor acceptance or production deployment. [Current status](../../README.md), [actual evidence](../verification/p2-024/README.md).

## Prerequisites and preserved data

Use Windows PowerShell at the repository root, Docker Desktop Linux containers/Compose v2, Node, uv/Python3.14, free loopback8087/8089 and initial internet access for pinned images/locked packages. Observed Docker20.10.17/Compose2.7, hostNode22.22.0, runtimePython3.14.10/Node24.22.3. Serialize builds/tests on the observed2GiB Docker VM. Never delete volumes, reset Redis, rotate existing keys or bulk-start historical stacks. Stop on every nonzero command. Preserve `.local` and existing original accounts; never publish that directory.

The normal product demonstration is **http://localhost:8087** with actual entered phone OTP. No SMS/phone ownership verification occurs. Only this existing guarded phone-demo enables that behavior; production phone authentication remains unavailable. All names, ages, medical text and files must be synthetic. Do not screenshot an OTP, Admin password/TOTP/recovery factor or usable access link.

## Prepare storage on a fresh or preserved host

Install locked tooling with `uv sync --project backend --frozen`; run `npm.cmd ci` and `npx.cmd playwright install chromium` in `frontend`. Prepare the existing phone profile and its Administrator once using the [complete Phase1 preparation procedure](phase-1-phone-professor-demonstration.md#prepare-a-fresh-or-preserved-local-profile). Its historical allowlist-only and Phase1-only UI statements are superseded by current README/amendments. Preserve existing private state; do not reprovision an existing Administrator merely to resume.

```powershell
node scripts/prepare-phase2.mjs phase2-test
node scripts/prepare-phase2-browser.mjs
docker build --target test -t fcp-phase2-backend-test backend
$FcpStorageArgs = @('--env-file', '.local/phase2-test/compose.env', '-f', 'infra/compose.phase2-test.yaml', '-f', 'infra/compose.phase2-storage.yaml')
docker compose @FcpStorageArgs config --quiet
docker compose @FcpStorageArgs up -d postgres_test redis_test
docker compose @FcpStorageArgs run --rm --no-deps silo_init
docker compose @FcpStorageArgs up -d --no-deps silo
docker compose @FcpStorageArgs ps silo
# Wait for healthy; then create only the isolated private bucket/IAM identity.
docker compose @FcpStorageArgs run --rm --no-deps silo_bootstrap
node scripts/prepare-phone-phase2.mjs
```

The last command adds four phone-specific secrets/marker/combined env without rewriting the original Phase1 env or keys. Missing initialized keys fail closed; recover originals instead of generating replacements. SILO remains internal, no public console/object URL. Phone and operational profiles use different buckets, IAM identities, namespaces and encryption keys on the same private server. Normal versioning is disabled; cleanup verifies all retained versions.

## Build and start the cumulative phone application

```powershell
$FcpPhoneArgs = @('--env-file', '.local/phone-demo/phase2-compose.env', '-f', 'infra/compose.yaml', '-f', 'infra/compose.phone-demo.yaml', '-f', 'infra/compose.admin.yaml', '-f', 'infra/compose.phone-admin.yaml', '-f', 'infra/compose.phase2-phone-demo.yaml')
docker compose @FcpPhoneArgs config --quiet
# One image build at a time; initial locked downloads require network.
docker build --target runtime -t fcp-phase2-academic-backend backend
docker build --target runtime -t fcp-phase2-academic-frontend frontend
docker compose @FcpPhoneArgs run --rm --no-deps phone_storage_setup
docker compose @FcpPhoneArgs up -d postgres redis mailpit
# Existing additive migrations use the migration role, never the web role.
docker compose --env-file .local/phone-demo/compose.env -f infra/compose.yaml -f infra/compose.phone-demo.yaml -f infra/compose.migrate.yaml run --rm backend
docker compose @FcpPhoneArgs up -d --no-deps backend frontend
docker compose @FcpPhoneArgs up -d --no-deps gateway
docker compose @FcpPhoneArgs up -d --no-deps phone_phase2_worker
docker compose @FcpPhoneArgs ps
```

Use the same final four `up`/`ps` commands to resume an initialized installation. Compose2.7 may report a missing dependency after partially creating an owned service: inspect its exact project/service labels and actual existing data-service health before recovering that owned container. Do not run destructive cleanup. The worker has no HTTP endpoint/root storage key; a second worker is refused by the existing transaction gate. Operations use the runtime image; no public fixture-provisioning route exists.

## Real product journey, two separate browser contexts

1. Register a deliberately synthetic Coach number, explicitly enter its actual displayed OTP, complete the name beginning `مربی مصنوعی`. Registration alone grants no directory eligibility. Choose one number from the private generated `.local/phone-demo/synthetic-phones.json`; inspect it locally, never publish private auth files.
2. In an operator shell explicitly qualify **only that synthetic Coach**:

```powershell
# Replace with the chosen canonical synthetic phone, not a real person's number.
docker compose @FcpPhoneArgs run --rm --no-deps operations python /probe/provision-phase2-phone-coach.py --phone +989000000165 --confirm-synthetic
```

This one-shot calls the existing authorized command with a temporary single-action synthetic fixture credential; it leaves the original Administrator authorization store unchanged. No credential review/professional verification is claimed. On another reproduction choose its actual unused synthetic number; the literal above identifies the observed demo Coach, not a universal seed.

3. Coach: `/coach/professional-profile`, set introduction/specialties/conditions; `/coach/capacity`, set2; `/coach/packages`, create online training package,30days,100000toman,2promised revisions. Delivery/revision controls are absent. Guest: `/coaches`, open the real public profile/package; no phone/email/fabricated review is public.
4. In a separate Athlete context select the package and follow the existing authentication link. Register another synthetic phone with actual entered OTP and complete the profile. Fill age28, height175, weight75, goal/experience and service-specific location/equipment/available days; review recipient, purpose, terms and initial consent. Submit one request. Commercial terms are frozen; drafts/optional sensitive content are not required for payment.
5. Coach: review only the necessary initial assessment and accept. Confirm shared capacity occupancy and invoice. Athlete: pay via the local Mock outcome control and backend verification; active duration begins only on confirmed payment. Observe escrow, not Coach payout. Failed/unknown status is explicit and unknown attempts prevent another attempt. Exact72h/48h deadlines are backend-authoritative.
6. Athlete: edit/share optional synthetic sensitive content with fresh section/version consent. Upload a non-identifying JPEG/PNG/PDF within10MiB/10retained/50MiB; share the exact attachment. Coach downloads through an authenticated application link. Withdraw sensitive consent: the engagement continues but all new requests with the old link fail. Owner deletion has separate pending/verified status. An already-authorized in-flight response may finish; downloaded copies cannot be recalled.
7. Cancel the active engagement with a reason. Capacity/access end immediately; wait for **provider-confirmed** full refund, then open financial/refund history. Pending is not completion. The observed automatic refresh can close a history panel: after the summary changes, reopen it. No fake successful delivery, payout or settlement exists.
8. Sign out/reload/relogin with a fresh OTP; verify role navigation and separate Administrator login. Admin sees only explicitly permitted read-only commercial/financial/non-medical audit data, never assessment contents/files or editable ledger/state/refund actions.

Actual successful sample identities/outcomes are in [nonsecret observations](../verification/p2-024/screenshots/primary-1796325810050/journey-observations.json); credentials/OTPs are never persisted there. Sample engagement is already closed/refunded. New demonstrations create new requests instead of reopening it.

## Reproduce the recorded browser demonstration

After the preceding setup, with a responsive worker and available unchanged OTP quotas:

```powershell
$env:FCP_PHONE_DEMO_E2E='1'
$env:FCP_BASE_URL='http://localhost:8087'
$env:PLAYWRIGHT_NO_COPY_PROMPT='1'
Push-Location frontend
node node_modules/@playwright/test/cli.js test phone-phase2-professor-demo.spec.ts --workers=1
Pop-Location
```

The test uses actual OTP entry/Django/Next/PostgreSQL/Redis/SILO, explicit controlled Coach provisioning and synthetic data. No injected auth cookie or fabricated response is used on this primary path. Respect429/retry timers; never clear quotas or change peer/namespace. Screenshots occur only after OTP disappears. [Executed successful receipt](../verification/p2-024/primary-cumulative-phone-journey-green.json) and earlier failed test-arrangement receipts are retained.

## Operational demonstration and limitations

Backup/restore verification is deliberately isolated on `phase2-test`/8089, **not** the phone-demo database. Prepare/reproduce the [operational profile](../setup/phase-2-admin-browser.md), [storage maintenance](../setup/phase-2-storage-maintenance.md), [encrypted backups](../setup/phase-2-backup-operations.md) and [secure restore](../setup/phase-2-restore-operations.md). Optional `node scripts/open-phase2-demo.mjs --role athlete --fixture <actual-basename> --check` uses an operator-created synthetic legacy session on8089; it does not prove phone authentication or replace the primary flow.

Matched application+ALL-Mock rollback discards post-checkpoint synthetic activity. Reapply current privacy for closure, eligibility loss, supersession, consent withdrawal and deletion; unknown/invalid current state leaves private access disabled. Preserve30day owner retention/effective-deletion-derived7day backup expiry, including pending physical cleanup. This is not production disaster recovery or regulatory certification. Register/verify local age-out scheduling per the backup guide; a powered-off host cannot physically remove files.

## Licensing and delivery qualifications

[Storage identity/license/source obligations](../setup/phase-2-private-storage.md#artifact-license-and-delivery-obligations) apply. SILO is an AGPL-3.0-or-later MinIO-derived fork, **not official MinIO**; semester MinIO wording remains EXT-03 for professor confirmation. No proprietary activation/account is needed. P2-024 actually initialized new volumes from the exact cached pinned image and verified ordinary S3/private/version/delete/restore behavior; this is clean data installation, **not a fresh registry pull/signature/attestation/source-to-binary proof**. No offline binary package is conveyed by this repository. Anyone conveying one must include applicable notices/license and Corresponding Source/build material through a valid AGPL mechanism; a source URL alone is not verified offline compliance. Hamghadam's own license is not changed. EXT-01/02 remain owner-controlled, with no invented table target/deadline/professor approval.

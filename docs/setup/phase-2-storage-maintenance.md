# Local Phase2 storage maintenance

This is the CP2-01 local synthetic-demo procedure, not production disaster recovery. Root README establishes current completion. Use only the exact authorized target; preserving existing accounts, volumes and objects is mandatory. Destructive maintenance against existing user/demo data requires covering authority. Tests below operate only on newly generated synthetic engagement prefixes.

## Read-only status

Use the already prepared isolated profile and locked images; do not recreate private secrets or bootstrap an existing volume. The additional operator service is a one-shot Django command with no HTTP listener. Its S3 root credentials are confined to that process; web and worker retain the namespace-scoped runtime identity.

```powershell
$FcpMaintenanceArgs = @('--env-file', '.local/phase2-test/compose.env', '-f', 'infra/compose.phase2-test.yaml', '-f', 'infra/compose.phase2-storage.yaml', '-f', 'infra/compose.phase2-browser.yaml', '-f', 'infra/compose.phase2-maintenance.yaml', '--profile', 'maintenance')
docker compose @FcpMaintenanceArgs config --quiet
docker compose @FcpMaintenanceArgs run --rm --no-deps storage_maintenance
```

Stop on command failure. The default `phase2_status --environment fcp-p2-test` is read-only. It returns environment/time, finite work state/count/oldest-due groups, attachment state/IO/count/reserved-byte groups and stored capacity mismatches. It contains no medical values, file contents, keys, live links, credentials or arbitrary error text. This is not a complete financial audit or proof that a restore is ready.

## Pending cleanup and ordinary retries

The existing `run_phase2_work` singleton automatically repairs bounded missing lifecycle, retention and cleanup work. It never rearms BLOCKED work silently. Known settled deletes use actual all-version removal/absence; uncertain writers retain quota and pending state. Deadline access rules remain authoritative independently of delayed processing. Retry backoff remains2/4/.../256seconds (300second bound), at most10 failed attempts before BLOCKED. Repeated startup resumes interrupted RUNNING work under the existing singleton lock; no leases/fencing system is introduced.

After diagnosis, an existing blocked storage job can be requeued without declaring physical success:

```powershell
docker compose @FcpMaintenanceArgs run --rm --no-deps storage_maintenance python manage.py maintain_phase2_storage --environment fcp-p2-test --retry-work <existing-storage-work-UUID>
```

Only DELETE_SCOPE/CLEAN_ORPHAN is accepted; finance has its existing separate retry commands. `MULTIPART_UNVERIFIED` cannot be bypassed with retry. Repeat the controlled clearance operation instead. A queued retry is not a completed deletion/refund.

## Explicit writer settlement and orphan cleanup

These operations require an authorized maintenance window: stop all matching upload writers and workers, establish that no storage request can still complete, and keep them stopped until the operation finishes. Do not infer settlement from elapsed time, an absent object or a checkbox alone. On this single-node local stack, a controlled stop/restart of the owned storage process after stopping writers can establish that previous requests ended; obtain covering restart authority before interruption, preserve its volume, and check health. Other installations must establish equivalent quiescence. Recipient downloads are outside application-controlled erasure.

The application identity cannot list incomplete multipart uploads (`AccessDenied` observed). The operator process uses a separate mounted identity and the pinned MinIO Python7.2.20 low-level ListMultipartUploads/AbortMultipartUpload seam, because that SDK has no public incomplete-list method. Ordinary functional verification found that this SILO release lists an exact object prefix or the bucket, but not a directory prefix. Therefore the bounded operator inventory filters bucket-list results to the exact configured environment/engagement before returning names or deleting anything. No unrelated namespace is deleted. A truncated result is partial, never evidence of a clean namespace; use narrower exact file clearance or a larger bounded batch and inspect the reported limit.

```powershell
docker compose @FcpMaintenanceArgs run --rm --no-deps storage_maintenance python manage.py maintain_phase2_storage --environment fcp-p2-test --settle-upload <existing-pending-file-UUID> --confirm-writers-stopped --confirm-storage-quiescent
docker compose @FcpMaintenanceArgs run --rm --no-deps storage_maintenance python manage.py maintain_phase2_storage --environment fcp-p2-test --clean-orphans --engagement-id <exact-synthetic-engagement-UUID> --limit 100 --confirm-writers-stopped --confirm-storage-quiescent
```

Settlement refuses published live files/unexpired unrevoked reservations. It aborts and rechecks actual incomplete parts before marking IO settled; then ordinary application credentials remove all object versions and verify absence before quota release. Failure remains pending. Orphan cleanup additionally requires an exact engagement UUID and a bounded batch (1-500, default100). Registered objects are skipped. `next_after` resumes completed-object scanning only within that exact scope; `scan_limit_reached` includes incomplete-list truncation and is not a completion claim. Partial multipart-only orphans are included where observed. No bucket deletion or global sweep exists.

Orphan work records immutable exact effective deletion time before IO. Incomplete clearance starts BLOCKED/MULTIPART_UNVERIFIED so interruption cannot become false object-only success; successful verification permits the normal durable cleanup retry. A subsequent operator run also selects bounded recorded blocked scopes, including when a completed abort removed the orphan's only storage inventory entry. Version-aware completed-object discovery includes historical versions hidden behind delete markers and deduplicates keys; the raw version-record budget remains bounded. `next_after` follows the last scanned completed-object key, while recorded/multipart scopes are rechecked independently of that cursor. Metadata feeds the later current privacy manifest/backup expiry. A failed physical cleanup never becomes VERIFIED. Existing app/file data and unrelated Phase1/source/report artifacts are not retention targets.

## Verification boundary

`compose.phase2-maintenance-tests.yaml` is an explicit test-runner-only operator overlay. It must never be merged into web/worker runtime. Tests create disposable synthetic prefixes, real completed objects and real incomplete multipart parts, simulate a lost response at the storage boundary, and run actual management commands against isolated PostgreSQL/SILO. See [P2-020 evidence](../verification/p2-020/README.md). Backup/current-manifest/restore implementation remains021/022; this procedure does not certify their acceptance.

# Local Phase2 encrypted checkpoints

This is the CP2-01 v0.2.1 controlled **synthetic demonstration** procedure. It is not production financial disaster recovery. [README](../../README.md) and the [execution checkpoint](../implementation/phase-2-progress.md) establish actual implementation/review status. P2-022 separately owns restored-service readiness; a backup success never enables a restored application.

## Scope and keys

Use the locked backend Python environment, responsive Linux-container Docker Desktop and the already prepared exact `phase2-test` profile. This first operator implementation deliberately refuses other databases/environments. Never point it at Phase1/user data, regenerate missing original keys, or use the historical rejected MinIO profile. The existing private SILO bucket, volumes, accounts and service credentials are preserved. The operator's root S3 identity is mounted only in its one-shot process, not the web or worker.

Original `assessment_key`, `backup_key` and `privacy_journal_key` are separate local files. The last historical filename now supplies only the **manifest HMAC key**; there is no independent journal. AES-256-GCM authenticates/encrypts the full checkpoint under the separate backup key. Keys, recovery material and private archives never belong in Git or academic review packages. Missing originals are recovery failures. Host age-out needs only the original backup key; a missing data/manifest key or unavailable Docker must not prevent expiry.

The in-memory bundle contains a PostgreSQL custom dump (all application, framework and **all local Mock tables**, including SQL privileges/triggers), copies of current immutable encrypted file generations and authenticated checkpoint/coverage/checksum metadata. Private assessment and file bodies are already application-encrypted; the complete database/object bundle is additionally encrypted. Raw database dumps and key values are never written to temporary disk, argv, Compose environment values, logs or evidence. Only the encrypted artifact is published. This bounded local-data approach is intentionally simple; large production datasets need a different reviewed operational design.

## Create and inspect a controlled checkpoint

Choose a **new dedicated directory** beneath the existing private local profile. Initialization refuses an existing unmarked directory, links/junctions, foreign environment/key or overwritten checkpoint. Do not reuse a source/Git/report/recovery-bundle directory. On Windows, its DACL permits the current operator, SYSTEM and Administrators only; later changed/public ACLs fail closed. POSIX uses mode0700/0600. Infrastructure administrators remain trusted operators, not cryptographically incapable of reading data.

```powershell
$FcpPython = 'backend/.venv/Scripts/python.exe'
& $FcpPython scripts/phase2-backups.py initialize --state .local/phase2-test --directory .local/phase2-test/checkpoints
& $FcpPython scripts/phase2-backups.py backup --state .local/phase2-test --directory .local/phase2-test/checkpoints --target-environment fcp-p2-restore
```

Stop on nonzero exit. The operator validates the exact synthetic target/Compose identity, stops only the previously running named owned backend/worker, refuses unknown running application processes and other source-database sessions, then compares complete SQL-row fingerprints, object checksums and effective privacy revisions before/after capture. PostgreSQL17 `pg_dump` is reused from the existing pinned database image; no new package/tool service is installed. The source must remain under the operator's exclusive maintenance window; do not start another shell writer, worker or storage client. The script restarts its previously running applications in `finally`; inspect health after any failure. A known in-flight/uncertain upload or unexplained object prevents success and must be resolved through the existing explicit storage-maintenance procedure.

The recorded result names the exact checkpoint/digest, archive SHA256, creation/expiry and object count. Actual bytes are read back and authenticated before success. A separate `privacy-<checkpoint>.json` is an authenticated **current-at-export** metadata file. It is not permanent proof of freshness and is not packaged inside the historical archive. P2-022 must obtain a fresh manifest/witness directly from the identified current source, check the selected checkpoint/target and apply all relevant denials before private readiness. An old backup plus its old manifest is insufficient.

The current export contains minimal actor/resource/grant/version/epoch/effective-time metadata for engagement closure, eligibility loss, shared-version supersession, consent withdrawal, explicit deletion and retention expiry. It includes effective deadline outcomes even when the worker has not materialized them. It contains no medical payloads, file bodies, keys, phone/email or usable file grants. Authenticity alone is not completeness/currentness: verification compares the signed canonical revision with a separate live-source observation.

## Effective-deletion expiry and physical removal

`expires_at` is the earliest of creation+7days and effective-deletion+7days for any deleted content present or possibly present in controlled database/object versions. Pending physical cleanup does not restart the clock. The builder can exempt a scope only after checking **both** exported database representations and physical object-version inventory; unknown time/coverage refuses publication. Full deleted sections must have no draft/shared body; deleted fields are checked against their version boundary without preserving erased text; later independently entered/consented content is distinct. Delayed retention uses closure+30days as the effective deletion point. Object versions/markers and incomplete parts cannot be inferred absent from a current GET alone.

At equality, expired or future-dated checkpoints cannot be opened/published as recoverable. Copying ciphertext retains the authenticated original deadline. Corrupt/unfinished managed archives have no provable safe deadline and are removed conservatively. Removal verifies actual absence; errors remain failures. A normal host run needs no Docker:

```powershell
& $FcpPython scripts/phase2-backups.py age-out --state .local/phase2-test --directory .local/phase2-test/checkpoints
```

The directory marker/environment and reserved `checkpoint-<UUID>.fcpbackup` filename are required before deletion. Unrelated Git bundles, Phase1 artifacts, academic reports, keys and runtime directories are never recursive cleanup targets. The small non-medical privacy exports may remain as operator records; they never independently authorize restore.

## Windows host scheduling

After initialization and a successful manual backup, register the two ordinary per-user tasks:

```powershell
powershell -NoProfile -File scripts/register-phase2-backup-schedule.ps1 -State .local/phase2-test -Directory .local/phase2-test/checkpoints
```

The generated names bind the exact directory hash. Existing tasks are preserved, never silently replaced. One task creates a daily03:00 local encrypted backup; another runs host age-out every minute, independent of Compose. The scheduled expiry command deliberately removes archives up to120seconds early, avoiding an extra grace period from the ordinary scheduling interval. This shortens availability within the approved **maximum** seven-day policy; it never extends the deadline. Direct/manual age-out and cipher verification keep exact boundary semantics. Tasks run hidden as the current interactive user with no stored login password and no elevated privilege request. A second active directory-maintenance process fails the OS file lock instead of racing publication/removal.

Task Scheduler must be running and the operator logged in for these local interactive tasks. A powered-off/unavailable host cannot physically delete files; `StartWhenAvailable` catches up and restore still refuses an expired artifact. Check `Get-ScheduledTaskInfo`/`LastTaskResult`, archive absence and application health; failure/missed execution is not success or a production availability guarantee. Do not rely on an unregistered/disabled task. The professor setup must register/verify its own schedule. The implementation test registered/executed a uniquely named disposable task, verified actual synthetic archive deletion and preserved an unrelated report, then removed **only that owned verification task**; it did not leave recurring test work scheduled.

For other hosts, an equivalent operator-owned daily command and minute age-out schedule is required and must be actually verified there; no untested cross-platform scheduler support is claimed.

## Recovery limitation

Restore the selected application database and **all Mock provider state together** to a new isolated target. Controlled rollback discards every post-checkpoint synthetic application/financial activity; it does not preserve later provider events or provide production-grade recovery. Current privacy outcomes are the explicit safety exception and must be reapplied from a verified current source. Missing/invalid source, key, checkpoint binding, coverage or currentness keeps private access disabled. P2-022 and the cumulative P2-023 gate must supply actual restore evidence before those criteria are passed.

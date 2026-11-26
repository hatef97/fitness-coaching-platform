# Phase2 local content keys

Actual P2-003 setup,2026-11-26; simplified CP2-01 C02. Existing Phase1 Administrator keys/security remain separate. No rotation/KMS/journal service is required.

For the guarded synthetic Phase2 test environment, `node scripts/prepare-phase2.mjs phase2-test` initializes a new marked target and random private key files under ignored `.local/phase2-test/secrets/`. Repeating setup preserves originals; missing initialized keys require restoration, never regeneration over existing data. Preserve the existing target/keys; do not run setup against unrelated data. Windows host directory ACLs and readonly Docker mounts protect these local secrets; source control is not a key backup. Never copy usable key values into reports, environment examples or commands.

Applications using the helper require:

| Variable | Meaning |
| --- | --- |
| FCP_ASSESSMENT_KEY_FILE | Original32-byte data/file key encoded as base64url; currently `/run/secrets/assessment_key` in the isolated probe |
| FCP_BACKUP_KEY_FILE | Separate original32-byte backup key, same encoding; currently `/run/secrets/backup_key` |
| FCP_DATA_ENVIRONMENT_ID | Stable non-secret local environment identifier bound into encrypted content; probe uses `fcp-p2-test` |

`configured_cipher()` reads these paths and fails closed when absent/invalid or data/backup keys collide. Do not point them at ADMIN_MFA_KEY_FILE or authentication keys. Keep the environment identifier and original keys available for authorized matched-checkpoint recovery; changing the identifier makes old content fail authentication. Backup/export/restore procedures and authenticated current privacy manifest remain P2-021/022 work, not delivered by key loading. The older unused privacy_journal_key file from historical preparation is preserved; it does not create an independent journal or a live privacy barrier.

The isolated mounted-key/real-JSONB check is reproducible with the existing test image and prepared target:

```powershell
docker compose --env-file .local/phase2-test/compose.env -f infra/compose.phase2-test.yaml run --rm --no-deps encryption_probe
```

This starts no storage service, reads original keys without printing them and uses a temporary table on the marked synthetic PostgreSQL target. [Executed evidence](../verification/p2-003/README.md) distinguishes helper correctness from future application/backup acceptance.

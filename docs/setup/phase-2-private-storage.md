# Approved local private storage

Owner approval2026-12-02: [ADR0010](../adr/0010-proposed-silo-academic-storage.md). PGSTY SILO is a MinIO-derived S3-compatible fork, **not official MinIO**. The semester names MinIO; EXT-03 professor confirmation is still required. This is a local synthetic university profile, not a production deployment.

## Artifact, license and delivery obligations

- Distribution: `RELEASE.2026-11-12T00-00-00Z-distroless`; image `docker.io/pgsty/silo@sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd`.
- That digest identifies the published multi-platform manifest. Observed Linux/amd64 image/config ID: `sha256:b66fc699ae680f7fe8a0b5ec374a16fedfc9141da92d07ca845f0e0a8827c09a`. Do not substitute it as a manifest digest. Source commit: `44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b`.
- Keep `minio==7.2.20` in the existing locked backend. No proprietary activation, personal subscription or registration credentials are needed on the observed single-node path.
- [Tagged license](https://github.com/pgsty/silo/blob/RELEASE.2026-11-12T00-00-00Z/LICENSE), [project license/attribution](https://silo.pgsty.com/about/license/), [Corresponding Source at the selected tag](https://github.com/pgsty/silo/tree/RELEASE.2026-11-12T00-00-00Z). Preserve upstream MinIO and PGSTY copyright/license/notices. The distribution identifies AGPL-3.0-or-later; do not relabel it as Hamghadam software or change Hamghadam's own license automatically.
- Merely referring to a separately deployed service is distinct from conveying its image. If distributing a binary/image/offline archive, provide the full applicable license/notices and Corresponding Source through an applicable AGPL section6 mechanism, including the relevant build/install material and source of covered modifications. A link to the tag alone is **not** a verified offline distribution package. Modified network-served versions must also satisfy section13 source-offer requirements. Do not remove upstream source offers. [Observed source notes and limits](../verification/p2-004/silo-compatibility/primary-source-notes.md).
- Before academic delivery P2-024 must demonstrate a clean pinned installation or verify a license-compliant offline package. Cached startup is not proof of a fresh registry pull. Registry pull, publisher signature, attestation validation and reproducible source-to-binary build are not claimed here. Never distribute private `.local` secrets, volumes or runtime data with an offline image.

## Prepare and start only this isolated service

Prerequisites: the existing guarded Phase2 target from `node scripts/prepare-phase2.mjs`, prepared backend test image and Docker Linux engine. Preserve an initialized target's original secrets; never regenerate missing keys over data. Fresh hosts follow the Phase2 foundation setup first.

```powershell
$FcpStorageArgs = @('--env-file', '.local/phase2-test/compose.env', '-f', 'infra/compose.phase2-test.yaml', '-f', 'infra/compose.phase2-storage.yaml')
docker compose @FcpStorageArgs config --quiet
docker compose @FcpStorageArgs run --rm --no-deps silo_init
docker compose @FcpStorageArgs up -d --no-deps silo
docker compose @FcpStorageArgs ps silo
# Continue only after silo is healthy.
docker compose @FcpStorageArgs run --rm --no-deps silo_bootstrap
```

Stop on an unsuccessful command. Never use `--remove-orphans`, bulk profile startup, volume removal, or the historical rejected MinIO/evaluation profiles. `phase2_silo_data` is a **new separate volume**; the old `phase2_minio_data` remains untouched. `silo_init` refuses a nonempty volume owned by an unexpected UID; it never recursively changes/deletes contents. Root SDK credentials are confined to guarded provisioning and the explicit one-shot [operator maintenance process](phase-2-storage-maintenance.md), never web/worker. SILO itself is internal-network-only with no host ports, console disabled, non-root UID10001, read-only root and bounded tmpfs/memory. Its health command is `/usr/bin/silo healthcheck`.

Normal bucket `fcp-phase2-private` is private, with versioning disabled. Unexpected public policy/versioning causes provisioning to fail rather than silently overwrite it. Runtime credentials can read/write/delete/list only `fcp-p2-test/` objects, without bucket administration. The stricter provider policy parser rejected an unnecessary bucket-multipart-list action during setup; that action was removed. Actual single/multipart SDK compatibility remains documented in the evaluation; orphan maintenance must not assume unsupported IAM actions or pagination guarantees.

## Application and upload boundary

The adapter reads mounted `FCP_STORAGE_ACCESS_KEY_FILE`/`FCP_STORAGE_SECRET_KEY_FILE`, plus `FCP_STORAGE_ENDPOINT=silo:9000`, `FCP_STORAGE_BUCKET=fcp-phase2-private`, `FCP_STORAGE_TLS=0` and `FCP_DATA_ENVIRONMENT_ID=fcp-p2-test`. Plain HTTP is confined to the private Docker network; never expose storage externally. The object namespace is `environment/engagement-UUID/attachment-UUID`; SDK errors are reduced to a safe unavailable code. It stores ciphertext, not original file names or medical metadata. No browser presigned object URL is created.

The ASGI application enables multipart uploads only with `FCP_PRIVATE_UPLOADS_ENABLED=1`, `TMPDIR=/tmp` and an actual tmpfs mount no larger than64MiB; otherwise uploads remain unavailable or startup fails closed. The Phase2 browser profile has one Uvicorn worker,16 connection admission limit, two simultaneous uploads,30s cumulative body deadline,10MiB file plus64KiB multipart body limit and64MiB tmpfs. The small16KiB body limit remains for other API requests. Temporary pre-auth spooling is allowed; media decoding/storage still require session, CSRF, ownership and current engagement/consent checks in017. An oversize/timeout/disconnect/cancel closes Django's body spool. Protected processing timeout and actual product upload are017 work.

Signed **application** grants bind actor, session, attachment, current epoch and shared revision for60s. The signature is never sufficient authorization.018 must resolve current attachment ownership/eligibility/deletion/consent on every new request and recheck after storage IO. An already-authorized response may finish after revocation; downloaded copies cannot be recalled. Use shared-origin authenticated fetch, no-store/nosniff/attachment headers and safe generated names. No product file route is exposed by004; its real-storage/current-consent gateway fixture exists only in tests.

## Reproduce targeted integration

Set `FCP_PHASE2_EVIDENCE_DIR` to an existing absolute evidence directory and `FCP_STORAGE_STATE_DIR` to the prepared absolute `.local/phase2-test` path. Keep the existing isolated PG/Redis/Mailpit services running; serialize pytest jobs against that target.

```powershell
docker compose -f infra/compose.test.yaml -f infra/compose.p1003-test.yaml -f infra/compose.p1004-test.yaml -f infra/compose.phase2-core-test.yaml -f infra/compose.phase2-storage-tests.yaml run --rm --no-deps test_runner pytest apps/assessments/tests/test_object_store.py apps/assessments/tests/test_file_grants.py apps/assessments/tests/test_upload_boundary.py -q -o cache_dir=/tmp/pytest-cache
```

The storage tests require `FCP_STORAGE_TEST=1` from this overlay; skips do not establish acceptance. SDK all-version absence is an observed check, not a promise that an uncertain in-flight writer has stopped.019/020 own writer settlement, durable pending cleanup and verified deletion;021/022 own full matched application/ALL-Mock backup/current-manifest restore. Do not infer their completion from primitive storage tests.

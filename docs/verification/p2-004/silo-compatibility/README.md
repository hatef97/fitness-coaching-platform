# SILO ordinary compatibility assessment and proposed adoption

2026-12-02. **Evaluation complete; adoption awaiting owner decision.** Baseline `phase-2`, HEAD `91d8fb873350f9b9b3be4c5a85a8a28e54399f73`; P2-015/P2-016 and all15completed tickets preserved. P2-004 remains blocked pending separate adoption and its remaining implementation. All98final Phase2 acceptance sets remain unverified. No application code, final dependency/runtime configuration or approved contract changed.

## Recommendation and academic qualification

**Recommend adoption for the approved local, exclusively synthetic university demonstration**, subject to explicit owner acceptance of [proposed ADR0010](../../../adr/0010-proposed-silo-academic-storage.md). Do not use this recommendation as adoption authorization. The semester source names MinIO ([permanent rules/source table](../../../PROJECT_RULES.md#4-exactly-four-delivery-phases)); SILO is a maintained MinIO-derived fork and **not official MinIO**. Record this substitution prominently in technical/academic delivery; no professor-equivalence approval is invented. Functional, privacy, authorization and financial contracts remain unchanged.

Candidate: **`RELEASE.2026-11-12T00-00-00Z-distroless`**, source commit **`44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b`**, official [repository](https://github.com/pgsty/silo) and [release](https://github.com/pgsty/silo/releases/tag/RELEASE.2026-11-12T00-00-00Z).

```text
docker.io/pgsty/silo@sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd
```

The cached Linux/amd64 image ID is `sha256:b66fc699ae680f7fe8a0b5ec374a16fedfc9141da92d07ca845f0e0a8827c09a`. Its RepoDigest, OCI labels and actual `silo --version` match the publisher's distroless digest/tag/source commit; the binary reports Go1.27.4 and AGPLv3. [Actual identity/isolation](cached-artifact-and-isolation.json). This establishes observed content identity against publication, not independently verified publisher signatures or a reproducible source-to-binary build.

## Actual functional results

New project `fcp-silo-compat-850394ed9b86`, two fresh named volumes and fresh independent synthetic credentials. Only the test environment was started/restarted; no original volume was mounted. Both instances ran as UID/GID10001 with read-only rootfs/tmpfs, no host ports, internal-only Docker network and Console disabled. No activation key/account/license service was supplied. Existing Windows Docker Desktop/Linux containers workflow and cached project client image were reused; no package installation or server build.

| Check | Observed result / evidence |
| --- | --- |
| Docker Compose, startup, health | [Config](compose-validation.json), [new-volume init](fresh-volume-initialization.json), [startup](single-node-startup.json) exit0. [Built-in healthcheck](readiness.json) reported both healthy after two2-second readiness intervals |
| Existing Python environment | [Client identity](cached-client-environment.json):MinIO SDK7.2.20, cryptography50.0.2, Python3.14.10; same locked libraries, not a new client |
| Private bucket/scoped identity | Root-only bootstrap created private bucket without public policy, runtime user limited to the named bucket/object operations. Ordinary unauthenticated GET403; no forged requests or unauthorized write experiments |
| Valid synthetic files | [Functional run](standard-functional-compatibility.json): authenticated JPEG/PNG/PDF PUT/GET/list/delete; existing `AssessmentCipher` encrypted/decrypted file bytes with current AAD context; no real user data |
| Normal size/multipart | [Additional standard SDK check](restart-and-standard-multipart.json):10MiB synthetic plaintext →13,981,139-byte encrypted JSON envelope, normal authenticated multipart PUT/download/decrypt/delete passed with one upload thread. This is storage-size compatibility, not application media validation/quota acceptance |
| Persistence | Same additional check after restarting only evaluation services: original private bucket and scoped identity worked **without bootstrap**, proving those persisted on the evaluation volumes |
| Object version behavior | Default versioning disabled. In a separate synthetic version-enabled bucket, two versions plus one delete marker were observed and individually removed; all-version listing became empty |
| Backup/recovery primitive | Encrypted logical object archive restored through ordinary S3 APIs to the separate recovery instance; ciphertext and decryptable content matched. Backup key separate from data key |
| Deletion primitive | GET returned NoSuchKey and all-version listing was empty for created objects after deletion. This is API-visible absence, not forensic erasure or completed019physical-cleanup acceptance |
| Resources | [Post-run snapshot](resource-snapshot.json):candidate166.6MiB/384MiB, recovery165.1MiB/384MiB, about0.1% CPU each at that moment. Not peak/benchmark/SLA or a general sizing guarantee |

The production `PrivateObjectStore` adapter does **not yet exist** in the delivered application. These results prove the existing SDK and cipher can support its approved operations; they do not falsely claim implemented adapter, ASGI upload, Django file gateway, revocation or quota flows. P2-004/017/018 still own them.

## Ordinary documentation, licensing and provenance

[Primary-source notes](primary-source-notes.md) retain exact official release/LICENSE/download/compatibility links and documented single-node limits. Public release assets list checksum manifests, archive/package SBOMs and Sigstore bundles; publishing workflows describe image SBOM/provenance generation. Their presence/configuration is documented, **not independent validation of those attestations or the complete image dependency inventory**. No specialized scan, penetration test or vulnerability reproduction was performed; the historical specialized script was neither changed nor executed.

The [actual tagged license](https://github.com/pgsty/silo/blob/RELEASE.2026-11-12T00-00-00Z/LICENSE) is GNU AGPLv3; [project licensing](https://silo.pgsty.com/about/license/) identifies AGPL-3.0-or-later. The documented distribution has no proprietary activation requirement, and the isolated runtime succeeded without an activation credential or public network. Keep copyright/license notices and satisfy Corresponding Source obligations when conveying images/binaries, including applicable build material; a Docker digest or a bare upstream link is not automatically every compliant redistribution mechanism. Unmodified image pulling and modified network-serving obligations should be documented accurately. This is ordinary license assessment, not legal certification; Hamghadam's license is unchanged.

The publisher's current [release notes](https://silo.pgsty.com/release/silo-20261112/) report fixes and retain limitations for multipart pagination/retry headers and multi-site/replication behavior. The demonstrated single-node ordinary SDK path succeeded; advanced replication, Object Lock and production availability are outside this demo. Published patch claims are not an independent security certificate. Do not revert to the rejected original OSS image.

**Network/provenance limitation:** a direct anonymous registry metadata fetch from this host did not complete successfully. The initial Python request was cancelled after excessive network wait; a bounded curl attempt also failed ([record](registry-and-release-identity.json)). A fresh registry pull on the professor's computer is therefore **not verified here**. The official release publication and cached artifact identity remain observed. Initial Docker/image/dependency downloads need network access; if distributing an offline image, preserve source/license obligations. No personal paid activation account is required by the evaluated service. Published arm64 images were not executed; actual runtime proof is Linux/amd64 on this Windows host.

## Approved backup/restore contract remains

S3 object enumeration/read/write/delete, explicit versions and ciphertext portability provide the required **primitives**. P2-021/022 must still implement and actually verify a quiescent matched PostgreSQL+ALL-Mock+object checkpoint, encrypted bundle, current operator privacy manifest/integrity/freshness, fail-closed restored private access and reapplication of all five revocation causes. Preserve30-day assessment retention and the earliest of backup creation+7days or relevant effective deletion+7days, including pending physical cleanup. This assessment does not mark those acceptance criteria passed or claim production financial disaster recovery.

## Changes required only after adoption approval

1. Accept ADR0010 with explicit academic qualification; update README/current D23 pointer and the affected TP8/TP13/TP14 and ADR0007-0009 distribution references without rewriting the original PDFs or historical evidence.
2. Pin the exact image digest in the application's approved Compose profiles; retain private networking, local generated credentials/keys, root-only bucket/user bootstrap, scoped runtime credentials, non-root persistent-volume permissions and built-in distroless healthcheck. No curl/shell assumption in the distroless image.
3. Keep `minio==7.2.20` and existing locks unless a subsequently demonstrated requirement justifies a change. Implement the narrow adapter and existing gateway/upload seams; never return direct browser storage URLs or weaken current-request authorization/revocation.
4. Update storage terminology/source references in P2-004/017-025 and applicable FR056-062/NFR003/008/012/016 acceptance references. Keep all28IDs/dependencies/98ACs/72stories/product decisions stable; no new feature or weaker test outcome.
5. Add accurate third-party attribution/license/Corresponding Source delivery instructions, reproducible clean setup and applicable real storage integration tests. Then continue the existing ticket loop; adoption alone does not complete004or final release verification.

## Reproduce the isolated evaluation

Requires the existing locked project backend image `fcp-phase2-backend-test` from P2-001, Docker Desktop Linux containers and the public pinned candidate image. No storage adoption is implied. [prepare-evaluation.py](prepare-evaluation.py) creates a **new ignored directory** and credentials; it never replaces old keys. From repository root:

```powershell
$FcpSilo = & backend/.venv/Scripts/python.exe docs/verification/p2-004/silo-compatibility/prepare-evaluation.py | ConvertFrom-Json
$FcpSiloArgs = @('--env-file', $FcpSilo.env_file, '-f', 'docs/verification/p2-004/silo-compatibility/compose.yaml')
docker compose @FcpSiloArgs config --quiet
docker compose @FcpSiloArgs run --rm --no-deps initialize
docker compose @FcpSiloArgs up -d --no-deps storage recovery
docker compose @FcpSiloArgs ps
# Wait for both built-in healthchecks to be healthy before the next command.
docker compose @FcpSiloArgs run --rm --no-deps check
docker compose @FcpSiloArgs restart storage recovery
# Wait for healthy again. This check uses existing IAM/bucket, no bootstrap.
docker compose @FcpSiloArgs run --rm --no-deps check python /proof/large-object.py
docker compose @FcpSiloArgs stop storage recovery
```

Stop on an error, preserve its actual result and do not rerun initialization on populated volumes. No `down -v`, prune, existing data migration or original service restart. Application/gateway and full operational verification remain after approval. Existing historical `infra/compose.silo-evaluation.yaml`, `scripts/verify-silo-evaluation.py` and failed old security-evaluation records are preserved separately and are **not this routine evaluation's commands or evidence**.

## Preservation and closure

[Preparation-helper execution](fresh-preparation-helper.json) verified creation of another new ignored credential directory only; it did not start a second Docker environment. [Evaluation stop](evaluation-services-stopped.json) stopped only this run's two evaluation services and retained both new volumes. [Preservation verification](preservation-verification.json):branch/HEAD unchanged, zero tracked/staged changes, hashes of15completed tickets/checkpoint/rules/locks unchanged, both historical untracked evaluation files unchanged and all originally running containers still running. No original data/volume removed, source implementation changed or Git release operation performed. [Initial tracked-file hash baseline](preservation-baseline.json) and [package integrity checks](package-integrity.json) retain the evidence scope. This package is a proposed decision, not a second current-status authority.

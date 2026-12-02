# SILO: bounded primary-source dependency notes

Observation date: **2026-12-02**. Codex research only, using ordinary official documentation, release metadata, LICENSE and publishing workflows. No delegation, Docker execution, installation, tests, specialized security investigation or artifact/signature verification. This file does not establish application compatibility, approve SILO adoption, change the storage gate or alter the **15 completed tickets**.

## Candidate and published release identity

**Recommendation: retain the cached November 12 distroless candidate for the parent's separate functional evaluation.** The [official releases listing](https://github.com/pgsty/silo/releases) marks `RELEASE.2026-11-12T00-00-00Z` (SILO 20261112) latest; no newer server release was observed. The [release page](https://github.com/pgsty/silo/releases/tag/RELEASE.2026-11-12T00-00-00Z) identifies source commit [`44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b`](https://github.com/pgsty/silo/commit/44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b), Go 1.27.4 and embedded Console 2.7.2. These are published identities, not a local build-to-image verification.

The same release page publishes these Docker Hub multi-architecture manifests (`linux/amd64`, `linux/arm64`):

| Variant / versioned tag under `docker.io/pgsty/silo` | Published manifest digest |
| --- | --- |
| Standard: `RELEASE.2026-11-12T00-00-00Z` | `sha256:c20d112390b9a9ce8c11b8af95ad35bcaa62f4759663c09c936cd8d2b511f329` |
| Distroless: `RELEASE.2026-11-12T00-00-00Z-distroless` | `sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd` |

Thus the supplied cached reference `docker.io/pgsty/silo@sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd` matches the **published distroless manifest**, not the standard variant. Its actual cached contents/platform were not inspected. A digest identifies content; matching a published digest alone does **not** establish cryptographic publisher authenticity or source provenance.

## Checksums, SBOM and provenance

The [expanded release assets](https://github.com/pgsty/silo/releases/expanded_assets/RELEASE.2026-11-12T00-00-00Z) visibly list archive/package checksum manifests, archive/package `.sbom.json` files, and these bundles (prefix `silo_20261112000000.0.0_`): `checksums.txt.sigstore.json`, `provenance.sigstore.json`, `packages_checksums.txt.sigstore.json`, `packages_provenance.sigstore.json`. Listing observed; contents and signatures not verified. Archive/package SBOMs are not evidence of the complete container inventory.

The [tagged Docker publishing workflow](https://github.com/pgsty/silo/blob/RELEASE.2026-11-12T00-00-00Z/.github/workflows/docker-release.yml) packages published binaries after checksum and GitHub attestation checks tied to the release source. It configures per-architecture SPDX SBOM generation/registry attestations and provenance attestations for both multi-architecture manifests. The [tagged binary release workflow](https://github.com/pgsty/silo/blob/RELEASE.2026-11-12T00-00-00Z/.github/workflows/release.yml) also configures provenance permissions and source-identity checks. Workflow configuration is observed publication intent, not proof that this cached image's attestations were retrieved or validated. **Image attestation/SBOM payloads were not obtained in this task.**

## License and activation

The actual [tagged LICENSE](https://github.com/pgsty/silo/blob/RELEASE.2026-11-12T00-00-00Z/LICENSE) contains GNU AGPL version 3. The [official license page](https://silo.pgsty.com/about/license/) identifies Server, Console and mcli as **AGPL-3.0-or-later**, with no added restrictions/open-core carve-outs. The [manifesto](https://silo.pgsty.com/about/manifesto/) says the released server/client/console are complete and free, with no download registration wall or feature paywall. The [compatibility documentation](https://silo.pgsty.com/compatibility/server/) documents disabled registration/call-home behavior. Together with the ordinary startup instructions, these support **no documented proprietary activation requirement**; runtime behavior was not tested.

General license guidance, not a legal determination: redistribution is permitted subject to AGPL obligations. Preserve copyright/license/notices; when conveying binaries or images, provide Corresponding Source through a compliant section 6 mechanism, including relevant build material. Modified network-served versions must offer their Corresponding Source to remote users under section 13. The project's position that S3 API use does not make an application derivative is explicitly its interpretation, not legal advice. This note does not determine the platform's licensing or approve redistribution. [License sections 1, 4–6, 13](https://raw.githubusercontent.com/pgsty/silo/RELEASE.2026-11-12T00-00-00Z/LICENSE), [project interpretation](https://silo.pgsty.com/about/manifesto/).

## Documented single-node setup and limits

The [current download guide](https://silo.pgsty.com/download/) documents one container running `server /data --console-address :9001`, persistent `/data`, `MINIO_ROOT_USER`/`MINIO_ROOT_PASSWORD`, S3 port 9000 and Console port 9001, including Compose examples. Standard images bundle mcli/curl/shell; distroless uses built-in `silo healthcheck` probes. Readiness alone does not establish signed S3 I/O. These are documented instructions, not executed setup evidence.

The [architecture guide](https://silo.pgsty.com/operations/concepts/architecture/) supports single-node deployment but explains loss of service when that host fails; even a supported two-drive `EC:1` arrangement loses write availability on either drive failure. The [tagged README](https://github.com/pgsty/silo/blob/RELEASE.2026-11-12T00-00-00Z/README.md) calls for unique credentials, TLS, independent backups and tested recovery; its quick-start still names November 9, so use current release identities above. It claims preserved S3/`MINIO_*` compatibility while upstream MinIO/MC compatibility remains best effort. None proves the platform's storage behavior.

## Ordinary published patch disposition

The [security chronicle's published summaries](https://silo.pgsty.com/blog/security/) report SN-2026-020 through SN-2026-025 shipped in Server 20261112, covering bulk-delete/Object Lock, service-account policies, tagging authorization, streaming authentication and attribute/archive authorization; SN-2026-025 also involves Console 2.7.1/2.7.2. This records maintainers' disposition only. No exploit material or independent security analysis was pursued.

The [November 12 release notes](https://silo.pgsty.com/release/silo-20261112/) retain explicit limits: multipart-upload prefix/pagination, multi-site delete-marker purge, replayed replicated bucket creation and multipart-completion retry headers. Explicit-version bulk deletion is sequential; timeouts do not prove a write failed to commit; the release adds no distributed fencing and cannot recover earlier deleted data or stripped policies. It also documents stricter policy validation and upgrade precautions. Retention of the latest candidate is based on these published release facts, **not an assertion that critical vulnerabilities are absent**.

## Access and conclusion limits

The [Docker Hub tag listing](https://hub.docker.com/r/pgsty/silo/tags?name=RELEASE.2026-11-12T00-00-00Z) was inaccessible through the web tool; image identities above come from official release publication, not a live registry lookup. GitHub's main workflow tree and release/tag API endpoints were not readable through that tool; official raw workflow files and rendered release/commit pages supplied the cited evidence. The old `/blog/release/silo-20261112/` route returned no readable body; `/release/silo-20261112/` was readable. No additional investigation was attempted to compensate.

This is sufficient ordinary documentation support to **keep evaluating the existing pinned distroless candidate**. Functional compatibility and the separate owner-controlled qualification/adoption decision remain with the parent; application/configuration, tickets, ADRs, status and Git were not changed.

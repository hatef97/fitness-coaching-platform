# Proposed v0.2.0 checkpoint — awaiting P2-028 authorization

Prepared 2026-12-13. This document proposes operations; it is not permission to perform them. [Final reconciliation](../verification/p2-027/acceptance-reconciliation.md), [candidate content manifest](phase-2-v0.2.0-candidate.json), [owner-approved report identities](../verification/p2-026/owner-approval.json).

## Actual checkpoint before release

- Branch: `phase-2`.
- HEAD: `dd9a96cf9e1458e7e60932f5e8bc2c72f71c1c1b` — reviewed P2-025 development milestone, **not** the final approved report revision or a v0.2.0 release.
- Current worktree extends HEAD with the P2-026 report presentation correction, exact owner approval and P2-027 dossier. The full file content list and SHA-256 values are in the candidate manifest. There is no final release commit SHA to report yet.
- Stable release remains `v0.1.3`, peeled commit `ae1e38f4ba46230f8f7dccc39582d675681db106`; its existing tag object and all stable tags must remain unchanged.
- P2-AC-098 is pending. The two historical untracked evaluation files `infra/compose.silo-evaluation.yaml` and `scripts/verify-silo-evaluation.py` are preserved and excluded from the candidate. Do not read/run/stage them.

The HTML, PDF and inputs are frozen to the owner's exact approval. Their embedded assembly-time pending status is historical; approval and reconciliation are separate supplements. Do not run either report builder or PDF generator as routine release preparation.

## Proposed separately authorized local procedure

1. Obtain an explicit P2-028 grant covering the intended **local candidate commit, annotated `v0.2.0` tag, source bundle and recovery verification**. Identify the requested scope. Merge to another branch, push/publication, deployment and SILO binary redistribution require their own covering authority. No permission is inferred from this proposal.
2. Review the open academic qualifications, especially required EXT-03 professor confirmation, before asserting unqualified academic delivery. Record actual resolution if obtained; preserve the limitation otherwise. Check that any formal phase-completion claim satisfies PROJECT_RULES, all eight deliverables and AC098. An authorized technical checkpoint does not invent professor acceptance or silently resolve an open qualification.
3. Recheck the approved three artifact identities and current candidate file hashes. Read actual branch/HEAD/status. Confirm no application/configuration/migration/dependency change since applicable P2-023/P2-024 verification; run only affected checks if a new change exists. Preserve the current source/evidence applicability record. If a fresh runtime demonstration is required, first establish Docker availability and the health of the exact owned demo, then follow the recorded synthetic procedure; do not reset quotas, replace secrets or perform disruptive host recovery implicitly.
4. Complete final allowlist/hygiene review. Preserve original keys/data/volumes/history and prior report snapshots. Stage only the reviewed candidate paths, excluding the two historical probes, `.local`, secrets/OTP/Admin factors, runtime refs, databases, private backups and unrelated work. Use a structured path list, never broad `git add .`. Public publication still needs the owner's outstanding privacy/licensing review.
5. Once authorized, create the local candidate/delivery commit on `phase-2`, then record its **actual** SHA. Verify the committed snapshot contains the exact approved pair and full candidate contents. The release candidate metadata may need a separately identified release-checkpoint record; never insert a guessed or self-referential final commit hash into the frozen report. If release metadata changes require another authorized commit, identify its actual final source consistently before tagging.
6. Confirm `v0.2.0` does not exist; if it does, stop and inspect it rather than overwrite it. Create an annotated tag only after all applicable checks and authorization are satisfied. Record actual tag object SHA and peeled target. Verify existing stable tags/commits are unchanged and no unrelated path was committed.
7. Produce a local source-only bundle with explicit release/branch refs, for example `git bundle create <new-source-bundle> refs/heads/phase-2 refs/tags/v0.2.0`. Never bundle `--all` or T3 runtime refs. Record bundle hash and `git bundle verify`. This is a source recovery artifact; it is not a database/file backup, SILO image, or public upload.
8. Recover that bundle into a **new unused** directory. Verify refs/tag object/peeled SHA and exact recovered report, source and manifest bytes against the committed snapshot. Confirm no private runtime data or image/offline package was conveyed. Do not overwrite the working repository or existing recoveries.
9. Record only actual successful operations in a new immutable release-checkpoint record, with recovered identities and retained academic/verification limits. Complete P2-028/AC098 only when all required authorized checks succeed. Any failure leaves the release gate incomplete. Update root status truthfully; professor acceptance and public publication remain separate.

No commit, tag, source bundle, recovery, merge, push or deployment has been performed as part of P2-027. The live Docker engine is currently unavailable; historical passing runs remain source-qualified evidence, not an assertion of present health. The source-only recovery procedure above is proposed and unexecuted.

## SILO boundary for release packaging

The setup references the owner-approved digest. Clean pinned cached-artifact/new-volume installation is recorded; fresh registry pull, publisher signatures/attestations and source-to-binary reproduction remain unverified. The source-only Hamghadam checkpoint does not include a SILO binary/image. Adding one changes the packaging scope and requires a verified license/notices/Corresponding Source mechanism and relevant build/install material before conveying it. Preserve upstream source offers; do not claim offline binary compliance from a tag URL alone.

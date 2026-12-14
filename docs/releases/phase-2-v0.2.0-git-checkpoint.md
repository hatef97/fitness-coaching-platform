# Authorized local Phase 2 v0.2.0 checkpoint

Owner authority: 2026-12-14, [explicit scope](../verification/p2-028/owner-authorization.json). This supersedes the former P2-028 authorization hold, without changing the approved product contract or authorizing Phase3, merge, push or deployment.

## Source and approval boundaries

The approved6009-file candidate at `dd9a96cf9e1458e7e60932f5e8bc2c72f71c1c1b` matched every byte before release metadata changes. Its [original manifest](phase-2-v0.2.0-candidate.json), exact P2-026 approval and P2-02797-pass reconciliation remain historical evidence. The final release adds authority/checkpoint/recovery/status metadata only; application/configuration/migrations/dependencies and the approved HTML/PDF/inputs remain unchanged.

The report's `v0.2.0-candidate`,95/3 assembly narrative and as-generated flags are intentionally frozen. Actual owner approval, subsequent acceptance and stable local Git identity are supplied by the separate final checkpoint/recovery records. Do not regenerate the approved pair just to replace its version label.

## Executed preflight

[Preflight](../verification/p2-028/preflight.json) confirms phase-2/actual HEAD/empty index, exact6009 candidate identities, absentv0.2.0tag and unchanged old tags. [Acceptance recheck](../verification/p2-028/acceptance-preflight.json) retains all97passes with source-matched earlier executions; no new runtime/test pass is invented. [Hygiene](../verification/p2-028/hygiene-check.json) checks443 known private values and JWT patterns across6009currentfiles and5531reachablehistoricalblobs, with0hits/0prohibitedpaths. This bounded check does not claim a comprehensive public privacy/security audit.

## Local release and proof sequence

1. Commit the complete reviewed candidate plus authorized release-preparation metadata using a manifest-derived explicit path allowlist. Preserve the two unrelated historical probes outside commits. Preserve all prior tags, main and remote refs.
2. Create annotated `v0.2.0` on that intended complete source/report release commit, after checking the staged/committed bytes and tag absence. Never overwrite or move it.
3. Create an explicit-ref source bundle (`phase-2` and `v0.2.0` only) and perform an actual new-directory restoration, full object/source identity and approved-report checks. No runtime databases, user objects, private configuration or SILO image are part of the bundle.
4. Only after actual success, record P2-028/AC098 closure and the source-bound release/recovery evidence in a separate documentation-only commit on `phase-2`. This bookkeeping commit may advance branch HEAD beyond the immutable release tag; it does not change the release payload or retag it. Release SHA and documentation HEAD must be reported separately.
5. Create the final recoverable source bundle with both the release tag and resulting documentation branch tip, then independently restore and verify both identities. Its final hash/size and post-commit receipt are written outside the versioned payload to avoid a bundle containing its own hash. The final receipt is a companion delivery artifact.

The actual release/tag/source-bundle identities are reported from executed Git/recovery receipts, never guessed into a self-referential commit. [Recovery verifier](../verification/p2-028/verify-bundle.py) uses a new unused ignored directory, no shared objects, no overwrite/force and removes the restored local `origin`; it changes no original refs or services.

## Retained qualifications

EXT01/02/03, missing student/professor/university/department/semester metadata and the documented SILO provenance/distribution limits remain unchanged. Technical local release completion is separate from professor acceptance, unqualified academic approval, production readiness and public publication. The clean pinned cached-image/new-volume installation is historical executed evidence; fresh pull, publisher signature/attestation, source-to-binary reproduction and compliant offline binary redistribution remain unverified. This source bundle conveys no SILO binary/image. Preserve attribution, applicable license/Corresponding Source documentation and any future conveying obligations.

Docker availability and fresh runtime behavior are not re-certified by source bundle recovery. Existing97passes apply through unchanged product/source identities; actual Git/artifact/recovery success supplies AC098. Stop after this local release; no Phase3 work.

# P2-028 completed local release

Owner local release authority2026-12-14 was exercised after successful mandatory preflight. **28 tickets and98 acceptance sets are complete for the local technical delivery.** Professor acceptance, unqualified academic approval and production readiness are not claimed. No Phase3 work was started.

## Actual immutable release identity

- Release: annotated `v0.2.0`.
- Release payload commit: `d80f2214d9d8f1db62e3fb04800af34c55ea1f7d`.
- Annotated tag object: `22b640721ae7234e2f1e5a8dd2e292693045068f`.
- Peeled tag target: `d80f2214d9d8f1db62e3fb04800af34c55ea1f7d`.
- Later `phase-2` HEAD records documentary closure only; the release tag is never moved. The final external source bundle includes both this release tag and the resulting documentation branch tip.

[Final acceptance/qualifications](../../releases/phase-2-v0.2.0-acceptance.json), [complete98-row ledger](final-acceptance-case-index.json), [72-story/17-Q closure](final-traceability.json), [release protocol and historical snapshot explanation](../../releases/phase-2-v0.2.0-git-checkpoint.md). The candidate label/95-3 snapshot in the owner-approved report remains unchanged; final source-bound records establish its approved local release context.

## Executed checks and actual recovery

[Preflight](preflight.json) verifies all6009 candidate identities, original HEAD/branch/empty index, absent release tag and preserved existing tags. [Acceptance](acceptance-preflight.json) preserves all97 prior passes and42 input hashes without inventing a new application run. [Hygiene](hygiene-check.json) finds no443 known private values, JWT patterns or prohibited paths in6009 files and5531 reachable history blobs. It is a bounded check, not certification of public publication/privacy.

[Index check](index-check.json) verifies6018 explicitly allowlisted staged paths and every raw Git blob byte. `git add` returned1 for the ignored parent of already-tracked public framework static assets; the exact complete index/path set was independently checked, with no force staging or contract exclusions. Full whitespace diagnostics found only eight byte-frozen historical report/archive receipts already in the exact approved6009 candidate. Those original bytes were preserved; the focused new-source/release-metadata whitespace check passed. No product/configuration/migration/dependency change was introduced.

[First actual recovery](first-recovery.json) restored the complete release bundle into a new directory with no shared objects, verified both exported refs, tag type and peel, the entire release tree and all6018 checkout files, and rechecked exact HTML/PDF/input hashes. `git fsck --full` passed, restored worktree was clean and its local `origin` was removed. [External checkpoint](external-payload-checkpoint.json) records the identical bundle copied to a new exclusive file outside the working repository and independently verified there.

The first verified source bundle is129557070 bytes with SHA256 `0d1bca57f0b0bf928ddbc772a8deb38de668994feb028511b7f07812520760fb`. It proves the release payload before documentary closure. The final source bundle additionally includes the documentation branch tip; its actual final bytes/hash/ref identities and second recovery are recorded in the **external companion `<final-bundle>.checkpoint.json`** after that commit. Keeping that receipt outside the versioned payload avoids a bundle containing its own hash. Both are local source recovery artifacts, not runtime/database/user-file backups.

Reproduce final bundle verification using the recorded actual identity values and a new unused destination:

```powershell
backend/.venv/Scripts/python.exe docs/verification/p2-028/verify-bundle.py --bundle <actual-final-bundle> --target .local/releases/v0.2.0/<new-unused-recovery> --head <actual-documentation-HEAD> --release d80f2214d9d8f1db62e3fb04800af34c55ea1f7d --tag-object 22b640721ae7234e2f1e5a8dd2e292693045068f --output .local/releases/v0.2.0/<new-receipt>.json
```

## Qualifications and review limits

EXT01/02/03 and missing academic cover metadata remain explicit. Required professor confirmation of the MinIO-derived SILO substitution is not invented. Historical clean pinned cached-artifact/new-volume installation remains the executed proof; no fresh registry pull/signature/attestation/source-to-binary match or compliant offline binary package is claimed. No SILO binary/image, credentials, private configuration, runtime database or user files are conveyed by the source bundle. Existing dependency locks, licensing/attribution/source-offer documentation and Vazirmatn license remain included. Public publication/privacy/licensing decisions are still separate.

[Independent review](independent-review.json): Standards0/Spec0, source/evidence review only; reviewers did not execute the recovery or tests. Parent executed the recorded Git/source/bundle/recovery checks. Product tests and runtime behavior were not freshly rerun; unchanged source identities preserve applicability of the earlier actual97-pass evidence.

The observed release lessons are to preserve approved byte identities even when archive formatting triggers cosmetic diagnostics, and distinguish immutable release payload, later documentary closure and external bundle receipts. No installed skill/global instruction was modified.

All earlier Phase1 tags, main and remote refs, private keys/data/volumes and the two unrelated untracked historical probes are preserved. **No merge, push, deployment, force/history rewrite, tag overwrite or Phase3 occurred. Stop after the local release.**

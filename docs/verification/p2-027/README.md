# P2-027 final reconciliation dossier

The owner approved the exact report and authorized P2-027 on 2026-12-13. [Final reconciliation](acceptance-reconciliation.md), [98-row ledger](acceptance-case-index.json), [72-story/17-decision traceability](traceability.json), [storage qualifications](storage-qualification.json), [release procedure](../../releases/phase-2-v0.2.0-checkpoint-proposal.md). The approved report and all42 inputs are frozen and unchanged.

## Executed verification

Run from the repository root with the existing locked backend Python:

```powershell
backend/.venv/Scripts/python.exe docs/verification/p2-027/verify-candidate.py
```

[Actual receipt](verification.json) records the date, actual HEAD/branch/stable refs, three owner-approved identities, seven artifact/tool hashes,42 unchanged inputs, original95 ledger rows,98 unique AC/requirement pairs,72 stories,17Q mappings,28tickets/31acyclicedges,708 source-matched product/test/tool files and517 mapped test nodes present in the actual cumulative XML. It checks recorded899/158 XML and20/23/1 browser outcomes without claiming new executions or summing overlapping counts. It also checks the32-table/305-column catalog and corrected clean-pinned-install receipt/three unchanged drivers. Product suites and runtime were not rerun for this documentation-only delta.

The first reconciliation check caught an assembly decoding issue: Windows default text decoding changed Unicode provenance fields when copying the ledger. The derivative was rebuilt using explicit UTF-8 and the exact original95-row equality check passed. The original ledger/evidence/report files were never edited. This is a corrected dossier-generation failure, not an application test failure.

Bounded read-only Docker calls failed because the engine named pipe is absent; [storage record](storage-qualification.json) preserves that result. No Docker restart, image pull, volume/data change or service operation occurred. Existing source-qualified operational evidence remains historical, and current runtime availability is not certified.

The pinned upstream release and exact-commit LICENSE were read on 2026-12-13; GNU's website mirror was unavailable through the web tool. Only bounded published license/source accessibility and current packaging boundaries were reviewed. No binary redistribution package, license certification, fresh registry/signature/attestation or reproducible source-to-binary claim is made.

## Review and closure

[Independent Standards/Spec results and resolutions](independent-review.json) distinguish source review from executed checks. The final candidate content manifest and verifier receipt identify the actual worktree extension of `dd9a96cf9e1458e7e60932f5e8bc2c72f71c1c1b`. No new commit SHA or stable v0.2.0 is invented.

P2-027 closure concerns the completeness and honesty of reconciliation. AC098 remains pending; formal phase delivery is incomplete. EXT01/02/03, missing academic cover metadata, storage provenance/offline conveying limits and owner-managed public privacy/licensing decisions remain explicit. Stop at P2-028; no release/Git/publication/deployment action is authorized.

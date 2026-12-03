# P2-021 independent review

2026-12-03. Fixed baseline `66dd545440322c48354f449e72e93a14927d7b9a`; actual tracked working-tree changes and explicitly listed new implementation/test/operator files were read. The installed `code-review` workflow used fresh independent Codex reviewers for Standards and Spec, then two fresh correction reviewers. This is source review, **not independently executed tests**. Historical rejected storage-evaluation files were excluded and preserved.

## Standards

Initial independent review identified two P2 findings:

1. Source maintenance was not serialized across backup destinations; a second invocation could restart writers while the first captured. Corrected with the same small nonblocking OS lock at the **source profile**, acquired before Docker and held through all restoration attempts. The short destination publication/age-out lock remains separate. No lease/fencing service was added.
2. Ambiguous `docker stop` failure could leave a stopped target untracked; a failed first restart could skip later targets. Corrected by collecting all originally running authorized targets first, reconciling observed state, attempting every restoration independently and requiring bounded running/health confirmation. Failure produces finite `RESTORATION_UNVERIFIED` status and no successful backup result.

Actual [three-case red](maintenance-overlap-and-recovery-red.xml) reproduced both Docker-failure paths and overlapping source maintenance. The first correction run retained a Windows locked-byte `PermissionError` (recorded in maintenance-overlap-and-recovery-green.xml despite its historical filename); acquisition now maps that OS error to the same safe failure. [Five-case corrected green](maintenance-overlap-and-recovery-current-green.xml) passed.

Fresh independent correction review confirmed those resolutions but found one narrow remaining P2: per-target restore caught Docker/process timeout failures but omitted OS process-creation/resource errors. [Actual additional red](restoration-process-failure-red.xml) reproduced it. One additional `OSError` catch and the external-OS-boundary regression correct it; [final six-case host green](host-final-maintenance-green.xml) passed. This final small catch/test delta was corrected by the primary agent; no third independent recheck is claimed. Reviewed source identities and final delta are recorded in the final source manifest.

## Spec

Initial independent review found one P2 verification gap: no combined archive-publication case demonstrated two included deletion times plus an older fully excluded deletion. Added a public codec/directory test with independently stated December4 expiry, actual ciphertext publication/absence and before/exact/after refusal. This is a synthetic codec/physical-file test; it does not pretend its fixture dump is a real SQL export. Separate actual PostgreSQL/SILO acquisition and real custom-dump evidence cover those seams.

Fresh independent Spec correction review read code/test contents and found **zero remaining in-scope findings**. It explicitly distinguishes P2-022 restore/readiness from P2-021 and does not claim executed acceptance. The final `OSError` catch and additional host case were later small engineering corrections, as qualified above.

## Scope and evidence limits

Reviewers read test contents rather than only hashes. No independent reviewer ran application tests, modified files, used prohibited historical scripts or executed Git operations. Application acceptance remains unverified until designated cumulative gates. The original review reported Standards2P2/Spec1P2; fresh corrections Standards1P2/Spec0; the final small Standards correction has actual red/green proof. No unresolved review finding is silently treated as passed.

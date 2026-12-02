# Independent Spec review — P2-017

Reviewed 2026-12-03 against base `4a96912a171df3a730ae4e5ab24a721b626e715f`; `base..HEAD` contains no commits. Reviewed the working-tree diff and all28 files in [review-source-manifest.json](review-source-manifest.json), independently confirming every SHA256. Manifest SHA256: `1d687006497a2d33ea0824e879ce8a9c5b735866c95d270f27ece178cc233ecf`. No tests, Docker operations or private fixtures were accessed by this reviewer.

## (a) Missing or partial requirements

- **Medium — exact byte limits and byte-budget contention lack coverage.** [AC057](../../specifications/phase-2-acceptance-checklist.md:79): “Test exact size/count/aggregate limits and one byte/file beyond.” Also: “Concurrent uploads competing for the final count/byte budget cannot exceed either limit.” `backend/apps/assessments/tests/test_uploads.py:263` exercises approximately45MiB followed by an approximately9MiB overshoot; `:210` races the final count slot only. `test_media.py` checks the pixel boundary, not exact10MiB input/output. Neither current source nor indexed evidence demonstrates exact10MiB/50MiB acceptance and +1-byte rejection or concurrent final-byte contenders. Add focused boundary/byte-contention checks at the appropriate actual seams and record executed results; database-only fixtures must remain explicitly distinguished from real stored-file acceptance. This is an evidence gap, not an observed quota bypass. Final verification is expressly still pending.

## (b) Scope creep

None identified. Full sharing/download/current Coach access belongs018; operational retention/retry/orphan settlement019/020 and backup/restore021/022 are correctly deferred. Separate immutable upload AEAD revision and later shared revision preserve the approved behavior.

## (c) Incorrect implementation

- **Medium — last-slot upload cannot be retried after response loss.** [AC061](../../specifications/phase-2-acceptance-checklist.md:83): “Inject MinIO write/processing/association failures and retry.” `frontend/src/features/engagements/PrivateFiles.tsx:94` disables upload whenever `retained_count>=10`. If the tenth upload commits but its response is lost, the catch retains the replay key and asks for same-file retry, then refresh obtains count10 and disables that retry permanently. Permit a matching unresolved replay despite full quota while continuing to block a new upload. Extend the actual-browser lost-response scenario to the last slot and verify replay returns the same attachment without another PUT/reservation.

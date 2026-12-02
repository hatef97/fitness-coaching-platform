# P2-017 review and correction record

Fixed base4a96912a171df3a730ae4e5ab24a721b626e715f. Fresh independent contexts reviewed all28 pinned files; both independently confirmed the [initial snapshot](review-source-manifest.json). Reviewers inspected source/evidence, not executed tests. Full original reports remain unchanged.

## Standards

[Full independent report](standards-review.md): **0 documented violations;0 actionable heuristic smells**. It confirms reuse of the modular monolith/session/CSRF client, protected decoding/publication guards, pending budgets, truthful physical deletion and separate future-ticket scope. No tooling-enforced formatting issue was presented as a manual finding.

## Spec

[Full independent report](spec-review.md): **2Medium findings**; no scope creep.

1. “last-slot upload cannot be retried after response loss”: retained_count10 disabled even the unresolved same-file replay. [Real browser red](review-last-slot-replay-red.json) reproduced it after9real authenticated seed uploads and a committed tenth response deliberately lost. The fix permits only a matching unresolved file/revision retry despite full count, while a new selection remains blocked. [Green](review-last-slot-replay-green.json) passed with actual idempotent replay, exactly10items and verified cleanup; no second PUT/reservation or fake response body.
2. “exact byte limits and byte-budget contention lack coverage”: the earlier ~45MiB/overshoot/count-race cases were insufficient. [Current exact processed/concurrent budget proof](review-final-exact-processed-and-concurrent-budgets.json):4passes including real10MiB processed PDF and actual encrypted S3 objects filling exactly50MiB, simultaneous byte contenders with one winner below the count limit, raw10MiB/+1byte and numeric50MiB/+1byte SQL constraints. Database-only rows remain explicitly labelled and do not replace storage acceptance. [Valid input below10MiB that canonically expands to10MiB+1](processed-output-one-byte-over.json) rejects through the public isolated processor. The fixture is a valid static ASCII PDF, not a malformed/exploit payload.

The first exact-PDF attempt [failed](review-exact-processed-file-boundary.json) because its redundant empty Flate filter was removed by canonical rewrite, shrinking21bytes. The fixture was corrected using the public codec's uncompressed-empty-stream option; [canonical boundary](review-exact-processed-file-boundary-canonical.json) passed. No product limit or validation was weakened.

Parent source inspection additionally made current locked-actor ownership/role checks explicit at each file command/read/final publication boundary, matching the existing command pattern. This is distinguished from the reviewers' two findings; affected verification and focused independent correction recheck are required before closure.

Initial totals remain Standards0 / Spec2Medium. Corrections/final-source verification are linked separately; no combined cross-axis ranking or final AC pass is inferred.

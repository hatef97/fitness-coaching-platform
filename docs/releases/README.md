# Phase1 local technical delivery

> Current uncommitted maintenance candidate: [v0.1.3 authentication-aware navigation](../setup/v0.1.3-auth-navigation.md), P1-026. Verified local correction over immutable v0.1.2; owner review required before commit/tag. Earlier candidate/checkpoint notes below retain their historical context.

> Approved 2026-11-24 local-demo amendment ([current instructions](../setup/v0.1.2-demo-phone-usability.md)) supersedes earlier allowlisted/sample-only phone policy: every valid Iranian mobile may receive its real challenge in the exact guarded local demo. Registration and login still require explicit OTP entry. Production auth remains unavailable; no migration or security-policy relaxation outside this local number restriction. Prior report/test evidence remains historical, with new evidence under docs/verification/v0.1.2/.

> Current maintenance work is the uncommitted [v0.1.1 candidate](phase-1-v0.1.1-candidate.json), verified with `scripts/verify-phase1-patch.py`. The v0.1.0 manifest/report/checksum below retain their assembly-time provenance and can be verified from the tagged tree; they are not relabeled as checks of changed patch source. See [patch evidence](../verification/v0.1.1/README.md) and [operator commands](../setup/v0.1.1-demo-otp-limits.md). No new tag/commit is authorized.

Current identifier: **FCP-P1-CP1-01-TECHNICAL-20261124**. This identifies local uncommitted contents; it is not a Git tag, publication or deployment.

- `phase-1-acceptance.json`: all44stable scenario sets, exact approved criteria, reviewed clauses, actualcaseIDs/evidence. **42passedtechnical +2technicallyverifiedwithacademicqualifications** (AC36/44).18amended/26regression mappings retained.
- `phase-1-release-manifest.json`: source/lock/image/artifact identities, matching files and all eight technical delivery obligations. Its own bytes are excluded from its file list.
- `phase-1-release-manifest.sha256`: detached checksum for the manifest. The external checkpoint's own hash/CRC/entry comparison is recorded separately after creation, avoiding a circular archive/manifest hash.

From repositoryroot run `uv run --project backend --frozen python scripts/verify-phase1-release.py`. This is an offline/read-only consistency check, not an application test or academic acceptance. The [phone guide](../demo/phase-1-phone-professor-demonstration.md) contains actual setup and independent-demo procedures. Credentials/data remain private and are not shipped in the source checkpoint; generate new synthetic fixtures on another host rather than expect copied passwords.

The owner approved the original46page reportpair. Exact immutable copies and their hashes remain under `docs/reports/archive/cp1-01-human-approved-20261124/`; approval scope is in `docs/verification/cp1-01/cumulative/human-review.json`. The final report updates status and verification with the same style/font/18embeddedassets; fresh automated offline/print checks verify that derivative. No second human inspection or professor acceptance is invented.

`phase-1-cp1-01-candidate.json` is historical P1-023 inventory; its hashes refer to that earlier checkpoint, preserved in the external023archive. It is not the current manifest and must not be checked against later status-updated files as if unchanged.

EXT-01(12table academic interpretation) and EXT-02(academic deadline conflict) remain **unresolved**. Technical delivery is complete within approved local-demo scope, but no unqualified phase/academic-compliance/professor acceptance is claimed. Production phone ownership/SMS is outside this scope and remains unavailable. Phase2 has not started. No Git or deployment action is authorized.

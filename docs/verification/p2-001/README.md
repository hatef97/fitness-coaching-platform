# P2-001 isolated dependency and service compatibility — blocked/incomplete

Started2026-11-26 under the owner's consolidated implementation and local development-commit grant. Baseline phase-2 HEAD319f718de53822ef48b11b6d94992b13d92e08b3, stablev0.1.3 unchanged. This is actual partial execution evidence, not ticket completion or a Phase2 AC pass.

**Latest finding:** [MinIO security/distribution escalation and actual partial evidence](security-escalation.md). Compatibility passed, but the vendor confirms High authentication bypasses in the pinned OSS candidate. No adoption approval, ticket closure or dependent implementation. Isolated MinIO stopped; test volume retained. The observations below preserve the work sequence; pending items are superseded only by explicit executed evidence in the linked finding.

## Observed environment and isolation

- Docker20.10.17 / Compose2.7.0, about2GiB/4CPU; host about11.88GiB RAM with2.95GiB free at inspection and22.3GiB free disk. Existing phone-demo/test/unrelated services left running and unchanged. Heavy work serialized; Go cross-compilation runs on host with2workers/768MiB target instead of inside the constrained Docker VM.
- uv Python3.14.10 available; host Node22.22.0, cached application Node24 image. New target fcp-p2-test / fcp_phase2_test, private network and separately named volumes/secrets. No published service ports or console.
- Before new service startup, read-only existing demo snapshot: users100, public sessions140; backend container bd156b14494dcfe3e074832b82b4b8f53671053320ccc624f319c7637c7d5d50. These counts are an observation, not an assertion that no user could independently use the demo later.

## Executed targeted TDD and dependency checks

1. `node --test tests/operations/phase2-prepare.test.mjs`: initial RED missing preparation module, then GREEN1 after unsupported-profile guard.
2. Added real fresh/preexisting-state test: RED undefined preparation result, then GREEN2 with dedicated marker/secrets/env preservation.
3. MinIO compatible credential-shape assertion: RED64-versus20 access-key length, then GREEN3 after20-character access keys/40-character storage secrets. Mismatched marker leaves prior credentials unchanged. No secret values appear in runner output.
4. `uv add --project backend minio==7.2.20 Pillow==13.0.0 pikepdf==10.18.2 jsonschema==4.26.0`: completed; pyproject/uv.lock updated with compatible pinned packages. Actual imports on Windows Python3.14.10: minio7.2.20, Pillow13.0.0, pikepdf10.18.2, jsonschema4.26.0, cryptography50.0.2, Django5.2.19, psycopg3.3.9, redis8.1.0. Synthetic PNG decode and generated PDF reopen(one page) passed. Linux image/build/audit remains pending.
5. `node scripts/prepare-phase2.mjs phase2-test` and new Compose `config --quiet` completed. Existing secrets are preserved and no values printed. External durable medical privacy journal is deliberately not initialized inside repository state; its outside-rollback lifecycle belongs to003.

## MinIO source and build status

Approved source commit7aac2a2c5b7c882e68c1ce017d8256be2feea27f, archive SHA25671794c2df26aad0cc99e8421c58b7aa2dd55969f979b0e7d1e931042e9fabcd6. Pinned patched Go1.26.11 Windows toolchain SHA25671ae086f0137e665f855a811cc119152b6a783e0bbc1b906e709f46d80141eb0 verified before extraction. Go modules use public proxy and checksum verification, no TLS bypass. Build in progress; no successful server/image compatibility claim yet.

Official direct mc download endpoint presented an expired certificate; verification was not bypassed. Inspection of the actual installed minio7.2.20 package found a direct MinioAdmin public API, so bootstrap uses that SDK with a separate short-lived root-secret process, not an extra CLI runtime dependency. A downloaded exploratory CLI artifact in ignored build cache is not adopted by any runtime/configuration. [Official SDK](https://github.com/minio/minio-py), [server source](https://github.com/minio/minio), [Go releases](https://go.dev/dl/).

## Pending closure gates

Actual Linux dependency/codecs and private MinIO/least-privilege identity/PG/Redis probes; guarded fresh/populated migration preservation; targeted configuration negatives/regression; dependency security review; independent Standards and Spec code review; confirmed corrections and reruns. No ticket marked complete, no98-set final acceptance marked passed, no commit/tag/push/deployment performed yet.

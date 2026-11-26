# P2-003 — simple local encrypted content

2026-11-26. Reviewed working-tree increment on phase-2, baseline319f718de53822ef48b11b6d94992b13d92e08b3; P2-002 prerequisite complete. Uses approved CP2-01 C02, no independent privacy journal, chained head, KMS or key-generation framework.

## Delivered boundary

`apps.assessments.encryption` exposes a bounded AES-256-GCM helper. JSON Schema validation occurs before encryption and after decryption; JSONB envelopes contain only algorithm/key identifier/schema version/random96-bit nonce/ciphertext. Authenticated context binds environment, engagement, section, kind, revision and purpose; file bytes additionally bind attachment identity. A new nonce is generated per envelope. Missing/wrong keys, malformed metadata, tampering, wrong scope or schema fail with a constant safe error. Sensitive-variable annotations prevent Django exception-report locals from disclosing keys/content.

The loader reads existing local data and separate backup keys without creating or overwriting them; same data/backup values/paths and an explicitly reused Administrator key path are rejected. Administrator encryption/authentication code and actual key files remain unchanged. Files require prior protected validation in P2-017; this helper does not claim JPEG/PDF validation or private-storage delivery. Assessment/consent models and their authorization integrate in P2-008.

## Executed evidence

| Evidence | Observed result |
| --- | --- |
| [Helper boundaries](encryption-boundaries-retry.json) |18 passed: logical roundtrip, nonce freshness, tampering, each context/key binding, envelope format, schema/error minimization, bounded bytes and original-key preservation |
| [Mounted keys and PostgreSQL JSONB](mounted-keys-jsonb.json) |Actual original mounted test data/backup files preserved; runtime fcp_app role stores/reads encrypted JSONB in a temporary table on the marked synthetic DB, decrypts correctly; temporary table dropped at commit, no permanent table or storage access |
| [Corrected affected regressions](backend-regressions-corrected.json), [JUnit](backend-regressions-corrected.xml) |79 passed including helper, existing Administrator TOTP/login/enrollment boundaries and Phase2 setup/build guards |
| [Existing key preparation](key-preparation.json) |5 Node tests passed, including repeat preservation and missing-original-key fail-closed behavior; temporary synthetic setup only, not resumed SILO evaluation |

Tests are at the approved technical helper/configuration and real PostgreSQL seams. Source identity/command/date/output are retained; counts overlap and are not summed into acceptance. No final Phase2 AC is passed by this prerequisite.

## Independent reviews

Fresh-context read-only Codex p2_003_standards_review:0 actionable findings. Separate p2_003_spec_review:0 actionable Spec/security findings. Both inspected current helper/tests/probe/Compose against C02/TP7 and original-key requirements. Neither reviewer executed tests/services; these are actual independent source reviews, not test evidence.

## Failed runs and limits

The initial module-import red is preserved. One runner printed18 passes but Compose exited125 with daemon `i/o timeout`; it is not a clean pass and was followed by a bounded successful retry without engine restart/cleanup. The first affected run retained77 passes but two infrastructure tests lacked a readonly `/infra` mount in the test overlay. Added that mount and reran the affected suite successfully; no assertions were weakened. All failed records remain unchanged.

This is a helper/configuration foundation, not a completed assessment product, encrypted operational backup, restoration guarantee or adopted object store. All98 final acceptance sets remain unverified. P2-004 remains externally blocked; next independent scheduled ticket is P2-008.

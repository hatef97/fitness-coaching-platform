# P2-001 — approved CP2-01 foundation completion

2026-11-26, baseline `phase-2` / `319f718de53822ef48b11b6d94992b13d92e08b3`, working-tree implementation. The owner finally approved CP2-01 v0.2.1 C01-C07 and both C07 corrections and resumed eligible implementation. This closes the amended PG/Redis/runtime foundation scope only. Storage qualification/adoption is excluded and remains P2-004's external blocker; no SILO investigation was resumed.

## Implemented and executed

- `infra/compose.phase2-test.yaml`: default services are only PostgreSQL/Redis; a foundations profile has no storage dependency or storage credentials. The rejected historical server is not started. The service probe refuses storage execution while qualification is suspended.
- Linux real-service probe: PostgreSQL17.12 marker and runtime/migrator schema privileges, Redis8.10.3 isolated service marker and UUID-only roundtrip, image/PDF processing, JSON Schema and authenticated encryption, actual pinned Python package versions. [Corrected actual run](foundation-services-corrected.json); the earlier successful run predating the Redis guard remains [scoped historical evidence](foundation-services.json).
- [Populated migration preservation](migration-preservation.json): existing18-table baseline, identities/profiles/public sessions/Admin factors/recovery/enrollment/session data and encrypted synthetic private fixture preserved, repeated migration no-op. Previous fresh-run evidence is retained under the parent evidence index; this run does not claim fresh schema creation or any future Phase2 migration proof.
- [Targeted regressions](targeted-regressions.json):16 passed (configuration/Redis guard/build-input/Phase1 infrastructure/database safety). [Preparation](preparation.json):5 passed, including existing-key preservation and wrong marker/profile rejection. Its SILO-named case only creates temporary configuration fixtures; it does not run or evaluate SILO.
- [Frontend typechecking](frontend-typecheck.json):passed; existing frontend lock/runtime reused. No frontend feature or full browser acceptance is claimed.

Reproduce from repository root with existing prepared isolated secrets: `docker compose --env-file .local/phase2-test/compose.env -f infra/compose.phase2-test.yaml up -d postgres_test redis_test`, then `run --rm --no-deps foundations` and `run --rm --no-deps migration_rehearsal` with that same Compose prefix. The backend test image must be built from the frozen lock before first use; the unchanged previously verified image was reused here. Do not invoke historical storage profiles/build/evaluation scripts. Preparation preserves existing secrets; never log them. No volume removal, flush or unrelated service operation is required.

## Independent review and correction

Fresh-context independent Codex reviews covered the fixed baseline and scoped changed/untracked foundation files, not just a committed diff (HEAD has not advanced).

**Standards — p2_001_resumed_standards:** No documented-standard violations or actionable smells. Read-only source review; no tests executed by reviewer.

**Spec — p2_001_resumed_spec:** One P2 finding: Redis probe wrote its UUID fixture before verifying service-side target identity. Fixed by a disabled ACL identity marker in the private isolated Redis configuration and a read-only marker check before SET/DELETE. Missing/mismatched markers have red/green negative tests with zero fixture writes; external Redis is the mocked boundary in these negative unit checks. The corrected real Redis integration also passed. The probe deletes only its successfully reserved UUID key. The test Redis container was recreated with its existing named volume; existing data and other services were preserved. No unresolved finding remains; the correction was verified by targeted tests, not falsely described as a second independent review.

Initial red checks were observed interactively: storage remained default-enabled before separation; missing Redis guard failed both negative cases before implementation. No red result is reported as passed. Test evidence counts are separate suites, not summed acceptance sets.

All98 final Phase2 acceptance sets remain **Not implemented / Not verified** until their designated integration owners complete the full scenarios. This evidence is a foundation contribution to AC086/090 and related sets, not final acceptance or professor approval. The existing storage security escalation and CP2-01 review archives remain historical and unchanged.

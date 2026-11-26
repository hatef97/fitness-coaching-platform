# P2-002 — command, audit and singleton foundations

2026-11-26. Working-tree implementation on phase-2, baseline319f718de53822ef48b11b6d94992b13d92e08b3, under finally approved CP2-01 v0.2.1 and resumed consolidated authorization. Depends on completed P2-001. No storage qualification or implementation is involved.

## Delivered

- Four approved app boundaries: coaching, engagements, assessments and finance. Only the engagements foundation currently has domain tables; the other configs are scaffolds, not product features.
- Short PostgreSQL gate `(21472,2)` after public session lock, sorted User row locks and authoritative post-lock `clock_timestamp()`. Public session/account eligibility is rechecked. Command callbacks own later resource/role/state/deadline checks and current projection; they must perform bounded transactional database work only.
- UUID idempotency with a canonical bounded request HMAC and opaque resource receipt; same-key replay, changed-body409, retired-body410 after explicit current replay authorization. PostgreSQL uniqueness includes NULL system actors. SQL receipt guard prevents identity rewrite/deletion and fingerprint resurrection. At most three complete transaction attempts for40001/40P01; exhaustion becomes a safe503 conflict.
- Separate typed non-medical business-audit writer and four additive audit fields; SQL guards prevent update/delete of Phase2 business audit rows. Existing Administrator audit path is unchanged. No arbitrary clinical text, signed link or credential body is stored by the new writer.
- One management worker holds a dedicated PostgreSQL session singleton lock `(21472,3)`. Durable finite jobs support dedupe, interrupted RUNNING recovery, bounded retry/backoff, safe error codes and truthful BLOCKED status. Only actual model-consistency checking is installed now; unavailable future domain handlers never claim completion. No leases, fencing, chained privacy journal, broker or speculative provider infrastructure.
- Central approved72h/48h/24h/30day/7day policy constants. No new product API or frontend claim in this foundational ticket.

## Executed verification

| Evidence | Actual outcome |
| --- | --- |
| [Final foundation/auth regression](foundation-and-auth-regressions-02.json), [JUnit](foundation-and-auth-regressions-02.xml) |110 passed; source hashes stable during run. Includes14 foundation tests and96 affected Phase1 profile/session/refresh/logout/phone-demo/Admin-gate tests on real isolated PostgreSQL with real test Redis where needed |
| [Populated Phase1 upgrade](populated-phase1-upgrade.json) | Four additive migrations applied,20 actual tables, repeated migration no-op; original controlled identities/profiles/sessions/factors/recovery/grants and encrypted synthetic fixture preserved |
| [Migration model-state check](migration-state-check.json) | No changes detected; isolated target guard unchanged |

Commands are recorded in the JSON files. The existing `fcp-phase2-backend-test` frozen image was reused with read-only current backend source. The `compose.test.yaml` + `compose.p1003-test.yaml` + `compose.phase2-core-test.yaml` runner validates the existing dedicated test control database before creating its disposable fresh migrated target. Never use runtime/demo database authority or `--reuse-db`; no existing demo data/volumes were deleted. The populated upgrade uses only the separately marked Phase2 synthetic database. The rehearsal's historical baseline-only caveat does not replace the explicit applied-migration output or the fresh-database tests.

Observed red stages: missing command, audit and work interfaces; no SQL conflict retry before implementation. One initial clock-wait test failed because PostgreSQL activity snapshots were cached inside the observer transaction; clearing the observation snapshot fixed the test without weakening its actual lock-wait/post-lock-time assertion. The failed [first run](foundation-tests-01.json) remains unchanged. Initial migration generation failed on a read-only mount; a narrowly writable migrations-directory mount generated the additive file under the existing guarded command. No delivered migration or safety guard was altered.

## Independent review

**Standards — p2_002_standards_review:**0 documented violations,0 actionable smells. Complete scoped tracked/untracked source inspected against fixed baseline; no service/test execution by reviewer.

**Spec — p2_002_spec_review:**1 Medium finding: optional replay authorization could skip current resource permission before returning a receipt or410. Correction makes an explicit replay authorization callback mandatory, including an explicit system policy, and tests denial after a current account prerequisite is lost, before reference/retired-status disclosure. Final110-test rerun includes this correction. No unresolved finding; correction verified by tests, not mislabeled a new independent review.

Scope limitations: concrete offering/engagement/assessment/finance operations and worker handlers belong to dependent tickets. Deadline-crossing guards after their later aggregate locks and before transition writes remain mandatory. Current worker CHECK_CONSISTENCY is model configuration checking, not future cross-domain capacity/ledger reconciliation. All98 final acceptance sets remain Not implemented / Not verified pending designated final owners. No phase completion, professor approval or release authorization is inferred.

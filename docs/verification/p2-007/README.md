# P2-007 — shared capacity and Engagement SQL foundations

2026-11-26. Working-tree increment on phase-2, baseline319f718de53822ef48b11b6d94992b13d92e08b3; P2-006 prerequisite complete. This implements capacity and schema/state foundations, not public request/payment/assessment workflows.

## Actual increment

Owned GET/PATCH `/api/v1/coach/capacity/` and Persian RTL `/coach/capacity` use the existing session/role/CSRF/current-revision/idempotency boundary. One nonnegative limit spans both services. The approved Engagement schema, restrictive FKs, partial open-triple uniqueness, immutable commercial fields, allowed state edges and lifecycle timestamp checks are installed. SQL derives occupancy from ACCEPTED/ACTIVE transitions; direct runtime counter assignment and unsafe gate acquisition are rejected. Snapshot association is checked at insertion; later package edits do not rewrite existing terms. No generic Engagement CRUD or delivered/completed/payout state exists.

## Executed verification

| Evidence | Observed result |
| --- | --- |
| [Corrected integrated backend](backend-corrected.json), [JUnit](backend-corrected.xml) |237 passed on real isolated PostgreSQL: capacity, simultaneous final-slot acceptance, duplicate triples, reduction/acceptance races, command/state constraints, all accounts, provisioning and public contract regressions |
| [Final state/capacity checks](final-state-and-capacity.json) |17 targeted checks after narrow final changes; includes ACTIVE retaining the previously accepted slot and cancellation releasing it. The SQL activation fixture is not a public paid-activation capability |
| [Populated upgrade](populated-upgrade-corrected.json) |23 tables, repeated no-op, Phase1 identity/profile/session/security/private fixture preservation; actual fcp_app column/function/schema privileges checked and direct occupied_count UPDATE denied |
| [Frontend typecheck](typecheck.json), [unit](frontend-unit.json) |Typecheck passed;89 unit tests passed |
| [Browser integration](browser-integrated.json), [machine report](browser-results.json) |8 Chromium cases passed through real shared-origin services, including two successive capacity edits and reload persistence; synthetic unique-run screenshot under screenshots/ |
| [Linux production build](production-build.json) |Current readonly source, matching cached dependency hashes, network disabled; owned browser frontend paused/restored for resource serialization |

Counts are separate overlapping runs, not a cumulative acceptance count. Effective-expiration projection/materialization and invoice/consent/payment transition guards integrate in P2-008/009/010/013. There is no public Engagement mutation surface yet. All98 final acceptance sets remain unverified.

## Independent reviews and corrections

Standards: fresh-context read-only Codex p2_007_standards_review found no actionable documented violation or material smell. Spec: p2_007_spec_review found two Medium issues: cancellation could fabricate acceptance/activation history or close before those events, and concurrency proof lacked explicit barriers/duplicate/reduction races. Added a small forward lifecycle guard, a failing-before-fix SQL regression and independent-connection barriers for all three races. Corrected checks and affected regressions passed; no extra independent recheck is claimed for these narrow corrections. Reviewers did not execute tests.

## Failed checks and limitations

Initial capacity runs failed in test setup because the guarded verification fixture was not imported; those do not demonstrate a missing-capability red. After correcting setup, the actual missing Engagement model red and successful capacity check are recorded in constraints-red.json. Initial SQL installation exposed a CASE-expression parse error, corrected before deployment to the populated synthetic target. The first broad regression retained233 passes but exposed the new generated migration's unnecessary accounts0005 dependency conflicting with the historical phone-expansion rehearsal. Depending on actual profile creation0004 fixes the new graph while preserving Phase1 test/source unchanged. The cancellation-history red observed the precise SQL bypass before the new forward correction. No failed run is counted as passed.

Existing data services, storage candidates and all historical artifacts remain preserved. No storage qualification/evaluation/adoption occurred. This is incremental technical delivery, not Phase2 completion or professor approval.

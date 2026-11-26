# P2-005 — real Coach directory and owned professional profile

2026-11-26. Working-tree increment under approved CP2-01 v0.2.1, branch phase-2, baseline319f718de53822ef48b11b6d94992b13d92e08b3. P2-002 prerequisite complete. Storage qualification/evaluation was not resumed and no storage adoption is inferred.

## Delivered behavior

`CoachOffering`, its additive migration, public list/detail and owned GET/PATCH API are integrated with Persian RTL routes `/coaches`, `/coaches/{id}`, `/coach/professional-profile` and existing navigation. Existing session restoration, memory-only access tokens, current-account generation checks, CSRF and separate Administrator controls remain. Normal registration/profile editing cannot grant demo eligibility or verified credentials. The controlled synthetic command reuses the existing host operator credential store with explicit `provision_demo_coach` permission. Grant/revoke events retain each verified operator identity; no public contact/provisioning-operator fields or invented ratings/history are exposed. Packages remain honestly empty until P2-006.

The [delivered API contract](../../api/phase-2-delivered-contract.md) records actual DTOs, input/version/idempotency semantics and operator setup. Existing private stores/keys are preserved; the generator only creates new explicit-permission stores. No real account/phone verification claim is made for synthetic test data.

## Executed verification

| Evidence | Observed outcome |
| --- | --- |
| [Backend and affected regressions](backend-final-02.json), [JUnit](backend-final-02.xml) |199 passed on real isolated PostgreSQL, with real Redis where required: profiles, commands, all account tests including historical phone expansion, secured operator provisioning and existing public API contract |
| [Final narrow CLI/setup rerun](final-cli-regressions-02.json) |3 passed after adding the new permission to the host store generator and cleanly rejecting an unknown Coach; existing store preservation/explicit permissions retained |
| [Frontend typecheck](frontend-typecheck-final.json) |Passed |
| [Frontend unit suite](frontend-unit-final.json) |83 passed across5 files; not added to backend counts or interpreted as acceptance sets |
| [Browser run](browser-run-04.json), [machine report](browser-results-04.json) |5 Chromium tests passed through real Caddy shared origin, Next.js, Django, PG and Redis: guest profile/mobile RTL/no overflow, owned persistence/reload/keyboard reachability, Athlete denial, delayed retired StrictMode response, Persian network-error/retry recovery |
| [Actual additive upgrade](populated-upgrade.json), [legacy compatibility rerun](migration-compatibility-02.json) |21 actual tables; controlled Phase1 identity/profile/session/Admin-factor/private fixture preservation. New CoachOffering migration depends only on the profile-creation migration0004, preserving original phone-expansion assertions unchanged |
| [Model/migration state](model-state-final.json) |No changes detected |

The browser stack is a dedicated loopback-only synthetic test overlay in `infra/compose.phase2-browser.yaml`, layered on the prepared Phase2 test target. Backend/frontend sources are mounted read-only and existing images reused only after frontend package/lock hashes matched. Only owned stateless test services were started/reloaded; existing demo services, SQL data, secrets and volumes were retained. No storage endpoint was used. Browser fixtures contain genuine existing legacy refresh sessions and are written only into new ignored `.local/phase2-test/browser/fixture-*.json` files, never evidence/Git. This verifies actual session restoration, not a newly enabled phone-auth mechanism; the original phone-demo guard was unchanged. Fixture credentials require a fresh private browser context, not a shared ordinary browser cookie jar.

Network-fault and delayed-response tests affect transport timing/failure only; normal/returned application data comes from the real backend. A unit outage test stubs the external database cursor boundary to verify safe503/redaction; it is not mislabeled as a live database outage.

### Real screenshots

The selected passing run captures are in [unique run directory](screenshots/run-1795706071938-75d891af-5d94-4eeb-9c38-319a1f05db7f/): public mobile Coach detail and owned professional form. They contain only synthetic display information. Earlier root captures and unique run captures remain unchanged; future reruns use fresh run directories. These are actual browser captures, not generated mockups.

## Standards review

Independent fresh-context Codex `p2_005_standards_review` found two Medium issues: a resettable shared active ref could revive a retired StrictMode load, and fixed screenshot names could overwrite evidence. Fixed with effect-local load validity and unique per-run screenshot directories. The real deferred-response test failed before correction and passes after it. No extra actionable smell findings. Review was source-only; reviewers did not run services/tests.

## Spec review

Independent fresh-context Codex `p2_005_spec_review` found Medium missing historical operator attribution and Low UUID-only pagination contrary to the approved composite order. Fixed by the bounded existing audit operator field plus successive verified-operator tests, and signed `(created_at, UUID)` cursors with real pagination verification. The attribution test failed before the fix. No additional confirmed ownership, contact-projection or replay defect was found. Confirmed findings were corrected and affected checks rerun; no second independent review is claimed for these narrow corrections.

## Failed runs and limits

Initial API404 red established missing capability. [First browser run](browser-run-01.json) passed2 cases and failed on an ambiguous role locator caused by Next's separate route-announcer alert. A transient Docker `i/o timeout` resolved on one bounded retry without daemon restart or cleanup; its cause was not established. [Second browser run](browser-run-02.json) encountered confirmed Caddy502 while the reloaded backend was not ready; health/readiness gating was added. [StrictMode red](stale-load-red-run.json) demonstrated actual lost draft input before correction. Network-feedback and safe503 red runs remain recorded. An initial mocked-outage test lacked its DB fixture marker; the corrected red exercised the actual exception path. [First broad regression](backend-final-01.json) retained198 passes and a mixed migration-plan failure, corrected solely in the new migration dependency without weakening Phase1 assertions. One operations test initially lacked its read-only scripts mount; the corrected overlay/rerun passed. No failed/partial/skipped result is reported as passed.

All98 final Phase2 acceptance sets remain Not implemented / Not verified pending their designated final owners; these are ticket contributions, not phase completion/professor approval. Concrete packages, engagement states, financial workflows and medical files are not delivered by P2-005. Next eligible scheduled work is P2-006.

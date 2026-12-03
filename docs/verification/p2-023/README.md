# P2-023 cumulative verification ط£آ¢أ¢â€ڑآ¬أ¢â‚¬â€Œ in progress

Source baseline `5e8122fd24a3f8f27282d4d0df48d76aab70f390`, 2026-12-03. A focused frontend session correction is under verification; backend code remains at the baseline. P2-023 is complete at its cumulative technical gate; [reconciliation](acceptance-reconciliation.md) passes89 assigned sets and leaves six024 delivery sets and three026/027/028 gates pending. Phase2 is **not complete**. [Current checkpoint](../../implementation/phase-2-progress.md) and root README govern execution status.

## Executed checks

| Boundary | Actual result | Evidence |
| --- | --- | --- |
| Fresh migrated isolated PostgreSQL, Redis, SILO; all backend application tests | 899 passed, 12 existing JUnit `record_property` warnings; no failures/skips | [Receipt](cumulative-backend-apps.json), [XML](cumulative-backend-apps.xml) |
| Windows repository/CLI/configuration/privacy-reporter tests | 158 passed | [Receipt](cumulative-host.json), [XML](cumulative-host.xml) |
| Frontend units after session correction | 89 passed, six files | [Receipt](corrected-frontend-unit.json) |
| TypeScript including current browser tests and session correction | Passed | [Receipt](corrected-frontend-typecheck.json) |
| Linux production Next.js build after session correction | Passed; both owned frontends paused/restored | [Build](corrected-ui-production-build.json), [resources](corrected-ui-build-resources.json) |
| Real shared-origin Phase2 browser after correction, genuine Django/Next/PG/Redis/private SILO | 20 passed including accessibility; fresh synthetic sessions, not phone authentication | [Receipt](corrected-phase2-browser.json), [report](corrected-phase2-browser.report.json) |
| Real guarded phone-demo browser on current code | Final23passed after natural quota clearance; failed initial runs preserved below | [Final receipt](final-phase1-browser.json), [report](final-phase1-browser.report.json) |

Separate partitions and overlapping targeted suites are not summed into acceptance counts. New screenshots from the Phase2 run retain their original per-feature destination, identifiable by the report's execution time; historical Phase1 screenshots are preserved through an explicit new output directory.

## Failed prerequisites and diagnosis

Legacy Compose partially recreated the owned phone backend/frontend and reported `no such service: postgres` despite healthy existing PostgreSQL. Exact project/service labels were verified before starting the already-created owned backend/gateway individually. [Failed startup](current-phase1-browser-startup.json), [actual recovery](current-phase1-browser-start-recovery.json). No volume, original credential or database was removed. Additive migrations used the explicit migration role.

Four old coordination tests assumed an authenticated account could open a fresh login/registration form. The current v0.1.3 contract redirects it to the authenticated account. [Minimized actual red](minimized-old-fixture-red.json) reached `/complete-profile` and correctly found no login input. The focused fixture now explicitly supplies a failed refresh to arrange an unrestored guest form; actual OTP/provider/session/protected API operations remain real. This is complementary controlled-failure browser verification, not a claim of an ordinary authenticated sign-in journey or a change to application navigation. A separate regression verifies the ordinary redirect. Focused fixture rerun initially passed3/5; removing the obsolete manual public-entry recovery step passed the generation test. The remaining case exposed a genuine PublicRouteGuard race: automatic peer-triggered restoration adopted a late login cookie after logout intent. A distinct nonsecret logout-intent/peer-logout signal now invalidates outstanding checks without automatic restoration. Its focused run passed4/5 including the original failing case; the one remaining test failure was its old two-value notification whitelist, now updated to include the new nonsecret enum value. Full affected browser rerun and independent Standards/Spec review are in progress. No backend authentication or authorization was weakened.

## Acceptance and operational evidence

[Case index](acceptance-case-index.json) retains all98 exact contract scenarios, sources, final owners and matching executed backend test node identities. Module association alone does not pass an entire AC; the clause reconciliation remains pending.89 final owners are023, six024, one026, one027 and one028. Academic/report/Git gates are not passed by application tests.

[Operational source comparison](operational-evidence-source-applicability.json) finds all16 final022 paths unchanged.021 has16 unchanged paths and one later extension: `BackupDirectory.open_checkpoint` added by022; original backup publication/age-out code is unchanged. Current899/158 tests include backup capture/expiry/manifest/restore/host regressions. Reused real021/022 operational receipts keep their exact scope, simulated time/faults, failed intermediate runs and subsequent corrections; no unexecuted repeat is claimed. See [021](../p2-021/README.md), [022](../p2-022/README.md).

Preparation corrections: an initial private frontend runner had a wrong working-directory source index; its final unit/typecheck receipts were rerun with repository-pinned nonempty hashes. The current Linux build initially wrote its two receipts under019; they were copied here and both original019 files restored byte-for-byte from HEAD. No historical result was replaced.

Remaining: focused session fixtures, new Phase2 accessibility check, clause-level98 reconciliation, independent Standards/Spec review/corrections and final hygiene. Then024/025 and STOP026 for the exact HTML/PDF pair. No phase completion, professor approval, final tag, push, merge or deployment.

## Subsequent observed verification

Focused session Standards0/Spec0: [Standards](session-standards-review.md), [Spec](session-spec-review.md), six exact source hashes. Neither reviewer ran tests or approved final98 reconciliation. Corrected frontend89units/typecheck passed ([units](corrected-frontend-unit.json), [typecheck](corrected-frontend-typecheck.json)).

The complete corrected phone run recorded6passes/17failures ([receipt](corrected-phase1-browser.json)); actual read-only [verification quota observation](actual-verification-quota-observation.json) found30active attempts against the unchanged30/15minute ceiling. Request-IP quota was separately available; these are distinct controls. No reset, clock change, peer/namespace switch or limit override was used. Wait for real rolling capacity before the remaining run; blocked attempts are not successful acceptance. The earlier focused race pass remains scoped evidence, not a full-suite pass.


Current review: [cumulative Standards](cumulative-standards-review.md) recorded one Medium source-evidence link mismatch, corrected in the table above and reread; no outstanding hard violation or optional smell. [Cumulative Spec](cumulative-spec-review.md) reports0actionable findings within its stated concrete source/case/evidence inspection. Both distinguish pending phone verification and later gates; neither executed tests. [Read-only current physical schema](current-physical-schema-readonly.json) observes32tables/305columns/206constraints/150indexes/30noninternaltriggers under fcp_app in the marked synthetic DB; no application rows exported.

Corrected20Phase2browser checks and correctedLinuxbuild passed, including the new accessibility case. Both temporarily paused owned frontends were restored by the build helper; no data service or volume removed. The final phone process is actually running a bounded read-only wait for an empty original verification bucket, followed by one full23case invocation; [observation record](final-phone-quota-wait.json). No result is claimed before its receipt exists.

## Reviewed ticket closure

The actual final guarded phone browser run passed23/23 with unchanged source and no skips after natural quota clearance. All899backend/158host/89frontend/currenttypecheck/currentLinuxbuild/20Phase2browser results are linked above; counts overlap and are not summed. The89 complete technical sets assigned to023 are now passed in the clause/index ledger; six024 and three026/027/028 delivery/human/release sets remain pending. Initial failed receipts, controlled failure seams and source-qualified021/022 operational limitations remain explicit.

Independent session Standards0/Spec0 and cumulativeStandards1Mediumcorrected/0outstanding plus cumulativeSpec0 are preserved. Parent validated final23-case report after the source reviews; no new independent test run or unperformed re-review is claimed. Earlier pending text describes assembly-time observations, superseded by this closure. Next024/025; STOP026. No final source tag, push, merge, deployment or professor acceptance.

# Demo phone usability — prospective v0.1.2

Implemented and locally verified on 2026-11-24 under owner-approved [P1-025](../../../.scratch/phase-1/issues/P1-025-any-valid-demo-phone-and-explicit-otp.md) and [amendment](../../specifications/phase-1-patch-012-demo-phone-usability.md). This is an uncommitted maintenance candidate over immutable v0.1.1 (`b0889c858e722baf67f81d41da4b38d8c9f9b444`), not a new tag, deployment or academic acceptance. See [setup and behavior](../../setup/v0.1.2-demo-phone-usability.md).

The exact guarded local phone-demo now accepts every syntactically valid Iranian mobile; sample manifests no longer authorize issuance, verification, account creation or session eligibility. National/international and Persian/English digits retain canonical E.164 normalization. New and existing accounts still use their separate registration/sign-in forms and require explicit entry of a real, expiring, purpose-bound OTP. A request creates neither account nor session; empty/wrong/expired/replayed codes cannot authenticate. Existing-number registration does not sign in or overwrite; unknown-number login does not register. No migration, automatic linking or real SMS was added.

Exact heading: **تست برای نسخه دمو**. Explanation: **در نسخهٔ دمو، کد یک‌بارمصرف همین‌جا نمایش داده می‌شود. کد را خودتان وارد کنید؛ این روش مالکیت واقعی شمارهٔ همراه را تأیید نمی‌کند.** Landing/auth/account/Admin display copy is consistent. Administrator authentication itself is unchanged.

## Actual executed verification

| Record | Observed result |
| --- | --- |
| config-red.json / api-red.json | Original missing-manifest and outside-sample restrictions reproduced as failing tests. |
| config-green.json / api-complete-configuration.json | Each targeted regression passed. api-green.json is a preserved failed intermediate run: incomplete test JWT configuration produced503, then the proper private verification fixture fixed the test setup. No safeguard was weakened. |
| host-focused.json / otp-flow-focused.json | 76 configuration/deployment/operator checks and31 focused OTP/session API cases passed. Overlap with full suites; do not add these counts. |
| postgresql-security.json | 571 passed205.48s before review copy/helper corrections. |
| final-postgresql-security.json | **571 passed202.15s**, including actual PostgreSQL/Redis auth, session replacement/revocation/concurrency, CSRF, rate/attempt/expiry/replay, role/ownership/Admin/security regressions. Stable source during execution. |
| host-regression.json | **141 passed43.35s**: configuration, production/ingress/operator boundaries and host contracts. Subsequent changes were display/test-helper corrections outside these checks. |
| review-copy-regression.json | 40 passed14.16s covering Administrator display and new phone cases; final full suite subsequently passed. |
| final-frontend-unit.json | **79 passed** across4 files; existing retry/countdown/API/store behavior. |
| final-backend-image-build.json / final-frontend-production-build.json | Backend/worker/operations images built; production Next.js typecheck and build passed. Final browser and backend records use the same475-file source identity7506370d6c19bf75f3c4569cda46eb033cf0fb4381307ad9ebe50b90eca88ed8. |
| any-phone-browser.json | First genuine both-role outside-sample registration/login run:2 passed9.3s. |
| final-browser.json / final-browser-runner.json | **4 Chromium journeys passed13.0s**: both-role outside-sample explicit OTP flows plus existing both-role registration/profile edit/reload/logout/returning-login regressions. Issuance leaves /me401, empty code input, and no verification request; blank submission cannot authenticate. |

New22 API cases exercise4 canonical input variants ×2roles,2 existing-user flows and12 invalid-input/purpose cases. This is finite representative coverage, not exhaustive enumeration of every phone number. Browser inputs are controlled logical test numbers; no SMS/allocation/ownership claim. The optional privileged layout fixture was source-reviewed, not executed and is not OTP proof. Firefox/WebKit were not rerun for this patch. Historical browser evidence is not relabeled as current execution.

Final safe screenshots are under `final-screenshots/` (28 PNGs), with the initial16 retained under `screenshots/`. Registration/sign-in forms were checked at360/768/1440px with no horizontal overflow; numeric reflow checks also ran while the code was visible. Screenshots were taken only before code issuance or after it disappeared on authenticated pages. Real codes were read only in RAM and explicitly entered. Trace/video/copy diagnostics were disabled and private failure guards retained. Shared-browser sign-in and final landing inspections confirmed natural Persian copy/readable RTL and no old sample restriction; owned preview tabs closed. These are agent observations, not a new human/professor approval.

## Review

Applied the installed implementation/TDD/code-review/retro instructions compatibly by reading their actual files. There is no callable Skill-invocation tool; no such invocation is claimed, and their commit step is overridden by owner prohibition. Independent fresh-context agents performed the two code-review axes against the actual working diff and untracked additions over v0.1.1.

- **Spec:** [original independent review](spec-review.md) found oneP2 stale browser assertion and oneP3 landing disclosure. Both corrected. The affected browser journeys and production frontend build actually passed afterward.
- **Standards:** [original independent review](standards-review.md) found zero documented violations and one low heuristic concerning `allow_phone`. Renamed it `canonical_test_phone`, updated callers, removed an obsolete no-op and reran all571 backend cases.
- Root source review verified these small fixes and matching Administrator display test; no remaining confirmed in-scope finding. Original review reports retained unchanged. No separate independent re-review of these small corrections is claimed.

## Preservation and limits

`preservation-after-browser.json` confirms333 legacy and71 pre-existing demo account rows match original aggregate fingerprints, with110 private configuration/fixture files unchanged. Historical PostgreSQL containers already stopped were started individually only for read-only fingerprints, then stopped again; no historical applications were started. An initial comparison mistakenly used raw-row concatenation rather than baseline row-hash concatenation; matching the original algorithm resolved that diagnostic mismatch without data modification. `final-service-preservation.json` confirms77 current demo accounts: six authorized synthetic journey accounts added, all71 originals unchanged. No migration/reset/deletion or identity reassignment.

All seven candidate services run, six configured health checks healthy (worker has no health check);98 runtime backend product Python files match workspace. Existing20 external source archives and2 Git bundles rehashed unchanged. No active-demo counter reset, namespace/pepper/key replacement, engine/WSL restart or destructive operation. Rate limits remain30s,10/100phone and120/1000IP; verification30/15m and five challenge attempts unchanged. Inspect current capacity using the nonmutating operator command in the setup guide; recorded quota is only a point-in-time observation.

Finite private-value/credential/barcode/English OCR audit results are recorded in security-audit.json; they do not establish exhaustive absence of secrets. A preliminary scanner match was the public `RATE_LIMITED` response code collected from a recovered public Git tree; removing public recovery trees from the private-secret corpus resolved that false positive. No application or immutable evidence was edited to satisfy the scan. No usable OTP was recorded in evidence.

Production/generic-development phone auth stays unavailable pending approved genuine SMS/ownership verification. The dedicated server/profile/database/loopback/host/trusted-proxy guards remain mandatory. Demo disclosure does not prove identity or real phone ownership. Test data only. All44 requirement IDs remain stable; this patch supplies scoped amended and regression evidence, not a new unconditional44-set academic acceptance. Immutable46page/47page professor artifacts and prior human approval remain historical and unchanged. EXT-01/EXT-02 unresolved. Stop for owner review before commit/tag; do not start Phase2.

## Short retrospective

Keep test-number selection separate from authentication policy. An account-neutral demo response can display a real challenge while eligibility and explicit consumption remain enforced independently. Search all rendered entry/account/Admin surfaces when copy changes; retaining and executing the original browser journey caught a stale assertion. Identify the fingerprint algorithm alongside its baseline, and exclude recovered public trees from private-secret corpora. Existing checks suffice; no new hook, installed-skill edit or unrelated architecture change was introduced.

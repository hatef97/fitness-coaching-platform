# P1-022 phone login, owned profiles and session regressions

2026-11-23. P1-022 scoped implementation/review complete; this is current evidence, not Phase1 acceptance. P1-021 prerequisite complete; Docker recovery gates passed without an engine restart or data reset. See [recovery assessment](../recovery/README.md). EXT-01/02 unresolved;018human and019acceptance gates remain.

## Scope and changes

Public regression helpers now exercise real allowlisted PHONE_DEMO requests and backend-generated challenge codes. Codes remain in memory. Phone normalization/uniqueness, purpose/contact/role/subject binding, atomicity, rollback, replay/expiry/attempt limits, PostgreSQL session authority, D18 replacement, CSRF, ownership and role separation remain. Missing demo proof replaces the obsolete new-public-email-proof assertion; original legacy-email SQL constraints still have separate tests. Administrator cannot acquire a PHONE_DEMO identity: the legal public-role race matrix and a separate explicit Administrator constraint/separation test replace the obsolete shared-email collision case.

Historical SMTP compatibility tests create encrypted EMAIL outbox fixtures directly in the guarded disposable DB. They retain real SMTP, both-role delivery/erasure, lease concurrency, killed-worker recovery, bounded retries and retention assertions. They do not restore public email registration/login. Phone authentication does not depend on SMTP/mail-encryption keys. New read-only Administrator account display shows phone and explicitly distinguishes demo confirmation from ownership; credentials/MFA/recovery remain unchanged.

Browser helpers use the dedicated local profile and synthetic allowlist, bound a read-only fixture-selection query to10s, exclude previous users and requested challenges, and fill the real code through a private-error wrapper. Code DOM is cleared before failure-context collection in the adapted coordination tests. No screenshot/trace/video/HAR/body capture is used by these race suites. Existing independent-session and late-response assertions are preserved; copy/selectors reflect the approved redesigned UI. Remaining old browser files requiring further amendment/regenerated evidence remain P1-023 work and are not counted as passing.

## Actual verification

Counts overlap; never sum them as unique coverage. JSON records capture command/date/output/source fingerprints; XML PG output is under `docs/verification/p1-017/cp1-*.xml` because of the existing test overlay mount.

| Record | Actual result |
| --- | --- |
| email-era-registration-regression-red.json | Old email API helper failed400before conversion; not a product defect |
| phone-registration-security-conversion.json | 52passed12.60s, including concurrent consumption/distinct challenge/session replacement/refresh/logout ordering/rollback/JWT authority |
| phone-login-refresh-logout-profile.json | 76passed19.47s, returning phone identity, session/CSRF/profile/role/ownership/dependency/race regressions |
| phone-request-and-legacy-outbox-regression.json | 31passed/1failed: missing io import in converted test; real61second resend check already passed; failure retained |
| login-request-worker-limiter-corrected.json | Affected24passed10.40s after import correction |
| admin-phone-projection-red.json / green.json | Explicit no-ownership/read-only display regression failed before fix; all18returningAdmincases passed after |
| full-postgresql-application-regression.json | **523passed239.05s**, full application plus security/public contract/database guard selection. Source d4df2ee880d4ab8fa487a97882bf9a9e23b92aa6e3f459a8127230b5fcdd4263 identical before/after |
| recorder-concurrent-publication-red.json / green.json | Deterministic real filesystem publication race failed JSON parsing before fix; both recorder tests passed after complete-temp-file/no-overwrite atomic publication |
| host-configuration-and-pure-regression.json | **156passed33.82s**, host configuration/infrastructure/pure validation/recorder checks |
| frontend-unit-regression.json / phone-browser-final-typecheck.json | **62unitpassed**, TypeScriptpassed |
| backend-reviewed-surface-build.json / start-only-phone-candidate.json | Actual backend/worker image built; only candidate apps started; no migration/reset |
| session-coordination-browser.json | **12Chromiumpassed1.2m**: three bounded transport/CSRF stalls, fresh generation restoration, peer logout/independent context, held read/write/login responses, unknown auth result, known rejected OTP, actual D18 cookie delivery/replacedJWT denial and delayed identity rejection |
| post-recovery-runtime-and-source.json | Candidate seven services running/health checks passing where defined;127runtimePythonfiles match;132backend application/executedtest/lockfiles unchanged since523run;34frontendapp/buildinputs unchanged since real production build. CSRF200/no-store. Runner12expected/0unexpected; zero quoted8digit/JWTshapes |

The first attempt to run host and frontend recorders together exposed a partially written source manifest; host tests never started in that attempt. The deterministic recorder regression reproduced it. Completed manifests now publish atomically with no replacement, compare immutable existing content and reject mismatches. The156host and TypeScriptcommands then ran concurrently successfully. No prior passing evidence was fabricated or changed to hide the failure.

Shared preview currently works again: own incognito tab was navigated to registration and its Persian RTL text/accessibility/network snapshot read without submitting a phone or code; then the owned tab was closed. Prior other-session tab was untouched. Repository Playwright tests supply the automated race evidence; preview text inspection is not a human report-acceptance claim.

## Remaining gates and retrospective

[Independent reviews](reviews.md): Standards0hard/1Low naming heuristic corrected; Spec1P2reachable evidence-privacy path corrected. Real3-failing/3-passing guard tests and TypeScript verify the correction. Privacy guard tests use a public nonauthenticating transport dummy, not real phone-authentication proof. No independent fix retest claimed. Whole-candidate TLS, Administrator browser/demo integration, remaining browser conversions, SRS/catalog/diagrams/OpenAPI/demo/report regeneration and44-set cumulative reconciliation remain023/018/019. No new SMS mechanism or verified phone ownership is claimed.

Lessons: retain old security assertions while changing their identity/proof meaning explicitly; separate historical outbox fixtures from live public API evidence. Resource recovery is a test prerequisite, not a reason to reset data or relax limits. Immutable evidence must use atomic publication when commands run concurrently. Keep current source applicability explicit when later tooling-only fixes follow a successful application suite.

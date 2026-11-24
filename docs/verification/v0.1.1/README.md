# v0.1.1 local OTP maintenance candidate verification

Approved patch/P1-024: [contract](../../specifications/phase-1-patch-011-demo-limits.md), [operator/configuration guide](../../setup/v0.1.1-demo-otp-limits.md), [API supplement](../../api/phase-1-v011-otp-retry.md). Baseline v0.1.0 commit467868007923545883a345f237191f3b0243c91c / annotated tag object3d4103a658053410de17ee55f714f47793111764 is preserved. Patch is uncommitted/untagged, locally applied only; no push/deployment/Phase2 or professor acceptance. EXT-01/02 remain unresolved.

## Actual executed verification

| Record | Actual outcome |
| --- | --- |
| postgresql-security-regression-corrected.json | **549passed335.22s**, complete current apps plus security/public-contract/database-safety tests on guarded isolated PostgreSQL/Redis. Includes real OTP/sessions/D18/Admin/MFA/recovery/constraints/concurrency and current phone generic timing matrix. No fail/skip; legacyJUnit records safe shape/timing properties without codes. |
| host-regression-final.json | **141passed67.43s**, complete host suite including bounded settings, rejected deployed/disabled overrides, configuration/data guards, operator deployment/transport/confirmation boundaries and private reporter controls. |
| frontend-unit.json | **79passed**, including accurate retry metadata, cooldown/quota distinction, duration-only header and invalid/missing metadata without a fabricated deadline. |
| frontend-typecheck.json / frontend-production-build.json | Host typecheck and locked Docker production type/build passed. Runtime frontend42f3c88b2d0937660f4a6765626641f0d4c040855a63cac9586af67747d19388. |
| backend-production-build.json | Locked backend/worker/operations image8f4ea62bac3626d382bee671aca7ce4a365748b2ab32ee86f68a57fc5de606c8 built successfully; no dependency/migration change. |
| retry-browser.json / retry-browser-runner.json | **3passed2.9s**, controlled429negative responses on real production frontend: long quota persists beyond60s, cooldown, local absolute timestamp/server-relative duration despite1hour browser clock skew, and missing-metadata fallback. Clock fast-forward is a browser fixture, not Redis/server time manipulation. No real OTP requests. |
| real-phone-browser.json / real-phone-browser-runner.json | **2passed9.3s**, real Athlete/Coach registration and returning login with backend-generated displayed codes, completion/edit/reload/dashboard/logout. Four actual request202s, two registration201s and two login200s. Codes stay memory-only, no trace/video/private-page capture. Twelve real screenshots are only authenticated views after code UI disappears, with360/768/1440widths checked. Local/session/IndexedDB authentication storage empty; HttpOnly/Strict/narrow-path refresh cookie metadata verified. |
| focused-redis-api.json / console-local-transport.json | Separate **21Redis/API** / **34host-console** passes; overlap full runs above, never summed as distinct coverage. Real isolated reset/dry-run preserves verification/unrelated keys; corrupted type and missing confirmation refuse before deletion. Mocked Docker boundary cases prove local transport pinning/argument forwarding; no claim of a full live CLI reset against the active demo. |
| operator-active-inspect.json / operator-active-dry-run.json / active-counters-preserved.json | Actual host CLI succeeded on guarded local deployment. Existing100request keys retained byte-for-byte (aggregate Redis DUMP fingerprint), zero removed by inspect/dry-run/configuration application. Existing day100 becomes100/1000, with900slots initially available. No namespace/pepper/counter reset. |
| operator-final-inspect.json / operator-ready-inspect.json | Actual point-in-time quota after four genuine requests; shared day104/1000,15minute4/120 initially, remaining896/116. Natural expiry and subsequent legitimate activity may change availability; this is not a capacity reservation. Recently used phones keep their30second cooldown. |
| openapi-export.json | Real gatewayHTTP200/no-store,11operations; all fourOTP429responses declare Retry-After; accepted resend_after and retry metadata present. Export is docs/api/phase-1-v0.1.1-openapi.json. Runtime OpenAPI info.version remains its pre-existing0.0.0; candidate identity is explicit in release files, not invented in the export. |
| source-runtime-applicability.json |317backend source/static/test inputs match the passing full PostgreSQL run;46frontend inputs match unit/build;98runtime backend productPython files exactly match workspace. Dependency locks unchanged. Final packaging/doc closure does not alter tested application behavior. |
| preservation-and-health.json | All7candidate services running,6configured checks healthy (worker has no health check).333legacy and69pre-existing phone-demo User rows retain counts/content digests across8DBs;2authorized new synthetic demo users added (total71).531private files unchanged. No migration, database reset, private secret replacement or old-environment cutover. |

These are separate overlapping runs, not one summed test total. All records contain actual commands/times/source identities. New XML files live under ../p1-017/v011-*.xml because the established isolated runner mounts that evidence directory. Original immutable report/verification files remain unchanged. Original16historical apps/probes remain stopped for2GiBVM capacity; no engine/WSL restart or global cleanup occurred.

## Failures, review and limitations

Actual RED checks preceded config, retry, API, frontend and operator implementation. The first broad backend run stopped after103passes at an obsolete expected field list that omitted newly approvedresend_after; corrected expectation, full549run passed. Initial OpenAPI header assertion failed until generated response header annotations were added. These records remain failures, not renamed passes.

Final packaging found two browser command records under frontend/docs because their recorder destination was relative to the frontend working directory. They were moved byte-for-byte to this directory; runner JSON/screenshots already had correct paths. [Path correction](browser-record-path-correction.json) preserves original/destination paths and exact hashes. No application source, test result or image changed and no additional OTP request was made. The failed unassembled-candidate check remains candidate-unassembled-check.json; command-time source manifests retain their original paths rather than being rewritten. Current product/build applicability is independently recorded above.

[Independent reviews](reviews.md): Standards0actionable; Spec1P2remote Docker context finding. Fouractualredguards reproduced it; local-only transport resolution/pinning and sanitized environment fixed it.34hostconsole checks passed, fresh independent focused recheck confirmed resolved with0newfindings. No unresolved in-scope review finding. Reviews were source checks, not reviewer test runs.

The active demo reset was **never executed**. Isolated reset tests use separate test Redis/UUID namespaces and the same scoped algorithm/Lua, while CLI routing is exercised at the external Docker boundary with fixtures. OTP expiry300s/singleuse/fivewrong attempts, shared verification30/15m, allowlist/disclosure/production denial, CSRF, D18/Q27-A sessions and Administrator MFA remain. Demo completion still is not phone ownership. No real SMS or later-phase functionality.

Screenshots never show usable OTPs; new command/runner/schema/evidence text receives a finite private-value/credential-pattern scan. Such checks are not exhaustive absence proof, OCR certification or a new human report approval. The historical v0.1.0 privacy incident remains documented; this patch does not erase or relabel it.

The approved46pagepair and final47pagederivative remain v0.1.0 report artifacts, byte-identical to the tag. Patch-specific status/API/setup/results are supplied here and in the candidate release supplement; no regenerated report or second human approval is claimed. Stable44IDs remain; affected AC07/08/09/33/38 are verified by patch checks, and current full regression supplies the applicable preserved-security evidence. External academic qualifications remain.

## Reproduce and continue

Run the operator commands in the setup guide; refresh an old open browser tab after the local app rebuild. The higher ceiling applies to existing counters, so no reset is required to demonstrate the patch. Never use FLUSHALL/FLUSHDB or alter namespace/pepper/client identity to evade limits. Default request policy is30s/10/100phone and120/1000IP, with bounded guarded overrides only. Production limits and phone-auth unavailability are unchanged.

Candidate consistency command:

```powershell
uv run --project backend --frozen python scripts/verify-phase1-patch.py
```

See ../../releases/phase-1-v0.1.1-candidate.json plus detached checksum and external-checkpoint.json. This is a layered uncommitted candidate over the exact v0.1.0 Git tree, not a newly created Git checkpoint. Final owner review is required before commit/tag. No Phase2 work starts.

## Retrospective

Reserve an explicit isolated-demo policy rather than exhausting production-shaped daily ceilings during repeated academic verification. Compute wait at the same atomic Redis admission boundary; a key TTL or fixed frontend countdown cannot predict rolling-window capacity. Treat Docker context as part of a local-only operator authorization boundary, not merely container names. Keep reset algorithm tests separate from active data, preserve exact pre-apply fingerprints, and retain the distinction between real OTP validation and browser-only negative fixtures. No installed skill, agent instruction, hook or unrelated architecture change was needed.

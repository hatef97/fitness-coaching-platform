# P1-023 independent reproduction — CP1-01

Executed 2026-11-24 UTC by the fresh-context Codex review/reproduction agent `/root/p1023_independent_reproduction`, independently of the implementation agent. This is **partial execution evidence**, not human report review, professor acceptance or final acceptance of all44sets. EXT-01/EXT-02 remain unresolved.

## Actual preparation and results

The agent read the project rules, tracker and current `docs/demo/phase-1-phone-professor-demonstration.md`. Existing locked dependencies, built images and the running isolated HTTP phone-demo were reused. No clean-host install, image rebuild or migration execution was repeated by this agent; earlier actual schema/build evidence remains separately identified. No engine/WSL/service restart, data reset, limiter mutation, old-user cutover, Git or deployment operation occurred.

| Record | Actual result |
| --- | --- |
| `prepare-new-admin-fixture.json` | Exit0; exactly one new synthetic fixture generated. Existing operator store, key material and files preserved. |
| `provision-new-admin.json` | Exit0; the documented one-shot command provisioned only that new synthetic Administrator. No prior Administrator was reset. |
| `operator-recovery.json` / `operator-recovery-runner.json` | **1passed19.8s**. Real controlled enrollment, password reset with MFA retained, previous-session denial, emergency code, MFA reset with old-factor/session denial, new enrollment, permitted read-only Admin and360/768/1440layouts, logout. |
| `admin-returning.json` / `admin-returning-runner.json` | **1passed25.8s**. Separate subsequent login: password alone denied, fresh natural TOTP step accepted, protected account/Swagger available, logout denied access. |
| `public-demonstration.json` / `public-demonstration-runner.json` | **1passed/1failed8.7s**. Athlete completed actual phone registration, profile completion/edit/reload, independent fresh login and both logouts. Coach registration/completion/edit/reload succeeded, but its final returning-login request received **HTTP429**. The suite was stopped; no retry or bypass was performed. |

The final Coach account was preserved. A partial failed flow is not relabeled a successful Coach demonstration. The particular limiter bucket was not established by this agent; other recent browser batches share the approved IP limit. A later independent rerun requires enough naturally available request capacity for **four** public requests (two registrations/two logins), with no clearing, namespace change or ceiling change. Use a new evidence filename/directory.

## Exact continuation inputs

Nonsecret fixture filename: `117b086b2c3548ba89e9b842f04edbe9-fixture.json`. Its associated current private material is retained only under `.local/phone-demo/admin-output/`; do not print/copy its contents into evidence. Operator reset/enrollment must **not** be repeated against the already consumed fixture simply to rerun the public flow. The public test does not consume Administrator credentials.

From `frontend`, after capacity is confirmed and with new unused evidence names:

```powershell
$env:FCP_PHONE_DEMO_E2E='1'
$env:FCP_BASE_URL='http://localhost:8087'
$env:PLAYWRIGHT_NO_COPY_PROMPT='1'
$env:FCP_ADMIN_FIXTURE='117b086b2c3548ba89e9b842f04edbe9-fixture.json'
$env:FCP_SCREENSHOT_DIRECTORY='../docs/verification/cp1-01/cumulative/independent-reproduction/screenshots/NEW-public'
$env:PLAYWRIGHT_JSON_OUTPUT_NAME='../docs/verification/cp1-01/cumulative/independent-reproduction/NEW-public-runner.json'
uv run --project ../backend --frozen python ../scripts/record-verification.py ../docs/verification/cp1-01/cumulative/independent-reproduction/NEW-public.json -- node node_modules/@playwright/test/cli.js test 'professor-public-demo\.spec\.ts$' --project chromium --workers=1 --max-failures=1
```

This is a continuation command, not an executed passing result. Earlier exact commands, working directory, UTC dates, output and source manifests are in the actual records.

## Source, privacy and reproducibility limits

Preparation, provisioning and operator recovery had identical source identities before/after. During returning Admin, the implementation agent changed only the inspection/probe scripts `scripts/inspect-admin-runtime.py` and `scripts/probe-phase1-api.py`; during public demonstration only `scripts/inspect-admin-runtime.py` changed. These were not application code or the executed browser tests. The recorded before/after hashes intentionally remain different; no frozen-whole-checkout claim is made.

`observations.json` records actual results and a known-value textual privacy check: **18private values across14textual evidence files,0matches**. It checked this newly generated fixture's password/operator credentials/grants/TOTP seed/recovery values without printing them. It does not prove arbitrary secret absence or perform screenshot OCR. Actual OTPs were transient in the guarded browser flow; no code was copied into these records. Trace/video remained disabled, automatic prompt snapshots were disabled and the whole private test boundary returned only a generic error on429. Safe screenshots are under this directory. Admin reset-command/layout/stage sidecar records are named with the new nonsecret fixture ID in the parent cumulative directory because the existing test writes them there.

The documented three-command ordering worked for Administrator recovery followed by returning MFA. The public reproduction remains **incomplete because of429**, despite the earlier implementer-owned successful browser contributions. A clean-host setup and the required owner's human report/readability/secret review were not performed here.

Documentation observation: the runbook sentence that a globalOOM "caused a control-API incident" is stronger than its later qualification that the exact trigger is unproven. The recovery evidence supports observed concurrent global memory pressure as a contributor, not a conclusive timeout root cause; soften that sentence while retaining the real incident.

## Independent public continuation — completed 2026-11-24T00:30:07Z

The implementation agent retained a read-only Redis observation in `../limiter-independent-capacity.json` at00:28:20UTC identifying natural capacity for a four-request batch after62seconds. After that interval, this independent agent reran **only** the public demonstration at00:29:56UTC. No Administrator preparation/reset, limiter mutation, retry loop, source change or service restart was performed.

`public-final.json` and `public-final-runner.json` now record **2passed9.3s,0failed/0skipped/0flaky**: new real Athlete and Coach phone registration, completion, edit, reload, independent phone login, same-context logout/prior-access denial and independent-session survival/logout. Actual safe360/768/1440screenshots are in `screenshots/public-final/chromium/`. The earlier1pass/1fail429record is preserved as a separate failed attempt.

Both source identities for this final public run are identical: `ca69919c563f37ed6f86553bd0d90ff7ca976a50ad06899b1086c840435fa975`. `public-final-observations.json` retains exact UTC dates, runner counts, hashes and the new textual known-value privacy check: **18private values across2new output files,0matches**; no screenshot OCR claim. Real OTP values were never copied into this evidence.

The independent ordered demonstration is therefore now supported by actual successful recovery1case, returning-MFA1case and public2cases on this existing candidate. Earlier clean-host/build/migration limitations and pending human018/acceptance019/EXT-01/EXT-02 gates still apply. The unchanged nonsecret fixture filename remains valid for later private human Admin demonstration; do not rerun consumed grants/reset merely to reproduce public flows.

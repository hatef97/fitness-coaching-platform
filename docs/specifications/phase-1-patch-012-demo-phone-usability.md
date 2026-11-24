# Demo phone usability amendment — prospective v0.1.2 candidate

Owner approved implementation/testing/independent review on2026-11-24. Baseline is the immutable v0.1.1 commitb0889c858e722baf67f81d41da4b38d8c9f9b444 (annotated tagac065d96d2b9e269c6f2650c222eb55ac4448f6f). No commit/new tag/push/deployment/Phase2 is authorized. v0.1.2 is a candidate label only.

## Approved behavior

Only the existing explicitly enabled, exact local `phone-demo` deployment accepts every syntactically valid Iranian mobile number. Keep national09xxxxxxxxx / international+989xxxxxxxxx normalization, Persian/English digits (and existing Arabic-digit support), canonical ASCII E.164 storage, uniqueness and validation. Remove phone membership checks from issue, consume, account creation and public-session eligibility; the old sample list is no longer authentication authority or a required secret mount. Existing controlled fixture manifests may remain for tests/sample selection, and existing private files must not be deleted or overwritten.

Keep the dedicated environment/database/loopback/host/trusted-proxy guards and deployment rejection. Do not enable phone auth in generic development/production or deliver real SMS. PHONE_DEMO proof remains distinct from real phone ownership, with genuine phone_verified_atNULL. Because any valid number can obtain a displayed demo code, this local environment is for test/demo data only and is not identity assurance.

Keep separate registration/sign-in pages and generic account-state responses: a new public user registers with selected role; an existing eligible public user signs in using its bound purpose-specific challenge. Both request202only creates a pending challenge, never an account/session. The OTP input starts empty and must be entered/submitted. No auto-fill/auto-submit/authentication on issuance. Existing-number registration must not overwrite/reassign/link or silently sign in; unknown-number login must not create an account. Preserve inactive/Admin denial and ownership rules.

Unchanged security:8digit CSPRNG code,300second expiry, singleuse,5wrong attempts, configuredv0.1.1request limits30/10/100/120/1000 and accurate retry metadata,30verification attempts/15m, CSRF, HttpOnly/Strict/narrow-path sessions, D18 replacement/revocation, Q27-A, Administrator password/TOTP/recovery and existing data. No migrations, active counter reset, namespace/pepper/key replacement or production credentials/data access.

## Persian copy

Exact primary disclosure heading: **تست برای نسخه دمو**.

Explanation: **در نسخهٔ دمو، کد یک‌بارمصرف همین‌جا نمایش داده می‌شود. کد را خودتان وارد کنید؛ این روش مالکیت واقعی شمارهٔ همراه را تأیید نمی‌کند.**

Apply cohesive wording to request/verification/auth-shell/account-proof surfaces. No current frontend text should retain نمایش دانشگاهی or claim only allowlisted numbers work. Preserve RTL/accessibility/layout and existing frontend stack.

## Verification and delivery

Approved seams: pure configuration/normalization, actual PostgreSQL/Django/Redis API and session/security regressions, frontend unit/build/type and real browser UI. First reproduce unlisted-number/configuration rejection; then minimally implement, retest bothroles/new+existing accounts, canonical variants/invalid inputs, empty/wrong/expired/replayed codes, before-verification anonymous state, disclosed real code, empty input and explicit user entry. Prove non-demo/remote/spoofed access still rejects and rate limits/Admin protections persist. Use controlled test phones outside the old sample set; never send SMS or persist usable code/token in logs/screenshots/evidence. Optional privileged layout fixture must keep its independent controlled-test-account restriction and never serve as OTP proof.

Record independent Spec/Standards review againstv0.1.1 and actual results. Preserve earlier tags/reports/verification bytes. Update current setup/API/specification/release notes with this explicit amendment and fresh evidence under docs/verification/v0.1.2/. Stable44IDs remain: directly affected FR07/AC07,FR08/AC08,FR09/AC09,NFR03/AC33,NFR07/AC37,NFR08/AC38 and delivery evidence contributions39..44. EXT-01/02remain unresolved; no new professor/academic acceptance.

Status: implemented and locally verified; P1-025 complete and ready-for-human for the requested patch review. See ../verification/v0.1.2/README.md for actual results and limitations. Stop before any commit/tag.

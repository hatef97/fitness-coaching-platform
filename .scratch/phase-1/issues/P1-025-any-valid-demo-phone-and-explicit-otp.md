# P1-025: Any valid local-demo phone, explicit OTP entry and Persian demo copy

**ID:** P1-025
**Status:** ready-for-human
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-07
**Implementation status:** complete
**Blocked by:** None within approved scope; commit/tag/push/deploy/Phase2 and active-demo counter reset remain unauthorized.
**Authority:** Owner explicitly approved demo-only usability amendment2026-11-24; baselinev0.1.1 and prior tags immutable.

## Scope and dependencies

Implement [approved patch contract](../../../docs/specifications/phase-1-patch-012-demo-phone-usability.md) on completed P1-001..024. Backend removes phone allowlist authorization consistently while retaining exact local environment guards, canonical validation, OTP/session/security rules. Frontend updates Persian copy and retains empty OTP input/explicit submission for both registration/login. Test sample manifests remain fixtures only; no production phone auth, real SMS, database migration/reset, automatic account linking, role change or verification bypass.

## Requirements and completion

Stable44requirement/acceptance mappings preserved. Affected FR07/AC07,FR08/AC08,FR09/AC09,NFR03/AC33,NFR07/AC37,NFR08/AC38; API/setup/release evidence contributions39..44.

- [x] Any valid Iranian number, including outside old samples, normalizes/registers/logs in only in guarded demo.
- [x] Invalid inputs, non-demo/production/untrusted ingress and ineligible accounts remain rejected.
- [x] New/returning flows remain anonymous before explicit OTP entry and reject blank/wrong/expired/replayed codes.
- [x] Persian heading تست برای نسخه دمو and natural no-ownership explanation verified in responsive RTL UI.
- [x] Actual backend/frontend/build/browser/security results and independent review/corrections recorded without usable OTP evidence.
- [x] Setup/API/spec/release documentation and durable checkpoint match delivered candidate; data/tags/backups preserved.

## Evidence and limitations

Implemented and verified: final571 PostgreSQL/auth/security passed202.15s,141 host passed43.35s,79 frontend units, production type/build,4 genuine Chromium journeys passed13.0s. Earlier focused31/76,40 review corrections and2 first browser journeys overlap; not additive. Independent Spec2 findings and Standards1 low heuristic corrected; root source review and affected/full regressions passed. See [complete evidence](../../../docs/verification/v0.1.2/README.md) and [setup](../../../docs/setup/v0.1.2-demo-phone-usability.md). All7 candidate services running; no migration/reset.333 legacy+71existing demo accounts/110privatefiles preserved;6 synthetic test accounts added. Original tags, report artifacts,20archives/2bundles preserved. Historicalv0.1.1tests are provenance, not proof of new policy. EXT-01/02unresolved. Owner review before commit/tag; no such action performed.

## Comments

2026-11-24: AI-maintained local record of explicit owner-approved new demo behavior, not a defect in earlier approved allowlist policy. Preserve all prior records and private data. No routine approval needed for implementation/tests/review.

2026-11-24 closure: implementation complete; ready-for-human denotes requested patch review, not a technical blocker or new academic acceptance. No Phase2.

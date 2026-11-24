# P1-020: Expand phone identity safely and verify legacy preservation

**ID:** P1-020
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-00
**Implementation status:** complete
**Blocked by:** None; CP1-01v1.0 implementation approved. Real/unconfirmed legacy accounts block their environment cutover.
**Execution authorization:** CP1-01v1.0 owner approval2026-11-23; no routine inter-ticket approval. No destructive data operation or Git/deployment action.

## Authority and scope

Approved [CP1-01contract](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md#binding-approval-addendum--cp1-01-v10), specification/checklist/technical-plan revision0.3 and PROJECT_RULES apply. This is new approved scope, not a historical defect. Read tracker/triage/domain instructions before updates.

Add nullable phone and explicit legacy/demo proof/channel metadata with PostgreSQL constraints; preserve all existing values/UUIDs/profiles/Admin/session records. Verify pure normalization and fresh/populated isolated migrations before cutover. Do not change entry-point authentication until compatibility is verified.

## Frontend and backend responsibilities

Backend: authoritative validation, PostgreSQL constraints/transactions, strict demo identity/proof eligibility and unchanged Admin/session security. Frontend: real API-driven Persian RTL forms/account state; no fabricated email/phone, ownership badges, statistics or later-phase features. P1-020 is the approved expand/compatibility prerequisite; its UI integration follows021.

## Requirements and acceptance

All44stable pairs remain in the [CP1-01impact matrix](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md#all44-acceptance-set-impacts-stable-mappings-retained); ticket evidence denotes contributions, not complete phase acceptance.020focusesAC01-06/16/21/28-30/35-37;021focusesAC02-09/11-20/31-34/37-38;022focusesAC10-30/33-34/37;023reconciles all44, especially39-44. No old email test establishes phone behavior.

## Implementation and verification checklist

- [x] Read prerequisites and confirm actual dependency evidence.
- [x] Test-first at approved pure/API/PostgreSQL/browser/operator/configuration seams; real failing result before minimal corresponding implementation.
- [x] Preserve data/security and execute relevant meaningful tests, retaining commands/context/outcomes without secrets.
- [x] Review against approved scope/repository standards; independent review at integrated exits where available; fix confirmed findings and rerun affected checks.
- [x] Update truthful docs/evidence/checkpoint and short retrospective; do not mark complete with unmet acceptance.

## Documentation and evidence

Update affected schema/API/UI/technical/demo/report records as delivered. Execution evidence: docs/verification/cp1-01/schema/README.md;78focusedpure,156account,26targetedmigration/challenge and310pinnedaccount/Admin/schema checks passed (overlap, not additive). Actual source manifests retained; original/incomplete failures preserved. All16originalapp/probeprocesses restored and5origins200/no-store. Noexistingdatabasecutover. Record only real command/date/source/environment/result; no OTP/password/TOTP/refresh/access/recovery/grant values or secret-bearing screenshots/traces.

## Limits and external dependencies

EXT-01table interpretation andEXT-02deadline unresolved. No maps, coaching transactions/payments/chat/plans/analytics, SMS provider, account linking/number reassignment, refresh rotation/reuse detection.018and019remain incomplete until their actual human/acceptance gates. Preserve existing data, private.local and permanent hidden tickets; external checkpoints exclude secrets.

## Comments

2026-11-23: Published from the four-work-package proposal explicitly approved with safeguards by the owner. AI-generated implementation record; no implementation/test success inferred from publication.

2026-11-23 scoped completion:accounts0005/public_auth0003and actualpopulated/freshPGpreservation verified. IndependentSpec0;Standards1P2sourceidentificationgap fixed withactualred/green recorder test andpinned310run;parentfixreview, noindependentretestclaim. Source27f132b09fdbfc6b3aef836b79a71cb32a584f969e87f9b0fb0a99ff395add97. Appsourceunchangedafterrun;laterdocclarificationseparatelyrecorded. EarlierbroadF/interruptionunexplainedandretained; focused3andcomplete310passed. Lesson:SQLdefaultsneededforoldwriters;sourcepinningbelongsinrunner. Next021realguardedphoneflow/UI;noacademicacceptance.

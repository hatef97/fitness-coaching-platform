# P1-021: Deliver redesigned real phone-demo registration

**ID:** P1-021
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-02
**Implementation status:** complete
**Blocked by:** P1-020
**Execution authorization:** CP1-01v1.0 owner approval2026-11-23; no routine inter-ticket approval. No destructive data operation or Git/deployment action.

## Authority and scope

Approved [CP1-01contract](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md#binding-approval-addendum--cp1-01-v10), specification/checklist/technical-plan revision0.3 and PROJECT_RULES apply. This is new approved scope, not a historical defect. Read tracker/triage/domain instructions before updates.

Build coherent Persian RTL UI primitives and real registration/OTP/completion/dashboard flow for both roles. Backend-generated visible code only for allowlisted synthetic numbers, dedicated loopback-only demo, trusted-proxy/CSRF safeguards, production fail-closed, no ownership claim. Preserve D18 transactions and real persistence.

## Frontend and backend responsibilities

Backend: authoritative validation, PostgreSQL constraints/transactions, strict demo identity/proof eligibility and unchanged Admin/session security. Frontend: real API-driven Persian RTL forms/account state; no fabricated email/phone, ownership badges, statistics or later-phase features. P1-020 is the approved expand/compatibility prerequisite; its UI integration follows021.

## Requirements and acceptance

All44stable pairs remain in the [CP1-01impact matrix](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md#all44-acceptance-set-impacts-stable-mappings-retained); ticket evidence denotes contributions, not complete phase acceptance.020focusesAC01-06/16/21/28-30/35-37;021focusesAC02-09/11-20/31-34/37-38;022focusesAC10-30/33-34/37;023reconciles all44, especially39-44. No old email test establishes phone behavior.

## Implementation and verification checklist

- [x] P1-020 complete with real migration/compatibility evidence and verified external checkpoint.
- [x] Actual red/green pure/configuration/API/PostgreSQL/frontend/browser results retained.
- [x] Real integrated both-role registration/completion/profile and preliminary returning login; strict synthetic demo/data/security boundaries verified in scoped checks.
- [x] Independent Standards0 and Spec0; no unresolved finding reported within this scope.
- [x] Actual API guide/generated schema, evidence, checkpoint and retrospective updated.

## Documentation and evidence

Actual evidence and limits: [P1-021 verification](../../../docs/verification/cp1-01/registration/README.md), [independent review](../../../docs/verification/cp1-01/registration/reviews.md), [API contract](../../../docs/api/phase-1-contract.md). Real three-test Chromium integration and nine-case focused PostgreSQL/API security run passed; overlapping earlier unit/schema/config checks and real builds recorded separately. Full legacy-test conversion, concurrency/Administrator/TLS regression belong to022; cumulative SRS/diagrams/report delivery belongs to023/018. Completion here does not certify all acceptance sets or human report review.

## Limits and external dependencies

EXT-01table interpretation andEXT-02deadline unresolved. No maps, coaching transactions/payments/chat/plans/analytics, SMS provider, account linking/number reassignment, refresh rotation/reuse detection.018and019remain incomplete until their actual human/acceptance gates. Preserve existing data, private.local and permanent hidden tickets; external checkpoints exclude secrets.

## Comments

2026-11-23: Published from the four-work-package proposal explicitly approved with safeguards by the owner. AI-generated implementation record; no implementation/test success inferred from publication.

2026-11-23 scoped completion: dedicated new phone-demo8087 migrated from observed-empty schema, original databases not cut over. Genuine transient challenge consumed for both roles with phone-only identities and explicit no-ownership proof. Safe responsive screenshots and real source/image/OpenAPI identity retained. Production phone auth unavailable. Original16app processes were started and observed running, but restoration HTTP probe timed out under resource pressure; do not claim current five-origin health. Exact app processes will be paused again for022serial tests and restored at the integrated exit; all data services retained.

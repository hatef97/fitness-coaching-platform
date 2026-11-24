# P1-022: Deliver redesigned returning phone login and owned account flows

**ID:** P1-022
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-04
**Implementation status:** complete
**Blocked by:** None currently; P1-021 satisfied and bounded recovery/preservation/isolation checks passed. Observe Docker resource constraint.
**Execution authorization:** CP1-01v1.0 owner approval2026-11-23; no routine inter-ticket approval. No destructive data operation or Git/deployment action.

## Authority and scope

Approved [CP1-01contract](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md#binding-approval-addendum--cp1-01-v10), specification/checklist/technical-plan revision0.3 and PROJECT_RULES apply. This is new approved scope, not a historical defect. Read tracker/triage/domain instructions before updates.

Complete polished login/profile/navigation/loading/error states with real phone identity and explicit demo proof. Preserve name validation, role/ownership/Coach rules, memory-only access, restoration/logout/replacement/cross-tab races; regress unchanged Admin security.

## Frontend and backend responsibilities

Backend: authoritative validation, PostgreSQL constraints/transactions, strict demo identity/proof eligibility and unchanged Admin/session security. Frontend: real API-driven Persian RTL forms/account state; no fabricated email/phone, ownership badges, statistics or later-phase features. P1-020 is the approved expand/compatibility prerequisite; its UI integration follows021.

## Requirements and acceptance

All44stable pairs remain in the [CP1-01impact matrix](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md#all44-acceptance-set-impacts-stable-mappings-retained); ticket evidence denotes contributions, not complete phase acceptance.020focusesAC01-06/16/21/28-30/35-37;021focusesAC02-09/11-20/31-34/37-38;022focusesAC10-30/33-34/37;023reconciles all44, especially39-44. No old email test establishes phone behavior.

## Implementation and verification checklist

- [x] P1-021 complete; bounded recovery/data-preservation/isolation gates passed before resuming.
- [x] Real red/green conversion, Admin projection, recorder concurrency and browser privacy regressions retained.
- [x] 523PostgreSQLapplication/security checks,156host,62frontendunit,12genuine phone/session Chromium and3privacyguardchecks passed; overlapping targeted runs separately recorded.
- [x] Independent Standards0hard/1Low and Spec1P2; confirmed findings corrected, affected checks passed. No independent fix retest claimed.
- [x] API/architecture/schema addenda, actual evidence/source/runtime identity/checkpoint/retrospective updated.

## Documentation and evidence

Actual [verification](../../../docs/verification/cp1-01/session-flows/README.md), [independent reviews/corrections](../../../docs/verification/cp1-01/session-flows/reviews.md), [Docker recovery](../../../docs/verification/cp1-01/recovery/README.md) and post-recovery-runtime-and-source.json identify outcomes/limits. P1-023 retains cumulative TLS/Admin/browser/demo/academic artifacts and44scenario reconciliation; scoped022completion does not certify those gates or phone ownership. No secret-bearing trace/screenshot/body capture is counted as evidence.

## Limits and external dependencies

EXT-01table interpretation andEXT-02deadline unresolved. No maps, coaching transactions/payments/chat/plans/analytics, SMS provider, account linking/number reassignment, refresh rotation/reuse detection.018and019remain incomplete until their actual human/acceptance gates. Preserve existing data, private.local and permanent hidden tickets; external checkpoints exclude secrets.

## Comments

2026-11-23: Published from the four-work-package proposal explicitly approved with safeguards by the owner. AI-generated implementation record; no implementation/test success inferred from publication.

2026-11-23 started after scoped021completion: preserve every meaningful old email-era security assertion, converting public request/verification helpers to actual phone-demo behavior. Legacy SMTP/outbox assertions remain historical-channel compatibility checks, not active public email endpoints. Fresh challenge codes stay only in test memory; no trace/body/secret capture. Exact paused app-process record is registration/paused-for-p1022.json. No data-service stop/reset or existing-environment cutover.

2026-11-23 runtime stop: independent bounded `docker ps` and `docker version` probes both failed with `Error response from daemon: i/o timeout` (about6.3s each). Docker control cannot inspect or reliably stop/start app containers; first restored-origin HTTP check also timed out. See registration/docker-control-diagnosis.json. Terminated only our three hung CLI clients, not Docker Desktop/daemon/VM. No remaining security suite was executed or claimed. No P1-022 source/test conversion has yet been made. Shared engine also hosts unrelated job-board; global restart was not attempted. Restore engine control without resetting data, inspect exact app list and preserved volumes, then resume the phone-test conversion and required regressions. The19-name app-stop request was submitted but did not return; its final state is UNKNOWN, not confirmed paused/restored. All data/unrelated services were excluded from that request. Read-only runtime recovery/inspection is next, not a new routine implementation approval.

2026-11-23 recovered without mutation/restart: version0.14s, expected local context/Hyper-V, no WSL involvement. Exact19apps now confirmed stopped. All fitness data containers healthy; seven legacy aggregate inventories unchanged, newphone4accounts/4profiles/8sessions preserved, externalZIP SHA/2660CRCs verified, Compose config and guarded internal test isolation checked. VM globalOOM observed during incident, unrelated mysqld killed; exact timeout cause/trigger remains qualified, unrelated service not changed. See docs/verification/cp1-01/recovery/README.md. Owner authorized resume after checks; run serial tests with saved apps stopped, then candidate-only browser services. Do not bulk-start19apps on2GiBVM. No022completion inferred from recovery.

2026-11-23 scoped complete after actual tests/review corrections above. Original16oldapps remain stopped for capacity; only newcandidate apps restored, data services preserved. Sharedengine responsive, seven candidate services running/healthchecks passing where defined. No engine restart/settings change, data reset or Git operation. Continue023autonomously; stop at renewed018human review,019after approval. Whole-candidate realSMS ownership remains unavailable and EXT-01/02unresolved.

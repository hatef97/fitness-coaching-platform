# P2-011 durable refunds - reviewed completed increment

2026-12-01; baseline34cb4f34b0402a9be3ad0becef429d52d7960cc0. P2-010 complete; no public checkout/activation or storage adoption. Approved seams: real isolated PostgreSQL domain/ledger/worker and Mock-adapter boundary for outage/lost-response injection, not internal call-count mocks. TDD begins with durable obligation ownership of actual refundable captures. No final AC passed. Paid public closure012 and checkout013 remain subsequent work.

## Actual implementation and executed verification

P2-011 complete2026-12-02 after fresh completed independent review. All98 final multi-ticket acceptance sets remain unverified. No public activation, paid closure API, storage adoption, real payment or operational restore acceptance is claimed.

RefundObligation owns exactly one full debt per verified refundable charge. Transfer/debt/work commit together, immutable identity and verified-return constraints protect truth, terminal financial history cannot be deleted by runtime. The singleton worker queries the stable provider key before initialization, keeps pending debt on outage/unknown result, recovers interrupted work and repairs missing jobs. Existing BLOCKED work has a narrow operator retry command; it cannot create debt or choose amounts/results. See [actual architecture/schema](../../architecture/phase-2-delivered-increment.md#p2-011-durable-full-refunds-reviewed-completed-increment) and [operator/API contract](../../api/phase-2-delivered-contract.md#p2-011-refund-operations-no-new-http-mutation).

| Evidence | Observed outcome |
| --- | --- |
| [Obligation red](durable-obligation-red.json) / [green](durable-obligation-green.json) | Missing model1failure ->1pass, real refundable capture/debt/work/idempotency |
| [Worker red](worker-confirmation-red.json) / [green](worker-confirmation-green.json) |1failed/1passed ->2passed; actual confirmed return only |
| [Identity red](refund-identity-red.json) / [green](refund-identity-green.json) |4 SQL identity/delete/false-confirmation failures ->48 affected finance/worker passes after guards |
| [Missing-work red](missing-work-red.json) / [green](missing-work-green.json) | Missing-job case failed ->7refund passes including bounded repair |
| [Failure/concurrency](refund-failure-and-concurrency.json) |16refund/worker passes; outage, pending actual outcome, committed lost response and concurrent reconciliation |
| [Operational regressions](refund-operational-regressions.json) |55finance/worker passes including primary hold preserved across two extra refunds, deferred missing-debt rejection and actual fresh-process worker recovery |
| [Blocked retry red](blocked-retry-red.json) / [green](blocked-retry-green.json) | Missing command1failure ->19refund/worker passes; retry existing debt only |
| [Full backend](pre-review-backend-regressions.json), [JUnit](pre-review-backend-regressions.xml) |759passed, exit0,12existing JUnit record_property warnings,289.20seconds; pinned25source files unchanged at resumed review |
| [Resource serialization](resource-serialization.json) | Only owned stateless frontend stopped/restored for broad run; data services preserved |
| [Populated upgrade](refund-populated-upgrade.json) |31actual tables,8existing identity/security tables preserved through forward upgrade, repeat no-op and model-state consistency |
| [Runtime proof](runtime-refund-privileges.json) | Actual fcp_app9SQL denials,2ORM immutable-update denials, debt amount rejection and full actual return, deferred checks; all synthetic fixtures rolled back |
| [Independent review](independent-review.md) | Fresh completed Standards0violations/optional Low rationale, Spec0findings; failed initial requests retained honestly |

Counts overlap and are not summed. No frontend source/dependency changed; the preceding10shared-origin browser and89frontend/typecheck/build results remain applicable to unchanged UI. Integrated funded closure and checkout receive fresh browser verification in012/013; this technical prerequisite needs no standalone product screen. All test targets use synthetic data and real PostgreSQL; Mock outage injection is at the approved provider adapter boundary, not replacement of required datastore integration.

## Handoff

Next lowest eligible ticket012;015 is independently dependency-eligible. Closure012 must reclassify full held money and create debt in the SAME transaction as terminal state/access/capacity changes, without provider IO. Activation013 belongs inside existing reconciliation after verified hold/primary linkage and must deliberately handle replay without reopening closed service. Same-DB Mock/debt/history are included in future matched-checkpoint backup021/022; those operational requirements are not passed here.004 remains separately storage-blocked/unadopted.

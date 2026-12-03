# Cumulative delivered SRS — Phase2 candidate

2026-12-03. This delivered-state supplement extends the unchanged [Phase1 SRS](phase-1-srs-v1.1.md), preserving its later README-linked auth/UI/session amendments. It does not replace/rewrite the approved [Phase2 specification](phase-2-specification.md), [98-set acceptance contract](phase-2-acceptance-checklist.md), Q01–Q17, CP2-01v0.2.1/C07 corrections or D24 optional-field decision.

## Scope and actors

Guests discover eligible synthetic Coaches and available online training/nutrition packages. Athlete and Coach authenticate through the existing guarded local entered-OTP flow; Administrator uses independent password/TOTP controls. Registration alone never qualifies a Coach. No public phone/email/fabricated credentials/history/ratings are shown. Coach profile/package/capacity ownership is enforced on the backend. Infrastructure operators remain trusted; application Admin status never grants medical access.

Athletes submit one selected package per engagement, complete service-specific initial JSONB assessment and explicit consent, review immutable commercial terms and track response/payment/activity/closure. Multiple Coaches and independent service types are allowed, but only one open Athlete+Coach+type tuple. Accepted-unpaid/active occupy one shared Coach capacity; awaiting-response does not. Reduction below occupancy and oversubscription are rejected under concurrent requests. Exact72h response/48h payment deadlines expire at equality. Duration begins only on confirmed activation, each day24hours; terminal states never reopen.

Mock invoice equals snapshotted integer-IRR price; UI labels whole toman with exact10:1 conversion. Backend verifies actual identity/invoice/amount/currency/status. Unknown attempts block new attempts. Duplicate callbacks have no duplicate effects; independent additional/late payments are recorded then refunded. Escrow and immutable transfer history remain truthful; refund pending persists until actual provider confirmation. Cancellation/expiry/eligibility loss/essential-consent withdrawal release capacity/revoke access immediately, independent of refund completion. Period end without real delivery is unfulfilled/full refund. No fake delivery/payout/fees/commission/tax/discount/cart/subscription exists.

## Assessment, files and data lifecycle

Required initial fields and optional sensitive/service-specific fields remain exactly in Q09/approved specification. Declared age18+ is participation policy, not verified identity. Sensitive content/files are optional and never block payment. Drafts are private, initial submitted assessment is fixed before activation; active updates require fresh consent to exact replacement version. Current shared version only; no cross-engagement copy. Sensitive withdrawal keeps engagement, essential withdrawal closes it. Optional initial field deletion before activation requires explicit withdraw/cancel/new request; whole-section deletion with consequence confirmation remains possible.

Private encrypted JPEG/PNG/PDF uses Magic Bytes, image cleanup,10MiB perfile/10retained/50MiB total. New file requests always reauthorize even with an old signed link; already-authorized in-flight responses may finish. No remote recall of downloaded copies. Coach assessment access ends immediately at closure; owner retains up to30days, followed by automatic logical expiry and verified physical cleanup/retry. Audit preserves actor/action/resource/time, not erased medical values.

Encrypted matched database+ALL-Mock+object checkpoints are local synthetic operations. Current integrity/environment/checkpoint-bound manifest covers closure, eligibility, supersession, consent withdrawal and deletion. Missing current state leaves private access disabled. Rollback discards post-checkpoint synthetic activity. Backups containing effectively deleted content expire no later than effective deletion+7days, including pending cleanup. See [actual recovery procedures and limitations](../setup/phase-2-restore-operations.md); no production DR/regulatory compliance claim.

## Quality and verification contract

Preserve Phase1 authentication, memory-only JWT, HttpOnly refresh/CSRF, session revocation/cross-tab/stale-response guards, secured Admin and Persian RTL responsive design. Errors, loading/empty/pending/denial states use actual backend status, without fabricated dashboards. Tests use real isolated PostgreSQL/Redis/SILO, real shared-origin Django/Next browser and isolated operational cleanup/restore. Synthetic data only; secrets excluded from evidence.

[Executed cumulative reconciliation](../verification/p2-023/acceptance-reconciliation.md) establishes89technical passes at023. P2-024 owns six documentation/setup sets;026/027/028 remain separate report/final/Git gates. [Current delivery evidence](../verification/p2-024/README.md) records actual reproduced OTP/product/storage/refund journey and source applicability. No unexecuted criterion or professor judgment is passed by this SRS. Updated API, full physical ERD, architecture, tests/reviews, demo, exact offline Persian report/print artifact, acceptance and separately verified release remain mandatory cumulative academic deliverables.

## Stable traceability

| Contract | Authoritative location |
| --- | --- |
| 74functional,16nonfunctional/security,8delivery requirements and98AC sets | Approved specification/checklist linked above; stable IDs unchanged |
| 17owner decisions and final reconciliation | [Clarification](../requirements/phase-2-clarification.md), [reconciliation](../requirements/phase-2-reconciliation.md) |
| 72original stories, implementation/final-verifier ownership,28tickets/31acyclicedges | [Coverage](../../.scratch/phase-2/coverage.md), [tracker](../../.scratch/phase-2/README.md) |
| Simplified operations and exact storage identity/qualification | [CP2-01](phase-2-amendment-01-academic-simplification.md), ADR0009/0010, current demo guide |
| Actual implementation / source / verification status | Root README, phase progress and per-ticket executed evidence |

EXT-01 table interpretation, EXT-02 schedule and EXT-03 professor confirmation of MinIO-derived SILO are owner academic qualifications. No invented table target, deadline or professor acceptance. Phase3 actual programs/revisions/release/commission/settlement/credentials/chat/rating and Phase4 production deployment are not delivered here.

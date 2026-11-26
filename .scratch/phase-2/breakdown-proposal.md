# Phase 2 ticket breakdown proposal

Date:2026-11-26. **Draft for the owner's to-tickets step4 review; not a published ticket set.** Requirements/specification/technical plan and ADR0005–0008 are formally approved; no implementation authorization exists. Observed phase-2 HEAD319f718de53822ef48b11b6d94992b13d92e08b3, stable v0.1.3 at ae1e38f4ba46230f8f7dccc39582d675681db106, existing uncommitted documents preserved.

## Review and publication boundary

The installed [to-tickets skill](../../.agents/skills/to-tickets/SKILL.md) step4 says “Iterate until the user approves the breakdown.” The [local tracker](../../docs/agents/issue-tracker.md) says “For to-tickets, present the proposed breakdown and dependencies for user review before creating ticket files.” Therefore this document is the complete reviewable proposal, not a combined published issue. After breakdown approval, publish **one file per approved ticket** under .scratch/phase-2/issues/P2-NNN-descriptive-slug.md, retaining IDs and each ticket's own fields/criteria/references. No issue files/directory have been created at this stage. Approval of this proposal authorizes publication only; consolidated implementation and separate Git authorization remain distinct.

## Shared authority and completion contract

Read [approved specification](../../docs/specifications/phase-2-specification.md), [acceptance contract](../../docs/specifications/phase-2-acceptance-checklist.md), [technical plan TP1–TP17](../../docs/specifications/phase-2-technical-plan.md), [physical design](../../docs/database/phase-2-proposed-schema.md), [API contract](../../docs/api/phase-2-proposed-contract.md), [requirements reconciliation](../../docs/requirements/phase-2-reconciliation.md), [glossary](../../GLOSSARY.md), [workflow](../../docs/agents/development-workflow.md) and [coverage ownership](coverage.md). Source IDs/ACs below are contributions, not passed criteria. Coverage supplies exact original source/decision tags and primary/final verification ownership.

Approved ADR sources: [0001](../../docs/adr/0001-engagement-commercial-boundary.md), [0002](../../docs/adr/0002-request-commercial-terms-snapshot.md), [0003](../../docs/adr/0003-closed-engagement-financial-obligations.md), [0004](../../docs/adr/0004-assessment-access-and-deletion-boundary.md), [0005](../../docs/adr/0005-phase-2-transaction-gate.md), [0006](../../docs/adr/0006-mock-provider-and-transfer-ledger.md), [0007](../../docs/adr/0007-private-file-access-gateway.md), [0008](../../docs/adr/0008-privacy-journal-and-encrypted-assessments.md). Preserve the delivered Phase1 contract/amendments linked by root README and its retrospective, rather than treating old email/demo wording as current policy.

All entries: Category enhancement; initial Implementation status not-started; Verification not executed; Evidence none; no ticket complete. Proposed triage is ready-for-agent except human judgment P2-026/P2-028 ready-for-human. Triage is not execution permission and does not waive predecessors. Technical foundations are genuinely verifiable prerequisites; feature tickets integrate applicable schema/service/API/UI/tests. No speculative wide refactor is identified; preserve existing auth rather than preemptively redesign it.

For every applicable ticket:
- Backend current session/role/ownership/state/eligibility/deadline/consent/content version/deletion guards, CSRF and IDOR negatives ship with the capability, not as final hardening.
- Use existing RTL design/auth/navigation; real backend data, loading/empty/error/validation/denial/pending states, safe generation/cross-tab/async/Blob cleanup. No token persistence or fabricated future functionality.
- Define meaningful red/green behavior checks at approved seams, implement a narrow complete path, run affected regression/build/type checks, independent Standards+Spec review, fix confirmed in-scope findings, rerun affected checks. Real PG/Redis where applicable, real MinIO and real shared-origin browser/operational proof cannot be replaced by mocks.
- Record source/environment/command/date/outcome/output, failures/skips/limits and safe screenshots where relevant; update ticket and durable progress only after actual completion. Never sum overlapping suites into false acceptance.
- Incrementally update affected SRS/API/actual schema/migration/ERD/architecture/demo/report contributions and evidence; future delivery tickets consolidate rather than invent them at the end.
- Do not commit/tag/push/deploy, modify installed skills, run destructive live operations or weaken approved boundaries. Escalate only material unapproved product/architecture/security changes, destructive operations or genuine external blockers. Routine implementation/test/review corrections are autonomous once authorized.

## Confirmed upload clarification

The owner explicitly confirmed2026-11-26 that previous “authentication before unauthorized upload spooling” wording **does not change TP8/TP13**. Strictly bounded pre-Django-auth request-body spooling in tmpfs is permitted; strict per-request/aggregate resources, concurrency and timeouts are required. Existing authentication, applicable CSRF, ownership, engagement state and consent must precede protected processing/MinIO writes. Reject/failure/interruption cleanup and unauthorized/resource-exhaustion regressions belong to P2-004/P2-017. No unresolved boundary decision remains.

## Numbered proposed breakdown

### 1. P2-001 — Isolated dependencies and real-service compatibility

**What to build:** Verify a reproducible guarded Phase2 target with real PostgreSQL, Redis and MinIO before dependent work.

**Blocked by:** None (dependency frontier candidate only; owner approvals still required).

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S00
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending.

**Scope and integration:** Verify candidate MinIO source/image, Python3.14 SDK/Pillow/pikepdf/jsonschema compatibility and pins/notices; extend existing environment/target guards, separate secrets/networks/volumes and synthetic fixtures. No actual feature UI is needed for this infrastructure prerequisite.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** TP1,TP3,TP13,TP14; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-NFR-012, P2-NFR-016; corresponding ACs: P2-AC-086, P2-AC-090. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-004/P2-AC-004, P2-NFR-008/P2-AC-082, P2-NFR-011/P2-AC-085, P2-NFR-012/P2-AC-086, P2-NFR-016/P2-AC-090, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Fresh and populated isolated targets preserve Phase1 identities, sessions and private data; wrong targets fail before mutation.
- [ ] Record actual build/import/service outcomes, versions and image hashes; failed compatibility blocks dependent work or escalates if approved design cannot be met.
- [ ] MinIO stays private with separate bootstrap/runtime credentials; no unrelated service restart, destructive cleanup or quota reset.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** Configuration/real-service smoke, dependency build/import, target-negative and affected Phase1 setup regression. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 2. P2-002 — Command gate, safe audit and durable work

**What to build:** Provide the shared transaction, idempotency and recoverable worker boundary used by all Phase2 operations.

**Blocked by:** P2-001.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S00
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Create required app scaffolding, additive participation/audit metadata, CommandReceipt/WorkItem schema; preserve session→gate→sorted actors/aggregates order, post-lock DB clock, typed errors and centralized policy. Worker claims and commits leases before entering domain gate; no provider/storage IO inside business transactions. Preserve the approved S00 gate with a bounded real-PostgreSQL proof of the planned ledger posting-function contract and role invariants using disposable isolated financial fixtures: allowed transfers/conservation, event uniqueness, fixed-search-path narrow SECURITY DEFINER and runtime mutation denial. No production finance/Invoice FK model is created here; P2-010 integrates the actual models/functions and reruns the complete proof. The early probe is mechanism feasibility, not passed financial acceptance.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** TP2–TP5,TP9,TP11; ADR0005; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-NFR-004, P2-NFR-005, P2-NFR-006, P2-NFR-011; corresponding ACs: P2-AC-078, P2-AC-079, P2-AC-080, P2-AC-085. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-051/P2-AC-051, P2-FR-004/P2-AC-004, P2-FR-013/P2-AC-013, P2-FR-018/P2-AC-018, P2-FR-025/P2-AC-025, P2-FR-068/P2-AC-068, P2-FR-070/P2-AC-070, P2-NFR-001/P2-AC-075, P2-NFR-003/P2-AC-077, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-006/P2-AC-080, P2-NFR-009/P2-AC-083, P2-NFR-011/P2-AC-085, P2-NFR-012/P2-AC-086, P2-NFR-014/P2-AC-088, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Before S01, execute and record the S00 ledger-function/role/conservation/unique-event proof against isolated real PostgreSQL; no unsafe direct mutation succeeds. Full production-model acceptance remains with P2-010/P2-023.

- [ ] Independent connections prove lock ordering, time after contention and same-key replay/different-body conflict.
- [ ] Lease/fencing/crash/retry tests retain pending work and reject stale completion; on_commit alone is never durable work.
- [ ] Audit SQL/runtime boundaries are append-only and typed; sentinel medical/auth/ticket content never enters immutable metadata.
- [ ] Existing public session/CSRF/phone-demo and separate Administrator safeguards remain unchanged; normal profile editing cannot invert locks.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/A/P/O gate/time/receipt/work/audit constraints and runtime-role grants; targeted existing session/Admin regressions, plus the bounded early S00 SQL ledger-function/role proof. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 3. P2-003 — Encrypted sections and independent privacy journal

**What to build:** Make private JSONB sections and revocation/deletion intent durable without sensitive immutable history.

**Blocked by:** P2-002.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S00
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Define logical Section/Consent schema contracts and authenticated encrypted envelopes using existing cryptography, mounted keys/kid/nonce/AAD; physical Section/Consent models arrive in P2-008 after the Engagement FK exists. Implement external fsynced authenticated journal/current head, access-barrier index and DB mirror/replay, including key rotation/recovery/retirement and eraseable command digest ownership. This prerequisite uses opaque fixture identities and does not create a migration dependency cycle.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** TP3,TP5,TP7,TP10; ADR0004/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-NFR-008; corresponding ACs: P2-AC-082. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-012/P2-AC-012, P2-FR-032/P2-AC-032, P2-FR-033/P2-AC-033, P2-FR-036/P2-AC-036, P2-FR-038/P2-AC-038, P2-FR-063/P2-AC-063, P2-FR-064/P2-AC-064, P2-FR-065/P2-AC-065, P2-FR-066/P2-AC-066, P2-FR-067/P2-AC-067, P2-NFR-004/P2-AC-078, P2-NFR-006/P2-AC-080, P2-NFR-007/P2-AC-081, P2-NFR-008/P2-AC-082, P2-NFR-011/P2-AC-085, P2-NFR-012/P2-AC-086, P2-NFR-013/P2-AC-087, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 58, 61, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Actual JSONB holds ciphertext envelopes; wrong key/AAD/tamper fails closed while logical service schemas validate before/after decryption.
- [ ] Inject failure before append, after fsync before DB commit, and after commit before acknowledgement; durable revocation intent remains authoritative.
- [ ] Old DB plus current independent journal cannot grant deleted/revoked content; missing/corrupt/gapped head refuses private readiness.
- [ ] No medical values/keys/files in audit, finance or journal; old backup journal alone cannot establish current continuity.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/P/O encryption/schema negatives, actual fsync/restart/head checks and rollback/replay; real MinIO restoration is P2-022. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 4. P2-004 — Private storage and bounded ASGI boundary

**What to build:** Prove the private object adapter and bounded upload/access boundary before public attachment operations.

**Blocked by:** P2-003.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S00
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Implement private encrypted opaque-object adapter, current-authorized application gateway seam and safe headers/redaction. Add exact-route ASGI header/cumulative bounds, aggregate resource/admission/concurrency/timeouts and bounded TMPDIR/tmpfs readiness in every backend/worker/demo/test overlay. Preserve approved pre-auth RAM spooling; auth/CSRF/ownership/state/consent precede protected processing and MinIO writes.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** TP8,TP11,TP13,TP14; ADR0007/0008; approved review corrections; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-NFR-003; corresponding ACs: P2-AC-077. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-056/P2-AC-056, P2-FR-057/P2-AC-057, P2-FR-058/P2-AC-058, P2-FR-060/P2-AC-060, P2-FR-061/P2-AC-061, P2-FR-069/P2-AC-069, P2-FR-070/P2-AC-070, P2-NFR-001/P2-AC-075, P2-NFR-003/P2-AC-077, P2-NFR-008/P2-AC-082, P2-NFR-011/P2-AC-085, P2-NFR-012/P2-AC-086, P2-NFR-016/P2-AC-090, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 41, 47, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Unauthorized/oversize concurrent bodies cannot exceed configured per-request/aggregate/temp/concurrency/time limits, write disk plaintext, invoke decoders or write MinIO.
- [ ] Rejection, failure, cancellation and interruption safely clean temporary data; absent tmpfs/keys/journal fails private readiness.
- [ ] Real public object access and signature alone fail; current-guard fixture revokes an old signed application ticket.
- [ ] Do not expose a direct browser MinIO presigned URL or relax global small JSON limits.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** A/P/M/O actual ASGI spooling/resource-exhaustion/cleanup and real MinIO policy/current-guard tests. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 5. P2-005 — Owned Coach profile, demo eligibility and discovery

**What to build:** Let guests browse honest eligible Coach profiles and Coaches maintain owned professional information.

**Blocked by:** P2-002.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S01
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Add CoachOffering schema, controlled synthetic provenance/eligibility provisioning and current public projection; integrate real directory/detail/profile forms with existing navigation/auth/RTL. Later engagement tickets extend eligibility-loss closure to every then-supported state.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP2,TP3,TP11,TP12; ADR0001; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-001, P2-FR-002, P2-FR-003, P2-FR-004, P2-FR-071, P2-NFR-010; corresponding ACs: P2-AC-001, P2-AC-002, P2-AC-003, P2-AC-004, P2-AC-071, P2-AC-084. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-001/P2-AC-001, P2-FR-002/P2-AC-002, P2-FR-003/P2-AC-003, P2-FR-004/P2-AC-004, P2-FR-005/P2-AC-005, P2-FR-023/P2-AC-023, P2-FR-071/P2-AC-071, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-010/P2-AC-084, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 1, 2, 3, 4, 5, 6, 65, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Registration/profile edits never grant verified credentials/demo eligibility; controlled provisioning records explicit synthetic provenance.
- [ ] Inactive/revoked Coach disappears from list and direct detail; owned edits reject forged owner/role/eligibility and cross-Coach changes.
- [ ] Public projection has no phone/email/fabricated history/ratings; empty packages remain honest until P2-006.
- [ ] Existing authentication/restoration, responsive RTL and loading/empty/error/keyboard feedback work through real shared origin.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** A/P/B controlled provisioning/current visibility/ownership negatives, real persistence and existing auth/navigation regressions. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 6. P2-006 — Owned packages and public commercial terms

**What to build:** Let Coaches manage real training/nutrition packages and users inspect accurate available terms.

**Blocked by:** P2-005.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S01
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Add ServicePackage schema/API/owned forms/public projection with future-only deactivation, historical identity, exact toman/IRR conversion and package+offering review revisions. Keep ordinary implementation paths out of this draft.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP3,TP11,TP12; ADR0002; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-005, P2-FR-006, P2-FR-007, P2-FR-008, P2-FR-044; corresponding ACs: P2-AC-005, P2-AC-006, P2-AC-007, P2-AC-008, P2-AC-044. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-001/P2-AC-001, P2-FR-005/P2-AC-005, P2-FR-006/P2-AC-006, P2-FR-007/P2-AC-007, P2-FR-008/P2-AC-008, P2-FR-009/P2-AC-009, P2-FR-010/P2-AC-010, P2-FR-044/P2-AC-044, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-007/P2-AC-081, P2-NFR-010/P2-AC-084, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 1, 7, 8, 9, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Supported fields persist; wrong Coach/role/forged owner/unsupported service/malformed or fractional amounts fail.
- [ ] 100000toman becomes exactly1000000IRR without JS rounding or deductions; labels are explicit.
- [ ] Current availability/provenance govern public packages; used packages remain traceable and edits cannot erase future snapshot references.
- [ ] S01 integrated browser/API check covers profile/directory/packages, accessible validation and empty/error states.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/A/P/B exact money/bounds, ownership/availability/historical FK tests and real forms. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 7. P2-007 — Coach capacity and Engagement database invariants

**What to build:** Let a Coach manage one total capacity and establish enforced state/uniqueness foundations for requests.

**Blocked by:** P2-006.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S02
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Add Engagement base/state/immutable snapshot columns, restrictive FKs, partial open uniqueness and state-derived counter/association triggers; implement owned capacity API/UI and runtime counter-write restrictions. No public request until P2-008.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP3–TP5; ADR0005; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-030, P2-NFR-015; corresponding ACs: P2-AC-030, P2-AC-089. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-012/P2-AC-012, P2-FR-014/P2-AC-014, P2-FR-026/P2-AC-026, P2-FR-027/P2-AC-027, P2-FR-028/P2-AC-028, P2-FR-030/P2-AC-030, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-005/P2-AC-079, P2-NFR-010/P2-AC-084, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 31, 32, 33, 34, 35, 36, 67, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Capacity is shared across both services; accepted+active count one each and requested count zero.
- [ ] Concurrent SQL transitions cannot over/underflow or bypass one-open-triple uniqueness; unsafe writer/lock order is rejected.
- [ ] Owner-only versioned changes reject negative/stale/below-occupancy limits; effective-expiry materialization integrates in P2-009.
- [ ] Fresh/populated migration and restrictive-deletion tests preserve Phase1; no delivered/completed/Coach-payout operation.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** P/A/B real constraints/roles/triggers/connections and capacity form; complete expiry/response integration follows. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 8. P2-008 — Initial assessment, consent and request submission

**What to build:** Let an adult Athlete review one offer, explicitly share its initial assessment, submit and withdraw a request.

**Blocked by:** P2-003, P2-007.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S02
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Integrate memory-only pre-request draft, required service schemas/adult declaration/minimization and consent; atomically snapshot both package+offering terms with encrypted INITIAL/grant/request/receipt. Implement current-state REQUESTED expiry, withdrawal, essential deletion/withdrawal and eligibility-loss safeguards immediately.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP3–TP5,TP7,TP10–TP12; ADR0002/0004/0005/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-009, P2-FR-010, P2-FR-012, P2-FR-016, P2-FR-026, P2-FR-031, P2-FR-032, P2-FR-034, P2-FR-036, P2-FR-037, P2-FR-042, P2-NFR-007; corresponding ACs: P2-AC-009, P2-AC-010, P2-AC-012, P2-AC-016, P2-AC-026, P2-AC-031, P2-AC-032, P2-AC-034, P2-AC-036, P2-AC-037, P2-AC-042, P2-AC-081. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-005/P2-AC-005, P2-FR-008/P2-AC-008, P2-FR-009/P2-AC-009, P2-FR-010/P2-AC-010, P2-FR-011/P2-AC-011, P2-FR-012/P2-AC-012, P2-FR-013/P2-AC-013, P2-FR-016/P2-AC-016, P2-FR-017/P2-AC-017, P2-FR-023/P2-AC-023, P2-FR-024/P2-AC-024, P2-FR-025/P2-AC-025, P2-FR-026/P2-AC-026, P2-FR-028/P2-AC-028, P2-FR-031/P2-AC-031, P2-FR-032/P2-AC-032, P2-FR-033/P2-AC-033, P2-FR-034/P2-AC-034, P2-FR-036/P2-AC-036, P2-FR-037/P2-AC-037, P2-FR-040/P2-AC-040, P2-FR-042/P2-AC-042, P2-FR-070/P2-AC-070, P2-FR-072/P2-AC-072, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-003/P2-AC-077, P2-NFR-005/P2-AC-079, P2-NFR-007/P2-AC-081, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 23, 31, 34, 36, 37, 45, 65, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Both reviewed revisions must match; missing consent/fields, typed underage, fullcapacity or duplicateopen produces no partial request.
- [ ] Concurrent same triple yields at most one open; requested reserves zero and an expired incumbent cannot block a fresh request.
- [ ] Coach sees only necessary current consented initial content; preactivation reviewed content is fixed and no cross-engagement copy occurs.
- [ ] Withdrawal/essential deletion/ineligibility closes and revokes consistently; underage retains otherwise-active Phase1 account functions.
- [ ] Real request/review/status UI shows72h deadline, terms and safe errors; no sensitive section or fake payment.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/A/P/B both schemas, adult/consent/owner negatives, commercial revisions, concurrent requests and real Athlete→Coach initial summary. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 9. P2-009 — Coach response, invoice and exact expiry

**What to build:** Let the associated Coach accept/reject and both parties see truthful awaiting-payment or terminal results.

**Blocked by:** P2-008.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S02
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Add Invoice schema/frozen read projection; accept/reject/reason UI/API, accepted prepayment cancellation and effective72h/48h deadlines with worker/on-command materialization. Extend essential/eligibility closure to ACCEPTED with capacity release; no working checkout claim yet.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP3–TP5,TP7,TP9,TP11,TP12; ADR0002/0003/0005; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-011, P2-FR-013, P2-FR-014, P2-FR-015, P2-FR-017, P2-FR-018, P2-FR-020, P2-FR-025, P2-FR-027, P2-FR-028, P2-FR-043; corresponding ACs: P2-AC-011, P2-AC-013, P2-AC-014, P2-AC-015, P2-AC-017, P2-AC-018, P2-AC-020, P2-AC-025, P2-AC-027, P2-AC-028, P2-AC-043. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-011/P2-AC-011, P2-FR-013/P2-AC-013, P2-FR-014/P2-AC-014, P2-FR-015/P2-AC-015, P2-FR-017/P2-AC-017, P2-FR-018/P2-AC-018, P2-FR-020/P2-AC-020, P2-FR-023/P2-AC-023, P2-FR-024/P2-AC-024, P2-FR-025/P2-AC-025, P2-FR-027/P2-AC-027, P2-FR-028/P2-AC-028, P2-FR-029/P2-AC-029, P2-FR-043/P2-AC-043, P2-FR-044/P2-AC-044, P2-FR-072/P2-AC-072, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-006/P2-AC-080, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 11, 19, 20, 21, 22, 24, 25, 32, 33, 49, 50, 52, 65, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Valid acceptance creates one invoice and slot/48h deadline; exact/after response cutoff denies despite delayed worker.
- [ ] Cross-type finalslot contenders have one winner; capacity gates and reduction never oversubscribe.
- [ ] Reasoned rejection, withdrawal, cancellation and both expirations close Coach initial access and apply correct slot delta exactly once.
- [ ] S02 integration proves multiple coaches/types, renewal after matching closure, locked-time boundaries and frozen invoice price.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** A/P/B/O M1 current transitions, independent connections, before/at/after and lock-wait deadlines, replay/capacity and invoice assertions. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 10. P2-010 — Authoritative Mock receipts and immutable ledger

**What to build:** Provide independent verified Mock facts and conserved immutable accounting before public payment activation.

**Blocked by:** P2-009.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S03
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Create provider-owned separate-role/transaction MockTransaction plus attempt/event/posting/refund schemas and incremental FK/grant/functions. Implement stable provider keys and identity/invoice/amount/currency checks, four balanced transfer kinds and atomic on-closure obligation interface; no generic financial CRUD.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** TP3,TP5,TP6,TP11; ADR0003/0006; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-045, P2-FR-051, P2-FR-052; corresponding ACs: P2-AC-045, P2-AC-051, P2-AC-052. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-019/P2-AC-019, P2-FR-044/P2-AC-044, P2-FR-045/P2-AC-045, P2-FR-046/P2-AC-046, P2-FR-047/P2-AC-047, P2-FR-048/P2-AC-048, P2-FR-049/P2-AC-049, P2-FR-050/P2-AC-050, P2-FR-051/P2-AC-051, P2-FR-052/P2-AC-052, P2-FR-055/P2-AC-055, P2-FR-070/P2-AC-070, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-011/P2-AC-085, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 26, 54, 55, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Provider success survives app rollback; browser paid fields cannot create verified money.
- [ ] Duplicate event posts once; independent extra/incorrect-amount actual IRR charges remain distinct, cannot activate and retain full refund identity.
- [ ] Actual runtime/Admin INSERT/UPDATE/DELETE/TRUNCATE bypass fails outside narrow approved functions; fixed search_path and grants verified.
- [ ] For each charge capture=held+due+returned, all nonnegative; no Coach-release/commission/payout bucket exists.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/P/A/O independent provider/app commits, SQL grants/functions/immutability, receipt identity and financial invariants. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 11. P2-011 — Durable full refunds and provider reconciliation

**What to build:** Return confirmed Mock charges fully with truthful pending state independent of closed service.

**Blocked by:** P2-010.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S03
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Implement one full obligation per charge, stable refund key, provider query/refund worker, lease/fencing/retries and safe refund projection. Resolve response-loss/provider-success/app-rollback using original keys and confirmed receipts.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** TP5,TP6,TP9,TP11; ADR0003/0006; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-053, P2-FR-054; corresponding ACs: P2-AC-053, P2-AC-054. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-021/P2-AC-021, P2-FR-022/P2-AC-022, P2-FR-029/P2-AC-029, P2-FR-048/P2-AC-048, P2-FR-049/P2-AC-049, P2-FR-050/P2-AC-050, P2-FR-051/P2-AC-051, P2-FR-052/P2-AC-052, P2-FR-053/P2-AC-053, P2-FR-054/P2-AC-054, P2-FR-055/P2-AC-055, P2-FR-070/P2-AC-070, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-014/P2-AC-088, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 51, 53, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Unavailable/unknown refund stays pending across restart, never completed by assumption; closure/access/capacity remain terminal/released.
- [ ] Actual provider confirmation creates one exact refund posting; repeated/competing workers and lost responses cannot duplicate it.
- [ ] No partial refund, penalty, fee, Coach payout or discretionary Admin action; debt is never silently abandoned.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** P/O/A independent connections, unknown/late-success/failure/restart/fencing and exact ledger/status checks. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 12. P2-012 — Active closure, eligibility loss and essential withdrawal

**What to build:** Make every paid-service exit safe before any public checkout can activate cooperation.

**Blocked by:** P2-011.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S03
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Extend coordinator to ACTIVE cancellation, UNFULFILLED end, essential withdrawal/deletion and all participation-loss causes with journal/access/capacity/refund/audit effects. Integrate consequence/reason/history UI; active fixtures are isolated tests, not a fake delivery action.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP4–TP7,TP9–TP12; ADR0003/0004/0005/0006/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-021, P2-FR-022, P2-FR-023, P2-FR-024, P2-FR-029, P2-FR-040; corresponding ACs: P2-AC-021, P2-AC-022, P2-AC-023, P2-AC-024, P2-AC-029, P2-AC-040. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-001/P2-AC-001, P2-FR-005/P2-AC-005, P2-FR-016/P2-AC-016, P2-FR-018/P2-AC-018, P2-FR-019/P2-AC-019, P2-FR-020/P2-AC-020, P2-FR-021/P2-AC-021, P2-FR-022/P2-AC-022, P2-FR-023/P2-AC-023, P2-FR-024/P2-AC-024, P2-FR-025/P2-AC-025, P2-FR-029/P2-AC-029, P2-FR-031/P2-AC-031, P2-FR-040/P2-AC-040, P2-FR-041/P2-AC-041, P2-FR-042/P2-AC-042, P2-FR-048/P2-AC-048, P2-FR-049/P2-AC-049, P2-FR-052/P2-AC-052, P2-FR-053/P2-AC-053, P2-FR-054/P2-AC-054, P2-FR-060/P2-AC-060, P2-FR-063/P2-AC-063, P2-FR-070/P2-AC-070, P2-FR-072/P2-AC-072, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-001/P2-AC-075, P2-NFR-002/P2-AC-076, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-006/P2-AC-080, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 13, 14, 29, 37, 45, 49, 50, 51, 52, 56, 65, 66, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Each exit frees one occupied slot/revokes grants and creates full obligation without waiting for provider.
- [ ] Exact term end is unfulfilled, never successful; duration is snapshot days×24h from valid backend activation.
- [ ] Every loss trigger closes relevant requested/accepted/active rows; restored eligibility never reopens, package deactivation alone preserves contracts.
- [ ] Concurrent/repeated closure cannot duplicate money/slots; normal Phase1 accounts and authorized owner-retention rights remain.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/A/P/B/O all-state closure/consent/eligibility matrix, exact time, concurrent/retry and journal-failure checks. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 13. P2-013 — Real Mock checkout and guarded activation

**What to build:** Let the owning Athlete pay an invoice through Mock and see actual activation or pending/failure truth.

**Blocked by:** P2-012.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S03
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Implement attempt/outcome/verify/status API+UI through existing auth; backend queries independent provider, validates exact binding and activates only accepted eligible primary before48h. Core unknown/late/extra/refund safeguards are mandatory here; P2-014 expands verification/history, not delayed correctness.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP4–TP6,TP11,TP12; ADR0003/0005/0006; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-019, P2-FR-046, P2-FR-047, P2-NFR-009; corresponding ACs: P2-AC-019, P2-AC-046, P2-AC-047, P2-AC-083. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-011/P2-AC-011, P2-FR-019/P2-AC-019, P2-FR-027/P2-AC-027, P2-FR-035/P2-AC-035, P2-FR-043/P2-AC-043, P2-FR-044/P2-AC-044, P2-FR-045/P2-AC-045, P2-FR-046/P2-AC-046, P2-FR-047/P2-AC-047, P2-FR-048/P2-AC-048, P2-FR-049/P2-AC-049, P2-FR-050/P2-AC-050, P2-FR-071/P2-AC-071, P2-FR-072/P2-AC-072, P2-FR-074/P2-AC-074, P2-NFR-001/P2-AC-075, P2-NFR-002/P2-AC-076, P2-NFR-003/P2-AC-077, P2-NFR-004/P2-AC-078, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 3, 11, 25, 26, 27, 28, 29, 30, 33, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Optional sensitive data never blocks checkout; valid confirmation holds exact money and starts full duration.
- [ ] Forged identity/invoice/amount/currency/status, wrong account/role/session or CSRF cannot pay/activate.
- [ ] Unknown blocks another attempt across reload; definitive failure retry requires current eligibility/deadline.
- [ ] Before/exact/after48h and both cancel/pay orders preserve terminal permanence, full refund and capacity; no stale cross-tab/identity response restores old state.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/A/P/B/O real shared-origin checkout/pending/failure, authoritative negatives, clock/order and existing memory-only session/navigation regression. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 14. P2-014 — Late/extra charges, financial history and race proof

**What to build:** Make full financial history and reconciliation accurate under approved failure and race cases.

**Blocked by:** P2-013.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S03
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Expand synthetic fault fixtures and real history/pending UX over existing mandatory late/additional/mismatched charge safeguards; prove M4/M5 commit orders and provider/local interruption recovery.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP5,TP6,TP9,TP11,TP12,TP14; ADR0003/0006; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-048, P2-FR-049, P2-FR-050, P2-FR-055; corresponding ACs: P2-AC-048, P2-AC-049, P2-AC-050, P2-AC-055. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-020/P2-AC-020, P2-FR-021/P2-AC-021, P2-FR-022/P2-AC-022, P2-FR-024/P2-AC-024, P2-FR-025/P2-AC-025, P2-FR-029/P2-AC-029, P2-FR-045/P2-AC-045, P2-FR-046/P2-AC-046, P2-FR-047/P2-AC-047, P2-FR-048/P2-AC-048, P2-FR-049/P2-AC-049, P2-FR-050/P2-AC-050, P2-FR-051/P2-AC-051, P2-FR-052/P2-AC-052, P2-FR-053/P2-AC-053, P2-FR-054/P2-AC-054, P2-FR-055/P2-AC-055, P2-FR-072/P2-AC-072, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-005/P2-AC-079, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 27, 28, 37, 53, 54, 55, 66, 67, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Duplicate callback/query/retry has one effect; actual independent extra payment is recorded and fully refunded.
- [ ] Late payment never reopens or reclaims capacity; unknown outcome after service expiry still resolves accurately.
- [ ] Provider events/postings/refunds/invoice projection conserve exact history with durable pending truth after restart.
- [ ] S03 financial browser/API/DB integration and nonmedical audit evidence show no delivered/payout/repair toggle.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** A/P/B/O complete M4/M5 event/ledger/order/concurrency/fault scenarios and actual financial history. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 15. P2-015 — Secured read-only commercial and financial Admin

**What to build:** Give explicitly permitted Administrators safe read-only commercial, financial and audit visibility.

**Blocked by:** P2-010.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S03
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Add explicit view permissions/field/search/order/filter/lookup whitelists in existing secured Django Admin. Do not register medical models/private reasons/keys/grants; no write or discretionary state/refund actions.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP3,TP11; ADR0004/0006/0007; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-068, P2-FR-069, P2-FR-070; corresponding ACs: P2-AC-068, P2-AC-069, P2-AC-070. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-068/P2-AC-068, P2-FR-069/P2-AC-069, P2-FR-070/P2-AC-070, P2-FR-073/P2-AC-073, P2-NFR-001/P2-AC-075, P2-NFR-002/P2-AC-076, P2-NFR-014/P2-AC-088, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 62, 63, 64; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Actual password+MFA+permission reveals only intended projection; partialMFA/missingpermission/public token deny.
- [ ] Even superuser/general consent cannot read medical/private files/live links or infer hidden fields through filters/export.
- [ ] Runtime ledger remains immutable and Admin has no add/edit/delete/bulk/state/refund actions.
- [ ] Existing TOTP/recovery/session/account projections regress; P2-018 adds real file-version negatives.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** A/B/P/O actual secured Admin, hidden lookup/directURL/export and privileged negatives, immutable grants and sentinel redaction. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 16. P2-016 — Active drafts and version-scoped consent

**What to build:** Let Athlete edit active sections privately and deliberately share only current replacements.

**Blocked by:** P2-013.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S04
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Integrate encrypted initial/optional sensitive draft/edit/share and recipient/purpose/duration notice; draft save alone retains last shared. Fresh share switches version/grant/barrier atomically; implement optional-field deletion and sensitive withdrawal/re-sharing, using existing essential closure.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP5,TP7,TP10–TP12; ADR0004/0005/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-033, P2-FR-035, P2-FR-038, P2-FR-039, P2-FR-041; corresponding ACs: P2-AC-033, P2-AC-035, P2-AC-038, P2-AC-039, P2-AC-041. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-010/P2-AC-010, P2-FR-033/P2-AC-033, P2-FR-034/P2-AC-034, P2-FR-035/P2-AC-035, P2-FR-036/P2-AC-036, P2-FR-037/P2-AC-037, P2-FR-038/P2-AC-038, P2-FR-039/P2-AC-039, P2-FR-040/P2-AC-040, P2-FR-041/P2-AC-041, P2-FR-042/P2-AC-042, P2-FR-060/P2-AC-060, P2-FR-064/P2-AC-064, P2-FR-072/P2-AC-072, P2-FR-074/P2-AC-074, P2-NFR-001/P2-AC-075, P2-NFR-002/P2-AC-076, P2-NFR-005/P2-AC-079, P2-NFR-007/P2-AC-081, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 15, 16, 17, 30, 38, 39, 44, 45, 46, 47, 48, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Coach never sees drafts/unconsented/superseded content; preactivation initial stays fixed and commercial terms never change.
- [ ] Sensitive withdrawal keeps service/money/capacity; essential withdrawal warns then closes/full obligation.
- [ ] Underage declaration is handled before adult-only rejection; optional sensitive omission never blocks continuation.
- [ ] Current owner/state/revision/session/journal checks apply to every operation; no cross-engagement transfer or immutable medical archive.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/A/P/B draft/share/consent/version/edit races, fielddelete/withdraw/re-share and associated Coach real panel. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 17. P2-017 — Validated encrypted uploads and owner file controls

**What to build:** Let the active owner upload, privately read and delete valid optional attachments on real MinIO.

**Blocked by:** P2-004, P2-016.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S04
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Create Attachment/fencing/quota schema and owner UI/API; reserve declared bytes, validate actual JPEG/PNG/PDF in bounded RAM, strip EXIF/safely handle PDF, resize to processed bytes before PUT, encrypt and recheck publication. Add owner signed application read/delete/status and durable physical cleanup.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP5,TP7–TP10,TP12,TP13; ADR0007/0008; review corrections; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-056, P2-FR-057, P2-FR-058, P2-FR-059, P2-FR-061, P2-FR-062; corresponding ACs: P2-AC-056, P2-AC-057, P2-AC-058, P2-AC-059, P2-AC-061, P2-AC-062. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-041/P2-AC-041, P2-FR-056/P2-AC-056, P2-FR-057/P2-AC-057, P2-FR-058/P2-AC-058, P2-FR-059/P2-AC-059, P2-FR-060/P2-AC-060, P2-FR-061/P2-AC-061, P2-FR-062/P2-AC-062, P2-FR-064/P2-AC-064, P2-FR-065/P2-AC-065, P2-FR-070/P2-AC-070, P2-FR-072/P2-AC-072, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-003/P2-AC-077, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-007/P2-AC-081, P2-NFR-008/P2-AC-082, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-NFR-012/P2-AC-086, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094. **Approved user stories:** 40, 41, 42, 46, 48, 58, 59, 67, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Exact10MiB/10files/50MiB—including49+1MiB and ten5MiB—works; concurrent lastbudgets and spoofed/forbidden input cannot overflow.
- [ ] Output growth acquires extra budget before any object write; uncertain PUT retains quota/obligation until writer settled/quiesced and absence verified.
- [ ] Unauthorized bounded tmpfs bodies trigger no processing/storage/disk plaintext and all interruption temp cleanup is safe.
- [ ] Owner delete revokes old link immediately, keeps service active and reports pending until all controlled versions physically absent; safe PDF/no-store headers apply.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** U/A/P/M/B/O actual decoder/EXIF/PDF fixtures, ASGI resource negatives, quotas/outputgrowth/PUTuncertainty/failures and physical absence. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 18. P2-018 — Coach current-file access and revocation

**What to build:** Let associated Coach read only files in current explicitly shared active content and stop old access immediately.

**Blocked by:** P2-017.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S04
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Bind shared attachment IDs to consent/revision and application ticket actor/session/epochs; reauthorize before read and bounded chunks. Integrate replacement, withdrawal, delete, closure and eligibility revocation with stale-response/Blob cleanup and safe access audit.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP5,TP7,TP8,TP10–TP12; ADR0004/0007/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-060; corresponding ACs: P2-AC-060. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-023/P2-AC-023, P2-FR-038/P2-AC-038, P2-FR-039/P2-AC-039, P2-FR-056/P2-AC-056, P2-FR-057/P2-AC-057, P2-FR-059/P2-AC-059, P2-FR-060/P2-AC-060, P2-FR-062/P2-AC-062, P2-FR-063/P2-AC-063, P2-FR-064/P2-AC-064, P2-FR-069/P2-AC-069, P2-FR-070/P2-AC-070, P2-FR-072/P2-AC-072, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-001/P2-AC-075, P2-NFR-002/P2-AC-076, P2-NFR-003/P2-AC-077, P2-NFR-005/P2-AC-079, P2-NFR-010/P2-AC-084, P2-NFR-012/P2-AC-086, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 17, 39, 40, 42, 43, 44, 46, 47, 48, 63, 67, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Before TTL expires, revoked/superseded/closed/deleted/ineligible old tickets and new reads deny; direct MinIO URL or signature alone never authorizes.
- [ ] Coach cannot see private draft/other engagement/otherCoach/closed owner-retained files or private count oracles; Admin gets no bypass.
- [ ] Fresh consent cannot resurrect old deleted/superseded files; optional delete and consent withdrawal have distinct effects.
- [ ] Actual Athlete→Coach browser/MinIO sharing-revoke tests and already-transmitted/downloaded-copy limitation are documented; S04 integration closes.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** A/P/M/B/O full role/state/consent/version matrix, old tickets, chunk/replacement/uploadshare/delete races and actual Admin negatives. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 19. P2-019 — Thirty-day retention and all-version purge

**What to build:** Show owner retention/deletion truth and enforce cutoffs regardless of physical-cleanup timing.

**Blocked by:** P2-018.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S05
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Implement retained-content/status UI, exact30day predicates/sweeps and all-section explicit purge. Erase controlled drafts/shared/reasons/digests/staged/superseded/derivative/file versions, retaining required nonmedical history/journal; never claim completion with uncertain writers.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP7–TP10,TP12; ADR0004/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-063, P2-FR-064, P2-FR-065; corresponding ACs: P2-AC-063, P2-AC-064, P2-AC-065. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-041/P2-AC-041, P2-FR-061/P2-AC-061, P2-FR-062/P2-AC-062, P2-FR-063/P2-AC-063, P2-FR-064/P2-AC-064, P2-FR-065/P2-AC-065, P2-FR-070/P2-AC-070, P2-FR-072/P2-AC-072, P2-FR-074/P2-AC-074, P2-NFR-002/P2-AC-076, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-006/P2-AC-080, P2-NFR-009/P2-AC-083, P2-NFR-010/P2-AC-084, P2-NFR-014/P2-AC-088, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 57, 58, 59, 67; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Owner can read/delete before30days under normal auth; exact/after cutoff denies even with delayed worker; Coach denied from closure.
- [ ] Storage failure/restart keeps denial and durable pending cleanup/quota; successful verified absence completes once without touching another scope.
- [ ] Optional deletion, essential withdrawal and share withdrawal retain distinct approved service/financial effects and no hidden medical archive.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** A/P/M/B/O exact retention, all-version purge, failedcleanup/restart/writer fencing and history/owner/Coach/Admin negatives. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 20. P2-020 — Orphan repair and operational consistency visibility

**What to build:** Make unfinished work and storage/business anomalies observable and recoverable safely.

**Blocked by:** P2-019.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S05
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Complete owned-namespace orphan inventory/cleanup with writer fencing, read-only consistency/readiness/worker health and safe --once demo commands; exercise all handlers under concurrent leases/restart, not arbitrary ledger/counter rewrite.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP5,TP6,TP8–TP11,TP13; ADR0005/0006/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-NFR-014; corresponding ACs: P2-AC-088. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-055/P2-AC-055, P2-FR-061/P2-AC-061, P2-FR-065/P2-AC-065, P2-FR-066/P2-AC-066, P2-FR-067/P2-AC-067, P2-FR-070/P2-AC-070, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-014/P2-AC-088, P2-NFR-016/P2-AC-090, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] PUT success/local rollback remains repairable; cleanup never deletes live/unrelated namespace or releases uncertain-write quota.
- [ ] Health shows overdue/refund/delete/journal state without medical values; blocked work remains durable/resumable.
- [ ] Competing workers/process interruption converge through stable keys; no duplicate effects or false success.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** P/M/O/A worker/lease/fencing/interruptions, actual prefix safety, read-only anomaly and safe observability checks. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 21. P2-021 — Encrypted coordinated backups and seven-day age-out

**What to build:** Create verified coordinated backups and age out only copies covered by deleted assessment policy.

**Blocked by:** P2-020.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S05
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Implement guarded quiesced PostgreSQL/MinIO cut, authenticated encrypted archives/manifests, independent current journal/provider continuity and key/recovery inventory. External bounded host age-out works when app is stopped; excluded Phase1/Git/report copies untouched.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** TP7,TP10,TP13,TP14; ADR0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-066; corresponding ACs: P2-AC-066. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-066/P2-AC-066, P2-FR-067/P2-AC-067, P2-NFR-006/P2-AC-080, P2-NFR-008/P2-AC-082, P2-NFR-013/P2-AC-087, P2-NFR-016/P2-AC-090, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094. **Approved user stories:** 60; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Actual backup has consistent DB/object manifest and protected content without plaintext temp/secret leakage; bad target/key/hash refuses.
- [ ] Applicable deleted-data backups age out by effective deletion+7days, including app outage; verify physical archive absence, not inventory removal.
- [ ] Current journal/provider records are outside rollback/medical age-out; unrelated source/Git/Phase1 academic fixtures remain unchanged.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** P/M/O/D actual backup/quiescence/encryption, before/at/after7d, appdown/failure and excluded artifacts. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 22. P2-022 — Restore current privacy and financial truth before readiness

**What to build:** Restore older isolated data without resurrecting deleted/revoked content or rewinding provider truth.

**Blocked by:** P2-014, P2-021.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S05
**Execution classification:** autonomous technical prerequisite after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Restore to new target only with current external head/keys, matching DB/MinIO cut, all barrier/tombstone replay and effective cutoff/counter/quota checks before ingress. Reconcile current Mock observations; missing records/newercharge contract context stays in maintenance.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. No standalone product UI is required for this infrastructure seam; verify the actual operation and integrate it in dependent vertical tickets.

**Sources:** TP5,TP6,TP9,TP10,TP13,TP14; ADR0003/0006/0008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-067, P2-NFR-013; corresponding ACs: P2-AC-067, P2-AC-087. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-055/P2-AC-055, P2-FR-067/P2-AC-067, P2-NFR-004/P2-AC-078, P2-NFR-005/P2-AC-079, P2-NFR-006/P2-AC-080, P2-NFR-008/P2-AC-082, P2-NFR-012/P2-AC-086, P2-NFR-013/P2-AC-087, P2-NFR-014/P2-AC-088, P2-NFR-016/P2-AC-090, P2-DEL-001/P2-AC-091, P2-DEL-002/P2-AC-092, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095. **Approved user stories:** 61, 64, 68; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Actual old DB/MinIO laterdeleted/revoked content and old links deny before service is available; physical cleanup is verified or truthfully pending.
- [ ] Missing/corrupt/stale head/key fails closed; old bundled journal alone is insufficient.
- [ ] Later actual provider charge/refund reconciles once; missing newer invoice/context prevents service rather than inventing contracts/discretionary refund.
- [ ] S05 actual restore evidence preserves excluded Phase1/Git/report fixtures and records limitations.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** P/M/A/O actual older restore + later delete/revoke/payment and bad continuity/provider cases with before-ready denial. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 23. P2-023 — Cumulative integrated acceptance and Phase1 regressions

**What to build:** Verify all98 acceptance sets and cumulative Phase1 functionality on the integrated candidate.

**Blocked by:** P2-015, P2-022.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** S06
**Execution classification:** autonomous cumulative verification after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Execute source-bound J1–J6 real browser/API/PG/Redis/MinIO/operations, concurrency/financial/privacy failures, fresh/populated migrations/build/typecheck and all applicable Phase1 regressions. Earlier tickets already carry security/test/review; this is cumulative proof, not deferred implementation.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP14–TP16; all98AC/allQ/allADRs; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-FR-072, P2-FR-073, P2-FR-074, P2-NFR-001, P2-NFR-002, P2-DEL-001, P2-DEL-004; corresponding ACs: P2-AC-072, P2-AC-073, P2-AC-074, P2-AC-075, P2-AC-076, P2-AC-091, P2-AC-094. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-FR-069/P2-AC-069, P2-FR-071/P2-AC-071, P2-FR-072/P2-AC-072, P2-FR-073/P2-AC-073, P2-FR-074/P2-AC-074, P2-NFR-001/P2-AC-075, P2-NFR-002/P2-AC-076, P2-NFR-012/P2-AC-086, P2-NFR-014/P2-AC-088, P2-NFR-015/P2-AC-089, P2-DEL-001/P2-AC-091, P2-DEL-003/P2-AC-093, P2-DEL-004/P2-AC-094, P2-DEL-005/P2-AC-095, P2-DEL-007/P2-AC-097. **Approved user stories:** 14, 63, 68, 69; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Each set has actual attributable cases/outcomes or honest Failed/Blocked/Skipped/NotVerified; planned/title/historical unrelated checks cannot pass it.
- [ ] Current phone/session/profile/navigation/Admin/CSRF/demo production refusal regressions retain baseline guarantees.
- [ ] Required independent reviews/findings corrected with affected reruns; no open Critical/High or required failure hidden.
- [ ] Source/environment/command/output evidence is safe; serialize heavy verification and never touch live data to make tests pass.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** Full U/A/P/M/B/O/D formal gate, existing test-target guards and actual independent review/corrections. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 24. P2-024 — Cumulative SRS, actual schema and reproduced demo

**What to build:** Provide source-matched current documentation, reproducible professor demonstration and real screenshots.

**Blocked by:** P2-023.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** medium
**Vertical slice:** S06
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Reconcile incremental SRS/API/OpenAPI/architecture/actual migrated catalog/ERD; reproduce isolated synthetic demo and capture genuine secret-free current application states. Preserve all historical Phase1 records and qualifications.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP3,TP11–TP16; P2-DEL001–005; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-DEL-002, P2-DEL-003, P2-DEL-005; corresponding ACs: P2-AC-092, P2-AC-093, P2-AC-095. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-NFR-011/P2-AC-085, P2-NFR-015/P2-AC-089, P2-NFR-016/P2-AC-090, P2-DEL-002/P2-AC-092, P2-DEL-003/P2-AC-093, P2-DEL-005/P2-AC-095, P2-DEL-006/P2-AC-096, P2-DEL-007/P2-AC-097. **Approved user stories:** 69, 70, 71; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Docs match actual operations/errors/permissions/tables/migrations/commands; proposed inventory reconciles to actual schema, no academic table padding.
- [ ] Fresh isolated demo runs without hidden private files/real provider/medical data; actual outcomes recorded.
- [ ] Screenshots are real source-matched app states, not fabricated mockups; EXT01/02 remain owner qualifications without invented professor/date/count.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** D/P/A/B/M/O actual catalog/docs/generatedAPI consistency, fresh demo and screenshot privacy/source checks. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 25. P2-025 — Offline Persian RTL report and print artifact

**What to build:** Generate a self-contained professional Persian RTL report and required print-ready PDF from real evidence.

**Blocked by:** P2-024.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** medium
**Vertical slice:** S06
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Embed actual screenshots/diagrams/assets/fonts/results and source identity; verify offline navigation/responsive/mixed RTL-LTR/print. Prepare exact identified HTML/PDF pair for human review, retaining previous pairs as history.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP16; P2-DEL006; PROJECT_RULES human/report gates; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-DEL-006; corresponding ACs: P2-AC-096. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-DEL-006/P2-AC-096, P2-DEL-007/P2-AC-097. **Approved user stories:** 71; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Network/app unavailable does not break essential report assets/content/navigation.
- [ ] Required print/PDF is readable without table/diagram/pagination overflow; actual inspections recorded.
- [ ] Only real executed evidence/screenshots appear; no invented pass/professor approval/secret medical data.
- [ ] Owner review is not self-issued; missing required review keeps delivery open.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** D/B/O offline/render/print/PDF/source-artifact checks; only affected reruns for formatting changes. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 26. P2-026 — Owner review of the exact academic artifact pair

**What to build:** Obtain and record required owner review of the exact generated academic artifact pair.

**Blocked by:** P2-025.

**Proposed Status:** ready-for-human
**Category:** enhancement
**Priority:** medium
**Vertical slice:** S06
**Execution classification:** human-interaction gate; agent preparation/corrections only within existing authority
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Present concrete HTML/PDF hashes and remaining manual checks; record real owner approval/rejection/corrections. Agent resolves ordinary authorized corrections with affected render checks and re-review of changed pair.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP16; P2-DEL006/007; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: contributes to cross-cutting acceptance listed in coverage; corresponding ACs: see contributing-owner rows in coverage. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-DEL-006/P2-AC-096, P2-DEL-007/P2-AC-097. **Approved user stories:** 71, 72; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Actual owner judgment identifies exact artifact/source pair; no invented approval date/result.
- [ ] Required corrections and re-review are recorded, preserving earlier pair history.
- [ ] Human report review, technical tests, professor acceptance and Git authorization remain separate.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** D/manual human judgment and affected correction/render checks; never auto-pass. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 27. P2-027 — Acceptance reconciliation and checkpoint preparation

**What to build:** Prepare a truthful release-candidate dossier and concrete v0.2.0 checkpoint request without Git mutation.

**Blocked by:** P2-026.

**Proposed Status:** ready-for-agent
**Category:** enhancement
**Priority:** medium
**Vertical slice:** S06
**Execution classification:** autonomous integrated capability/delivery after authorization
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Reconcile98AC/72stories/17Q/eightobligations to implementation/tests/review/demo/report approval; prepare safe source/artifact manifest, recovery preflight and exact proposed Git operations for separate approval.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP14–TP16; P2-DEL007/008; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-DEL-007; corresponding ACs: P2-AC-097. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-DEL-007/P2-AC-097, P2-DEL-008/P2-AC-098. **Approved user stories:** 72; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] No required failure/openHigh/missing evidence hidden; incomplete gate stays incomplete with EXT01/02 qualifications.
- [ ] Manifest identifies actual reviewed source/artifact applicability and concrete requested refs/operations.
- [ ] No commit/tag/push/deploy here; DEL008 stays incomplete until P2-028 actual authorized checkpoint verification.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** D/O read-only evidence/manifest/source/recovery-plan audit; no unrelated reruns without changed risk. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

### 28. P2-028 — Separate Git authorization and verified v0.2.0 checkpoint

**What to build:** Record separate owner Git authorization and verify only checkpoint operations actually covered.

**Blocked by:** P2-027.

**Proposed Status:** ready-for-human
**Category:** enhancement
**Priority:** medium
**Vertical slice:** S06
**Execution classification:** human-interaction gate; agent preparation/corrections only within existing authority
**Implementation status:** not-started
**Currently eligible:** No; breakdown publication and consolidated implementation authorization pending, and predecessor outcomes not delivered.

**Scope and integration:** Owner reviews concrete candidate/operations from P2-027. Only explicit covering authorization permits agent commit/annotated tag/checkpoint/recovery checks; push/publication/deployment excluded absent separate grant.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP16; P2-DEL008; PROJECT_RULES Git boundary; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-DEL-008; corresponding ACs: P2-AC-098. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-DEL-008/P2-AC-098. **Approved user stories:** 72; original text and final verifier in coverage.

**Acceptance criteria:**

- [ ] Without real Git grant no mutation executes and stable release criterion remains unverified.
- [ ] Authorized checkpoint preserves history/tags/user work and exact verified candidate; actual object/peeledSHA/manifest/recovery identities checked.
- [ ] No fabricated SHA/release/professor acceptance; failed check keeps closure incomplete and records next safe action.
- [ ] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** O/D actual authorized Git/ref/source/artifact/recovery verification only after human approval. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. None exists yet. P2-026 additionally needs actual owner artifact judgment; P2-028 additionally needs separate covering Git authority and real object/checkpoint verification. No other routine ticket needs inter-ticket owner approval.

## Publication checklist after step4 approval

Preserve proposal history and publish individually, never execute. Each published file must retain What to build/Blocked by/Status/unchecked criteria, ID/category/priority/slice/classification/implementation status/scope/exclusions/source references/contributing ACs and stories/verification/evidence/comments. Use minimal direct blockers, not numeric order as a hidden edge. Local documentation references are stable source pointers; implementation file paths/code snippets are intentionally not prescribed.

Owner feedback requested on granularity, genuine blocking edges and any merge/split. This request follows actual skill/tracker instructions; it does not reopen approved product or technical decisions.


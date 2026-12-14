# P2-028: Separate Git authorization and verified v0.2.0 checkpoint

**Latest owner authority2026-12-14:** Local release commits on phase-2, annotatedv0.2.0, sourcebundle and actual isolated recovery authorized subject to allmandatorychecks. No force/overwritingtags/merge/push/deploy/Phase3. [Authority](../../../docs/verification/p2-028/owner-authorization.json).

**Current storage authority: owner approved2026-12-02:** [ADR0010](../../../docs/adr/0010-proposed-silo-academic-storage.md) selects PGSTY SILO RELEASE.2026-11-12T00-00-00Z-distroless at the exact published multi-platform manifest digest sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. SILO is a MinIO-derived S3-compatible fork, NOT official MinIO. Academic qualification EXT-03 requires professor confirmation, not yet obtained. Keep minio==7.2.20, CP2-01v0.2.1/current authorization/encryption/30-day retention/effective-deletion-derived7-day expiry and all acceptance IDs/outcomes. Earlier evaluation-only/adoption-pending statements retain their historical scope and no longer block implementation. P2-024 must prove clean pinned installation or verified license-compliant offline installation before final delivery; no fresh pull/signature/attestation verification is inferred.

**What to build:** Record separate owner Git authorization and verify only checkpoint operations actually covered.

**ID:** P2-028
**Publication:** owner-approved breakdown, published locally2026-11-26.
**Execution authorization:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority.
**Implementation evidence:** Complete2026-12-14 after actual authorized commit/annotatedtag/sourcebundle/isolatedrecovery. [Final acceptance](../../../docs/releases/phase-2-v0.2.0-acceptance.json), [recovery](../../../docs/verification/p2-028/first-recovery.json). Documentary closure follows without moving release tag.
**Verification evidence:** Exact source/tag/whole-tree6018file recovery and approvedartifacts passed; AC098 passed. Final external bundle additionally includes documentary branch tip and has a separate companion receipt. No fresh runtime or professor approval claimed.

**CP2-01 v0.2 contract:** approved in principle with owner conditions; synchronized for final review, not implementation. [Exact conditions](../../../docs/specifications/phase-2-amendment-01-academic-simplification.md), [ADR0009](../../../docs/adr/0009-cp2-01-academic-operational-boundaries.md). Every new file request reauthorizes; already-authorized response may finish. Restore application+ALL-Mock checkpoint together, discard later synthetic activity; CURRENT privacy manifest must have verified integrity/environment/checkpoint and established current deletion/consent-revocation state, otherwise private access stays disabled.30day retention/7day expiry remain.

## Authority and common completion requirements

[Approved source entry](../breakdown-proposal.md#28-p2-028--separate-git-authorization-and-verified-v020-checkpoint); [published index and dependency graph](../README.md); [complete ownership map](../coverage.md); [durable progress](../../../docs/implementation/phase-2-progress.md). Root README is the sole current-status authority. AI-generated ticket text was approved by the owner as part of the complete breakdown; no uninvoked triage skill is claimed.


Read [approved specification](../../../docs/specifications/phase-2-specification.md), [acceptance contract](../../../docs/specifications/phase-2-acceptance-checklist.md), [technical plan TP1–TP17](../../../docs/specifications/phase-2-technical-plan.md), [physical design](../../../docs/database/phase-2-proposed-schema.md), [API contract](../../../docs/api/phase-2-proposed-contract.md), [requirements reconciliation](../../../docs/requirements/phase-2-reconciliation.md), [glossary](../../../GLOSSARY.md), [workflow](../../../docs/agents/development-workflow.md) and [coverage ownership](../coverage.md). Source IDs/ACs below are contributions, not passed criteria. Coverage supplies exact original source/decision tags and primary/final verification ownership.

Approved ADR sources: [0001](../../../docs/adr/0001-engagement-commercial-boundary.md), [0002](../../../docs/adr/0002-request-commercial-terms-snapshot.md), [0003](../../../docs/adr/0003-closed-engagement-financial-obligations.md), [0004](../../../docs/adr/0004-assessment-access-and-deletion-boundary.md), [0005](../../../docs/adr/0005-phase-2-transaction-gate.md), [0006](../../../docs/adr/0006-mock-provider-and-transfer-ledger.md), [0007](../../../docs/adr/0007-private-file-access-gateway.md), [0008](../../../docs/adr/0008-privacy-journal-and-encrypted-assessments.md). Preserve the delivered Phase1 contract/amendments linked by root README and its retrospective, rather than treating old email/demo wording as current policy.

Initial publication metadata: Category enhancement; original implementation not-started and no completed ticket. Current status/evidence fields above and below govern; no CP2-01 acceptance has passed. Canonical triage is ready-for-agent except human judgment P2-026/P2-028 ready-for-human. Triage is not execution permission and does not waive predecessors. Technical foundations are genuinely verifiable prerequisites; feature tickets integrate applicable schema/service/API/UI/tests. No speculative wide refactor is identified; preserve existing auth rather than preemptively redesign it.

For every applicable ticket:
- Backend current session/role/ownership/state/eligibility/deadline/consent/content version/deletion guards, CSRF and IDOR negatives ship with the capability, not as final hardening.
- Use existing RTL design/auth/navigation; real backend data, loading/empty/error/validation/denial/pending states, safe generation/cross-tab/async/Blob cleanup. No token persistence or fabricated future functionality.
- Define meaningful red/green behavior checks at approved seams, implement a narrow complete path, run affected regression/build/type checks, independent Standards+Spec review, fix confirmed in-scope findings, rerun affected checks. Real PG/Redis where applicable, real MinIO and real shared-origin browser/operational proof cannot be replaced by mocks.
- Record source/environment/command/date/outcome/output, failures/skips/limits and safe screenshots where relevant; update ticket and durable progress only after actual completion. Never sum overlapping suites into false acceptance.
- Incrementally update affected SRS/API/actual schema/migration/ERD/architecture/demo/report contributions and evidence; future delivery tickets consolidate rather than invent them at the end.
- CP2-01 v0.2.1 is finally approved and eligible implementation is resumed under the consolidated authorization. Separate release/Git boundaries remain. Do not modify installed skills, run destructive live operations or weaken approved boundaries. Escalate only material unapproved product/architecture/security changes, destructive operations or genuine external blockers. Routine implementation/test/review corrections are autonomous once authorized.

## Confirmed upload clarification

The owner explicitly confirmed2026-11-26 that previous “authentication before unauthorized upload spooling” wording **does not change TP8/TP13**. Strictly bounded pre-Django-auth request-body spooling in tmpfs is permitted; strict per-request/aggregate resources, concurrency and timeouts are required. Existing authentication, applicable CSRF, ownership, engagement state and consent must precede protected processing/MinIO writes. Reject/failure/interruption cleanup and unauthorized/resource-exhaustion regressions belong to P2-004/P2-017. No unresolved boundary decision remains.


## Ticket-specific scope, dependencies and acceptance

**Blocked by:** P2-027.

**Status:** ready-for-human
**Category:** enhancement
**Priority:** medium
**Vertical slice:** S06
**Execution classification:** human-interaction gate; agent preparation/corrections only within existing authority
**Implementation status:** complete
**Dependency eligibility:** Actual predecessor outcomes remain required under resumed implementation authority. Storage-dependent work additionally requires separate storage qualification/adoption; triage is not proof of prerequisite completion.

**Scope and integration:** Owner reviews concrete candidate/operations from P2-027. Only explicit covering authorization permits agent commit/annotated tag/checkpoint/recovery checks; push/publication/deployment excluded absent separate grant.

**Exclusions:** No unrelated redesign or deferred program delivery/revisions/Coach release/settlement/commission/chat/rating/credential review/maps/in-person/cart/subscription/real payments. All approved Phase1 guarantees remain. Frontend/API and data changes are limited to this capability; no fake placeholder action.

**Sources:** TP16; P2-DEL008; PROJECT_RULES Git boundary; approved specification/AC M1–M10 and J1–J6 as linked above. Primary requirement ownership: P2-DEL-008; corresponding ACs: P2-AC-098. Relevant approved Q/ADR provenance and complete contributing scenarios are in coverage; source clauses remain binding in full.

**Contributing requirement/AC references:** P2-DEL-008/P2-AC-098. **Approved user stories:** 72; original text and final verifier in coverage.

**Acceptance criteria:**

- [x] Without real Git grant no mutation executes and stable release criterion remains unverified.
- [x] Authorized checkpoint preserves history/tags/user work and exact verified candidate; actual object/peeledSHA/manifest/recovery identities checked.
- [x] No fabricated SHA/release/professor acceptance; failed check keeps closure incomplete and records next safe action.
- [x] Applicable current-actor/ownership/state/consent/deadline negatives, truthful failure/retry and shared completion/documentation contract above are satisfied with actual evidence.

**Verification:** O/D actual authorized Git/ref/source/artifact/recovery verification only after human approval. Categories and original observable cases remain in the acceptance contract. Targeted during development; full cumulative verification is P2-023.

**Completion evidence:** actual implemented behavior; executed applicable tests and outcomes; independent review and corrected findings/affected reruns; incremental documentation; updated durable progress/next frontier. Actual owner authority and successful checkpoint/recovery are linked above.026approval and028release checks are complete; professor acceptance remains separate. No other routine ticket needs inter-ticket owner approval.

## Comments

- 2026-11-26: the owner formally approved all28 IDs/sizes/boundaries/direct dependencies/classifications/milestones and authorized individual local publication only. No merging/splitting, implementation, Git mutation or external issue creation authorized. This ticket remains not-started with no executed verification.

- 2026-11-26 CP2-01 v0.2: updated documentation under owner conditional in-principle approval. Final review and implementation resumption pending; no execution/acceptance/completion claimed. Unchanged ticket ID, filename, direct predecessors and execution classification; storage qualification approval is an additional explicit external condition within P2-004, not a new ticket or a completed human gate.

- 2026-11-26 final CP2-01 approval/resumption: C01-C07 and both C07 corrections approved; eligible implementation resumed. Existing historical comments remain scoped to their date/state. Storage qualification/adoption and mandatory026/028 gates remain separate.

- 2026-12-02: owner approved exact SILO adoption/manifest identity, retained MinIO SDK and authorized autonomous implementation through025. EXT-03 professor confirmation and clean-install/offline final delivery evidence remain explicit. No completed acceptance is inferred.

- 2026-12-14: Owner local release grant executed; releasecommit d80f2214d9d8f1db62e3fb04800af34c55ea1f7d, annotatedtagobject 22b640721ae7234e2f1e5a8dd2e292693045068f. Sourcebundle actuallyrestored;6018files,fullGitobjectcheck and frozenartifactsverified.028/AC098complete,28tickets/98sets; documentarycloseoutdoesnotretagpayload. No merge/push/deploy/Phase3; academicqualificationsremain.

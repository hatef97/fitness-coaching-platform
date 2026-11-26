# Phase 2 independent technical-plan review

Date2026-11-25. **Documentation/source review only**; no application implementation, migrations, runtime changes, dependency installation, acceptance tests, Git mutations or deployment. Proposed [plan](../specifications/phase-2-technical-plan.md), [schema/ERD](../database/phase-2-proposed-schema.md), [API](../api/phase-2-proposed-contract.md), [98-set map](phase-2-technical-coverage.md) and ADR0005–0008 remain subject to owner technical-plan approval.

## Baseline and method

Actual branch phase-2, HEAD319f718de53822ef48b11b6d94992b13d92e08b3; stable v0.1.3 commit ae1e38f4ba46230f8f7dccc39582d675681db106. Commit-range git diff319f718...HEAD/log is empty because the phase documents are uncommitted/untracked; therefore an empty commit diff cannot constitute the requested review. Following the installed code-review skill and the project workflow's explicit untracked-file review rule, reviewers inspected complete named working-tree documents and relevant actual Phase1 code against the approved specification/acceptance and standards. No ticket was invented as a review source.

Two native Codex subagents started with fresh context in parallel: p2_technical_spec_review (Spec) and p2_technical_security_review (Standards/engineering/security). A third fresh context p2_technical_correction_recheck independently checked substantial security corrections. The parent made all documentation edits; reviewers were read-only, did not spawn agents or run runtime tests. Domain-modeling and codebase-design instructions were applied; no technical-planning skill or unavailable invocation tool is claimed.

## Standards / engineering and security axis

**One confirmed High design finding, corrected.** Initial TP8 treated raw PUT as avoiding pre-auth buffering. Existing backend is Django ASGI/Uvicorn; Django reads/spools the body before middleware/auth and may roll to a temporary file. A method change and processing-only tmpfs did not ensure medical plaintext stayed off writable disk. Review cited actual config.asgi/backend Docker entry point and [official ASGI source](https://raw.githubusercontent.com/django/django/stable/5.2.x/django/core/handlers/asgi.py).

Correction: TP8/TP13 now require an outer ASGI header/cumulative receive bound, limited upload admission, bounded TMPDIR/tmpfs in every backend/worker/demo/test overlay, readiness refusal if absent, no global JSON-limit relaxation and existing auth/CSRF before decoding or MinIO publication. Real unauthorized-large-body/spool-rollover/no-persistent-plaintext checks are required later. Fresh independent recheck explicitly marked this design correction resolved.

Reviewer confirmed existing public session→gate→User order is compatible with inspected Phase1 public mutators. No additional documented Standards breach or Fowler heuristic was confirmed. This is not a proof of runtime lock/security behavior.

## Spec compliance axis

**Two confirmed Medium findings, corrected.**
1. Initial fixed10MiB reservation rejected a valid1MiB file with49MiB retained and could not reach permitted exact count/aggregate boundaries (AC057). Reserve declared bounded size, verify exact raw input, reconcile processed bytes atomically; schema/API/plan now match.
2. package_revision alone did not cover independently editable CoachOffering.collaboration_conditions in the request review/snapshot (FR009/AC009). Public review and submit now include offering_revision too; resolve and check both under gate, return OFFER_CHANGED for renewed explicit review.

Fresh independent recheck marked both corrected design issues resolved. Underage declaration parsing was also clarified before the adult-only draft/share guard so a typed underage discovery cannot be discarded without closing relevant open engagements; that clarification was independently marked resolved. Approved product fields, privacy rules and state consequences were not changed.

## Fresh correction recheck and final correction

The third reviewer found **one additional Medium quota-ordering issue**: normalized output could grow after a declared-size reservation, while the draft plan uploaded it before acquiring the positive byte delta. A failed cleanup could then leave controlled stored bytes beyond the quota.

Correction: process only in bounded RAM, resize/reserve actual processed bytes under the gate **before any MinIO PUT**, commit intended key/fence/cleanup intent, then perform IO and separately recheck publication. Unknown writes keep their budget/obligation. Added Attachment.io_state/io_fence, with PUT_UNCERTAIN preventing false deletion completion while a stale writer could still create an object. Lease timeout is not proof of write cancellation; physical deletion requires writer settlement/positive quiescence plus actual absence verification. This narrow ordering/schema correction was checked by the parent across all three technical documents; no further independent run or runtime test is claimed.

## Final documentation verification

The parent performed deterministic document checks with standard-library Python/PowerShell, not application test runners:
-74FR+16NFR+8DEL=98 unique requirement IDs and98 unique AC mappings in the approved contract.
- All98 map one-to-one to implementation areas/slices and approved verification categories; all statuses remain Not implemented / Not verified.
- Q01–Q17 index, state/capacity/payment/consent/privacy/eligibility/deferred boundaries reconciled with authoritative M1–M10; no alternative policy matrices replace them.
- Four proposed ADRs,14 proposed new-table catalog and32-table cumulative inventory; framework PK types corrected to the actual Phase1 catalog.
- Markdown table widths, local file/anchor references and no literal escaped-newline table breaks checked; status-only approval/pointer updates distinguished from behavioral contract changes.
- Source manifests/hashes below identify final technical documents. The earlier specification-review record retains its own historical reviewed hashes; later owner-approval header changes do not rewrite that evidence.
- Git diff/status checked for documentation-only changes and unchanged branch/HEAD/index. No source/test/runtime/migration/dependency/ticket modification observed.

These checks establish documentary consistency, not passed acceptance, schema introspection, verified SQL execution, dependency availability/security certification or actual MinIO/restore behavior. Candidate dependency/source builds, concurrent SQL, private object access, physical deletion and complete recovery remain mandatory future integration gates.

No unresolved consequential product contradiction was identified. Loss of both the current external privacy journal and independent recovery copy cannot be safely solved from an older DB alone; private restore stays unavailable. An older application checkpoint without matching newer provider/contract records similarly stays in maintenance rather than inventing finance. Already delivered bytes cannot be recalled. EXT-01/02 remain owner-controlled academic qualifications.

**Axis totals:** Standards/engineering/security1 finding (High, corrected at design level); Spec2 findings (Medium, corrected); fresh recheck1 additional Medium ordering finding (corrected, parent source check). No unresolved confirmed finding at documentation level. **Handoff:** stop for owner technical-plan approval before to-tickets; no implementation authorization.


Final document check:15 files, 203 local links,78 content Markdown tables (plus the source-manifest table),98 one-to-one requirement/AC mappings,17 Q-index rows,14 proposed models and32 ERD entities; zero detected reference/table/ID errors. Application acceptance remains unexecuted. Default git diff --check flagged CRLF bytes in the existing PROJECT_RULES file as trailing whitespace; .gitattributes deliberately preserves exact bytes, so no whole-file newline normalization was done. The check rerun with cr-at-eol and normal whitespace checks passed. Parent also reconciled Attachment nullable crypto metadata/deleted-row opaque-key retention with field constraints; no product policy changed.

## Final proposed-source manifest

SHA-256 of final technical proposal files after documented corrections (not implemented release hashes):

| File | SHA-256 |
| --- | --- |
| docs/specifications/phase-2-technical-plan.md | b6f5becbca120adf2dd1b21fa7e4a319bc21b707364ccb09e23e05ac4d4ae2ce |
| docs/database/phase-2-proposed-schema.md | 8dfa2c6eae46f4bc4eee41fca6501c534d1587a1c8c14e8fb58e7246ed9b7b11 |
| docs/api/phase-2-proposed-contract.md | 367180ac8da5c73463c20b2474af4f718705e79b4bb31a2c79ead4b648b1994a |
| docs/verification/phase-2-technical-coverage.md | 9d455c91cd961c039689bd10b4df0ae2b409f94c03de2147ac31592cfff5862f |
| docs/adr/0005-phase-2-transaction-gate.md | 03f583506d8fa580538f710efb01803f0d6e04956da87f14b3a008fddf64b762 |
| docs/adr/0006-mock-provider-and-transfer-ledger.md | e4132af5ae94f4f148b307e30cea010dc5cc3aea166ec38836c3c6b3a3b56b40 |
| docs/adr/0007-private-file-access-gateway.md | b51fe484d05304269b3ab17e334bdfc69a0f8efa29de50cde711acef2252968d |
| docs/adr/0008-privacy-journal-and-encrypted-assessments.md | 939c58256d1fef5e05693e72dddbd10d6d8165facaaecbaeafbe64ff904cb25e |

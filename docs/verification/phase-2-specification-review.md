# Phase 2 specification-level review and document verification

2026-11-25. Scope: the new, untracked [specification](../specifications/phase-2-specification.md) and [acceptance contract](../specifications/phase-2-acceptance-checklist.md), against approved [Q01–Q17](../requirements/phase-2-clarification.md), [reconciliation](../requirements/phase-2-reconciliation.md), glossary/ADRs and project rules. Fixed Git baseline: `319f718de53822ef48b11b6d94992b13d92e08b3`, branch `phase-2`, stable `v0.1.3`. The initial working tree already contained nine uncommitted requirements/domain/status files; they were not an empty or clean baseline. These new document bodies, not an empty HEAD-to-HEAD diff, were the review input.

## Independent review procedure

Two fresh-context native Codex reviewers independently read both full drafts, using the installed code-review guidance's separate Standards and Spec axes adapted to this owner-requested documentation review. Each was read-only, had the actual untracked document paths and approved source context, and executed no application tests or runtime actions. No provider/model switch or further delegation was used. The review is independent of the author but is specification-level only, not a future code-review delivery substitute.

Both reviewers reported these reviewed SHA256 identities:

| Draft input | SHA256 |
| --- | --- |
| Specification revision 0.1 before correction | `86464fc3fe1c7b304233fdb722ec56197ece2bdeb6d326d90c5e0bfd26e8a1aa` |
| Acceptance contract revision 0.1 | `5e82026f3be098b4e74aa4ce4d96ace20b39593005afd7a4de89fb453148f85a` |

## Standards

Reviewer `p2_spec_standards_review`: **0 documented-standard breaches, 0 judgment-call findings**. Confirmed all seven to-spec template sections, 72 user stories, 74 FR/16 NFR/8 DEL clauses, 98 corresponding acceptance sets, honest initial unimplemented/unverified status, approved testing boundaries including real isolated MinIO, Phase 1 preservation and cumulative academic obligations. Fowler code-smell heuristics were considered inapplicable to documentation; ordinary specification/acceptance separation was not flagged as code duplication.

The reviewer noted the intentionally deferred numeric/schema implementation details and the then-forthcoming evidence-file link. Both are explicit limitations/dependencies, not product omissions or authorization to implement. Creating this evidence file resolves the pending link target; final link validation follows it.

## Spec

Reviewer `p2_spec_contract_review`: **1 Low finding, no confirmed High/Critical issue**. The permission paragraph at specification line243 said not to expose stale content “while a new version is being edited,” which could imply that beginning a private draft revokes the previously shared version. Approved Q12 and AC-033 instead preserve authorized access to the last explicitly shared section while keeping the draft private; AC-038 revokes old content/links when a replacement is shared.

**Correction:** the author replaced that paragraph with explicit separation: editing alone preserves otherwise-authorized access to the latest shared version; sharing the replacement supersedes the old content and revokes applicable links; withdrawal/closure/current denial remain immediately effective. The author checked it against Q12, M2/M6 and AC-033/AC-038. This is a narrow wording correction with no new product policy. The acceptance contract did not change. No fresh independent recheck or executed behavioral test is claimed for this small correction.

The reviewer otherwise found the approved lifecycle, permission/capacity, financial truth, consent/deletion/backup/Admin/adult and real MinIO coverage preserved. Raw PDFs were not independently re-extracted by that reviewer; the author had inspected the primary PDFs, while the reviewer compared the approved reconciled policy and rules.

## Final document identities and checks

| Final output | SHA256 |
| --- | --- |
| Specification after the documented correction | `0c6a34d83f8a1c76786280f960dd5ebfd925d4447ac16c4b04e16e2065fd4d60` |
| Acceptance contract, unchanged from reviewed draft | `5e82026f3be098b4e74aa4ce4d96ace20b39593005afd7a4de89fb453148f85a` |

Actual document checks were run with the existing backend Python interpreter and read-only Git commands: parsed requirement/acceptance table declarations, checked unique one-to-one ID mappings, all17 Q traceability rows, template/story/matrix structure and all98 initial status rows. The final local-link/anchor, source-tag, matrix/journey reference, whitespace, unchanged branch/HEAD and documentation-only boundary checks are part of this stage's final validation. They establish document consistency only; the approved outcomes still need technical planning and actual implementation verification.

**Final validation outcome: PASS.** The existing interpreter ran the read-only document checker through PowerShell stdin; `git -c core.whitespace=cr-at-eol diff --check` also passed, respecting the repository's preserved line-ending policy. Parsed totals were 74 FR +16 NFR +8 DEL, 98 unique paired AC rows all still unimplemented/unverified, all17 decision mappings, 10 matrices, 14 transition rows, 6 journeys and 72 stories. Local targets/decision anchors, referenced IDs, corrected draft-sharing wording and final digests matched. Branch/HEAD were unchanged, the index was empty and no Phase2 technical plan or ticket existed. The working tree contained 12 documentation files: the nine expected pre-existing uncommitted records plus the three new specification/acceptance/review files; four existing status records were updated within authorization.

Initial drafting cleanup also removed ambiguous `P1` source shorthand in favor of `BASE` for current Phase 1 guarantees and corrected actor articles in the user-story list before independent review. No approved product decision was changed.

## Limitations and handoff

- No application, browser, PostgreSQL/Redis/MinIO, provider, migration, backup/restore or dependency/build test was executed. There is no current Phase 2 implementation acceptance, live environment health claim or physical-deletion/encryption proof.
- Technical feasibility, exact schema/API/locking/transaction/signing/cleanup/backup/reconciliation mechanisms and ordinary validation parameters await technical planning; no implementation plan or ticket is produced here.
- The owner explicitly approved the browser/API/real PostgreSQL/Redis/operational seams plus real isolated MinIO privacy/current authorization/old-link revocation/limits/physical deletion, synthetic data and Phase 1 regression coverage. No testing-seam confirmation is pending.
- The to-spec tracker-publication/ready-for-agent step is not performed: explicit owner authorization requires only this specification packet/review and forbids ticket generation; phase-specific tracker conventions are established in the later authorized stage.
- All98 application acceptance sets remain **Not implemented / Not verified**. EXT-01/02 remain owner-controlled academic qualifications, not technical blockers. Specification packet awaits owner review, and no automatic technical planning, tickets, implementation or Git/deployment action follows.

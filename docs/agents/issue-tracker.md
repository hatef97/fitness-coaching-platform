# Issue tracker: Local Markdown

Phase 1 tickets are permanent project records stored locally.
No external tracker, service authentication or repository publication
is required.

Current project state is indexed in [README.md](../../README.md); execution and authorization follow [development-workflow.md](development-workflow.md). This document's `P1-` IDs, 44 mappings, directories and VS-00–VS-07 labels are Phase 1 conventions. For a later phase, establish phase-appropriate tracker conventions during its separately authorized `to-tickets` stage, reusing the structured fields and evidence discipline below. Do not create Phase 2 tickets or infer implementation authorization from this process update.

## Authoritative inputs

Use these existing documents without duplicating or relocating them:

- docs/PROJECT_RULES.md
- docs/specifications/phase-1-specification.md
- docs/specifications/phase-1-acceptance-checklist.md
- docs/specifications/phase-1-technical-plan.md

Preserve all 44 approved requirement-to-acceptance mappings.
The technical plan records approved G1–G6 and Q27 Option A.

## Ticket storage and identification

- Directory: `.scratch/phase-1/issues/`
- One Markdown file per ticket: `P1-NNN-descriptive-slug.md`,
  including the complete stable ticket ID.
- Unique, stable identifier: `P1-001`, `P1-002`, and so on.
- Assign numbers in dependency order when initially publishing.
- Keep identifiers stable afterward; do not reuse deleted identifiers.
- Resolve references by ticket ID or explicit file path.
  Ask when a reference is ambiguous.
- Append discussion and dated decisions under `## Comments`.

## Organizing structure

Associate every implementation ticket with one approved vertical slice:
VS-00 through VS-07, as defined in the technical plan.

The slices organize the work; they do not require exactly eight tickets.
Keep individual tickets small, integrated and independently verifiable.
Record cross-slice dependencies explicitly.

## Required structured fields

Each Phase 1 ticket must contain:

- ID and descriptive title.
- Status: one triage state from `triage-labels.md`.
- Category: `bug` or `enhancement`.
- Priority: high, medium or low.
- Vertical slice: VS-00 through VS-07.
- Implementation status: not-started, in-progress, blocked or complete.
- Blocked by: ticket IDs and applicable external dependencies,
  or an explicit statement that none apply.
- Scope: intended behavior, boundaries and exclusions.
- Frontend and backend responsibilities; explain any inapplicable layer.
- Requirement IDs and acceptance-scenario references.
- Testing and reproducible verification requirements.
- Relevant technical and academic documentation, diagrams,
  demo and professor-report contributions.
- Actual implementation and verification evidence.
- Remaining issues and limitations.

Keep these fields separate. Priority is not a triage label.

## Dependencies and readiness

A dependency is satisfied only when its required outcome and evidence
are available. A readiness label alone does not satisfy it.

Work may start only when its actual blockers are cleared and the user's
authorization covers execution.

Keep these external dependencies visible in the Phase 1 ticket set:

- EXT-01 — University interpretation of the 12-table ERD requirement:
  unresolved; academic database-compliance claims require clarification.
- EXT-02 — Conflicting final academic deadline:
  unresolved; do not invent a confirmed delivery calendar.

Record each dependency's impact where relevant. Do not mark every ticket
blocked merely because an external question remains open.

## Evidence and completion

Initially record implementation as not-started and verification as
not executed.

Retain actual verification commands, execution dates, environment,
source/artifact identity, outcomes and evidence references.
Distinguish automated tests from manual checks.
Keep failed, blocked, skipped and unexecuted checks visible.
Exclude credentials and authentication secrets from evidence.

Compatibility checks, MFA feasibility tests and acceptance scenarios
remain unverified until actually executed.

Mark implementation complete only when the ticket's scope,
required verification and documentation are satisfied with evidence.
Ticket completion does not establish phase completion or professor
acceptance; apply the delivery gate in docs/PROJECT_RULES.md.

## Skill operations

When a skill says "publish to the issue tracker", write the authorized
local Markdown records using these conventions.

For `to-tickets`, present the proposed breakdown and dependencies for
user review before creating ticket files.

When a skill says "fetch the relevant ticket", read its local file.

Follow the invoked skill's applicable review steps. Git operations
remain governed by the project's explicit-approval rules, including
when a skill recommends committing automatically.

## Persistence and backup

Treat `.scratch/phase-1/issues/` as permanent project documentation.
Exclude it from disposable-file cleanup and preserve completed records.

No Git ignore-rule change is currently needed. Recheck effective ignore
rules when tickets are created or cleanup configuration changes.
Explain any necessary tracking-rule change before making it.

Include ticket records in future explicitly approved Git commits.
Until committed, Git history does not protect them.

Future backups must explicitly include hidden directories, untracked
and uncommitted ticket files, and linked local evidence. Verify that
restoration preserves them. Prefer a backup destination outside this
working directory; a copy inside it is not an independent backup.

This configuration does not create a backup, schedule a backup job,
create tickets or authorize commits, tags, pushes or deployment.

## Phase 2 decomposition review

The owner approved Phase2 requirements/specification/technical design, then the exact28-record decomposition and publication. [All28 published Phase2 tickets](../../.scratch/phase-2/README.md) use permanent P2-NNN IDs and S00–S06, one file per approved record under .scratch/phase-2/issues/. The installed skill step4 breakdown approval was explicitly fulfilled; no repeat approval is needed for publication.26 records are ready-for-agent and2 ready-for-human using existing triage vocabulary; initial publication had all implementation not-started; actual current status is linked from README. CP2-01 v0.2.1 is finally approved; eligible implementation is resumed under consolidated owner authorization. P2-001 is the independent PG/Redis/runtime foundation frontier with partial evidence; storage qualification/adoption remains a P2-004 external blocker. 026 is report-artifact judgment and028 separate Git authority. Preserve Phase1 IDs/status/evidence. Root README remains the sole current-status authority; local publication creates no Git commit/backup or implementation permission.

CP2-01 retains28 IDs,26 agent classifications and2 human classifications. Recommended non-numeric scheduling and staged foundation/storage milestones are in the Phase2 index; direct predecessor edges are preserved. Conditions within004 require separate storage substitution approval after demonstrated qualification, not an extra human-classified ticket. No triage label or doc update completes a ticket or resumes implementation.

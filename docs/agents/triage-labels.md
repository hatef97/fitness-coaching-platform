# Triage labels

Use the five canonical triage state names without modification.

| Canonical role | Local Status value | Meaning |
| --- | --- | --- |
| needs-triage | needs-triage | Awaiting evaluation. |
| needs-info | needs-info | Missing information needed to proceed. |
| ready-for-agent | ready-for-agent | Sufficiently specified for Codex implementation, subject to blockers and authorization. |
| ready-for-human | ready-for-human | Requires human action or judgment. |
| wontfix | wontfix | Explicitly declined; preserve the reason. |

Use exactly one triage state per ticket.

`ready-for-agent` does not mean implemented, tested, accepted or
automatically authorized for execution.

## Categories

Use the standard categories:

- bug — Existing behavior is broken.
- enhancement — New functionality or an improvement.

A triaged ticket has exactly one category and one triage state.
Do not introduce additional labels without approval.

Priority, vertical slice, dependencies, implementation status,
requirement references, acceptance criteria and verification evidence
are separate structured fields. See issue-tracker.md.

Follow the installed triage skill's transitions and required
AI-generated-content disclaimer when performing triage.

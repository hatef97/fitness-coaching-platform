# Fitness Coaching Platform: agent instructions

## Read before acting

- Before requirements work, architecture decisions, implementation, review, or phase delivery, read [docs/PROJECT_RULES.md](docs/PROJECT_RULES.md). It defines the delivery contract, Definition of Done, evidence requirements, and open decisions.
- Use [project-phases.pdf](docs/references/project-phases.pdf) for current-semester scope and the four-phase schedule; it takes precedence over [project-specification.pdf](docs/references/project-specification.pdf), which supplies detailed requirements, architecture, and business rules. Honor explicit user instructions and record unresolved contradictions.

## Development workflow

- Work in T3 Code with Codex as the only AI development agent. AI Hero Skills are the primary engineering workflow. Do not use Spec Kit or Claude Code.
- Follow `grill-with-docs → to-spec → to-tickets → implement → code-review → retro`. Read each applicable installed skill before using it; do not modify installed skills as part of ordinary project work.
- Begin implementation only when the relevant requirements, dependencies, and verifiable acceptance criteria are sufficiently defined. Resolve blocking questions through `grill-with-docs`; never silently invent requirements.
- Use a Modular Monolith. Keep stack selection open until architecture review. Maps and location-based coach discovery are outside this semester's scope.
- Enforce authentication, authorization, and resource ownership on the backend; protect sensitive athlete information. Use sandbox/mock payments for the academic demo.

## Completion and change control

- Apply the complete phase delivery gate in `docs/PROJECT_RULES.md` at the end of every phase. A completed task does not establish phase completion; unmet criteria mean the phase is incomplete.
- Report only observed implementation and executed verification. Never fabricate screenshots, test results, or successful acceptance.
- Preserve Git history and existing user work. Commit, tag, push, and publish only with explicit user approval covering the action; completing a task or release package does not grant that approval.
- Maintain the open-decision register in `docs/PROJECT_RULES.md` when authorized project work exposes new contradictions or resolves existing questions. These instructions alone do not authorize starting a phase.

## Agent skills

### Issue tracker

Before creating, reading or updating tickets, read
[docs/agents/issue-tracker.md](docs/agents/issue-tracker.md).
Phase 1 uses permanent local Markdown records under
`.scratch/phase-1/issues/`.

### Triage labels

Before classifying or changing ticket readiness, read
[docs/agents/triage-labels.md](docs/agents/triage-labels.md).

### Domain docs

Before domain exploration or design, read
[docs/agents/domain.md](docs/agents/domain.md).
Use the single-context glossary and ADR layout.

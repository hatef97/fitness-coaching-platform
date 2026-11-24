# Domain documentation

Use a single-context layout:

- Root `GLOSSARY.md` for shared domain terminology.
- Root `docs/adr/` for architecture decision records.

Before domain exploration, read the glossary and relevant ADRs when
present. If absent, proceed without creating placeholder documents.
Create or update domain documents lazily through authorized domain work.

Use established glossary terms in specifications, tickets, code and tests.
Identify meaningful terminology gaps for later domain-modeling work.

Surface conflicts with existing ADRs explicitly. Do not silently
override approved decisions.

For Phase 1, consult the approved specification, acceptance checklist,
technical plan and explicit user approvals. A missing ADR does not make
an already approved decision unresolved.

Keep planned, implemented and verified behavior distinct.

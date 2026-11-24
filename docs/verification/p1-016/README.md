# P1-016 — documentation/schema/API reconciliation

Current product baseline: completed scoped015, uncommitted external ZIP/source manifest.016 changes delivery documentation/tools only. The330 existing backend/frontend files checked against015hashes remain byte-identical (`product-source-applicability.json`); no product migration/dependency/security-contract change. Final015backend467/host89/unit46 and browser evidence remains historical applicable evidence, not a new016execution. EXT-01/EXT-02 and cumulative Phase1 delivery remain unresolved/incomplete.

## Delivered artifacts

- [SRS v1.0](../../specifications/phase-1-srs-v1.0.md): all44approved requirement/acceptance references, current G1–G6/Q27-A/D18, interfaces, scope, operational assumptions and finite evidence limits. Original approved revision0.2 remains unchanged as provenance.
- [Delivered architecture](../../architecture/phase-1-delivered-architecture.md), [Use Cases](../../architecture/phase-1-use-cases.md), [Activity diagrams](../../architecture/phase-1-activities.md), plus six standalone offline SVGs. English technical diagrams explicitly isolate LTR within Persian report contexts.
- [Physical ERD/catalog](../../database/phase-1-physical-erd.md), generated from fresh actual PostgreSQL columns/constraints/indexes, with3business/6security-support/9framework tables. [Separate Planned conceptual ERD](../../database/phase-1-planned-conceptual-erd.md) follows PDFp.5/phasep.3 source relationships and labels policy/cardinality uncertainty; no maps or future-table migration.
- [Migration guide](../../database/phase-1-migrations.md), [actual REST/Admin contract](../../api/phase-1-contract.md), existing generated [OpenAPI](../../api/phase-1-openapi.json), [reproduction instructions](../../setup/p1-016.md). Root README now points to current cumulative artifacts; its prior foundation narrative is retained separately.

## Actual executed checks — 2026-11-23 UTC

| Check | Actual result / record |
| --- | --- |
| Initial delivery consistency | Failed on eight missing cumulative artifacts, `red-documentation-consistency.json`; physical artifact existed but required reconciliation. |
| Isolated migration state | Passed, **no migrations to apply**, `migration-state.json`. This is not a new clean-database install. |
| Fresh PostgreSQL catalog/runtime authority | Passed18tables; restricted serving role; forbidden CREATE/ALTER and audit UPDATE/DELETE/TRUNCATE; test writes rolled back, `schema-and-audit-rights.json`, `schema.json`. Guarded `test_fcp_migrations`, not demo/production data. |
| Model/migration drift | Initial migration-profile dry run correctly denied by existing isolated-settings guard, `model-migration-drift.json`. Corrected guarded test_runner run passed **No changes detected**, `model-migration-drift-guarded.json`. Guard was preserved. |
| Runtime OpenAPI | Validation with fail-on-warning passed, `runtime-openapi-validate.json`; copied runtime schema byte-identical to delivered file, SHA2566b31cbac8672a82cb418a8787fba617cca90b11ca4f0c327d10e888d5de1871b, `openapi-runtime-consistency.json`. Eleven REST operations. |
| Representative real API calls | **12 checks passed**, `representative-api.json`: CSRF200/StrictHttpOnly cookie; unauthenticated own/dashboard401 and Bearer challenge; missing-CSRF refresh/logout403; correctly CSRF-protected refresh without cookie401; invalid email request400; obsolete D18 routes404; unauthenticated Admin403. Records omit all proof/cookie/body values. No eligible email or successful-auth/timing claim. |
| Structural delivery check | Passed9named artifacts,44unchanged mappings,18table/column/constraint/key annotations,11operation/security mappings and6standalone SVGs, `final-documentation-consistency.json`. |
| Review correction regressions | Bearer matrix red then green; physical key annotations red then green; see reviews.md and individual records. |
| Diagram render/inspection | Shared T3 browser rendered actual generated public activity SVG; complete path sampled101points and avoids the incomplete node; no external/active assets. Saved `public-activity-render.png` and `diagram-browser-inspection.json`. This is a diagram screenshot, not an application screenshot. Own tab closed. |

Commands, timestamps, configuration and stdout/stderr are in each record. Separate small scripts are reproducible through setup/p1-016.md. No new full application/backend suite is claimed for documentation-only changes;015runtime/source identity establishes applicability of its actual prior suite. No skip or failed check is counted as passing.

## Source/manual reconciliation

Compared the SRS/diagram/interface descriptions with actual Next.js page paths and OTP component states; Django routes, serializers, explicit CSRF wrappers, session services, Admin gate/read-only projection, controlled reset commands, factor/grant services and current schema/OpenAPI. Corrected initially guessed public page paths before completion. `/register` and `/sign-in` contain verification states; there is no standalone `/verify` or `/login` page. The model/SQL snapshot confirms complete physical fields and separate nullable audit actor/target relations. Exactly-one matching public profile remains service-enforced, not a fictitious cross-table CHECK. ORM defaults/deletion policy are distinguished from actual SQL.

Current-source successful application browser evidence remains015/014/011/009/008; this ticket does not relabel screenshots or source inspection as a newly executed professor demonstration. The new diagrams describe those delivered flows and preserve their failure/race/operational limits. Finite diagram validation cannot prove every possible flow path or policy. Independent review and corrections are in reviews.md.

The PDF entity/phase pages were read using an isolated pypdf7.1.1 extraction tool without changing application locks. An initial console encoding failure was corrected by UTF-8 output; this tooling operation is not an application test. The detailed source lists more grouped entities than the phase's12-table wording; the conceptual diagram explicitly preserves that unresolved interpretation rather than adding tables to force a number.

## Retrospective and remaining delivery

Independent Spec found two Medium documentation defects; Standards independently noted the Bearer issue and a Medium hidden SVG branch. Three unique confirmed issues were fixed. Use actual OpenAPI security alternatives rather than truthiness (`[{}]` is anonymous); SQL key parsing must inspect constrained local columns before REFERENCES; rendering is necessary because source-valid arrows can be covered by nodes. These lessons now have structural/geometry checks, not just prose instructions. Parent-reviewed corrections passed; no independent test execution/retest is invented.

Navigation improved through a current README/SRS/architecture/contract entry point. Repeatable schema/diagram/document commands now exist, but there is no new CI/pre-commit guard in this ticket; wiring delivery checks into future approved automation remains a process improvement. Source/diagram generation avoids a network renderer and leaves installed skills unchanged. Stage practices were followed directly because no native Skill invocation tool exists; no Git operation was performed.

Next017must reproduce the complete candidate and reconcile actual automated/manual evidence with a safe professor demo;018must build/verify the self-contained Persian report;019must finish all44scenario sets and release/acceptance manifests. The extra015WebKit cross-site engine-closure diagnostic remains an explicit browser coverage limitation, with actual Chromium policy enforcement and Linux core recovery passing. EXT-01/02 remain unresolved and prevent unconditional academic-compliance/deadline claims. Ticket completion is not Phase1/professor acceptance.

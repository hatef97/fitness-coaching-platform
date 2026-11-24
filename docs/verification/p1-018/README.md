# Standalone Persian report evidence

> **Historical email-candidate evidence:** CP1-01 replaces the HTML at its shared path. For the current phone-candidate HTML and matching PDF use [CP1-01 delivery evidence](../cp1-01/cumulative/README.md). The old PDF/results below remain provenance; they do not prove phone authentication or renewed018approval.

P1-018 has a concrete report and passing automated/agent verification. Its explicitly required **human readability/content/screenshot-secret review remains pending**. The ticket is not complete; P1-019 depends on it. Phase 1 remains incomplete; EXT-01/EXT-02 remain unresolved.

Open [the standalone Persian HTML](../../reports/phase-1-professor-report.html) and [current 45-page print PDF](offline-browser-prerequisite-fix/phase-1-professor-report-print.pdf). Neither reading artifact needs application servers, a network connection, scripts, or private credentials. This does not make the application itself offline-capable. Reproduction commands and prerequisites are in [018 setup](../../setup/p1-018.md).

## Actual results, 2026-11-23 UTC

| Check | Observed result / record |
| --- | --- |
| Content and provenance | `green-isolated-test-prerequisite.json`:12 required sections,44 stable acceptance traces,60 hashed public inputs,18 embedded images/diagrams, embedded Vazirmatn/OFL,0 scripts/external required assets. |
| Offline browser / responsive / print | `offline-report-prerequisite-fix.json` and runner:1 Chromium case passed,0 failed/skipped; actual candidate8086 application containers stopped; network and page scripts disabled;0 HTTP requests; all18 images and font loaded; no document overflow at360/768/1440. Real screenshots/PDF/observations in `offline-browser-prerequisite-fix/`. |
| PDF inspection | `final-artifact-inspection-command.json` / `final-artifact-inspection.json`:45 A4 pages, no textless pages or text blocks outside page bounds. Ten pages rasterized using isolated PyMuPDF1.27.2; no application dependency/lock changed. |
| Type checking | `frontend-typecheck.json`:Next route generation and TypeScript passed, including new report browser test. |
| Isolated test prerequisites | `isolated-test-prerequisites.json`:existing secrets preserved, no secret values printed. `isolated-test-compose-config.json`:complete documented overlay configuration validated. This was configuration validation, not a new PostgreSQL suite execution. |
| Limited privacy scan |49 known synthetic values from27 professor-demo JSON files checked against HTML and extracted PDF text;0 matching artifacts. No private value is output. Not exhaustive token detection/OCR or proof about unknown material. |
| Agent visual inspection | Parent inspected all12 original selected PNGs, desktop/mobile report cover and print samples. Persian text, mixed identifiers, printed commands/tables/diagram labels were readable in inspected images; no password, OTP, QR/TOTP secret, recovery code, grant, Bearer or cookie value observed. No redaction/mockup was introduced. This is AI visual inspection, not human participation. |
| Independent review | Standards0 findings; Spec1 Medium missing isolated-database-secret prerequisite, reproduced and corrected. See [review record](reviews.md). No unresolved Critical/High application finding. |

Current HTML SHA256: `4579dba4628d64fb494fa4d657d9911e88c864e5c6ef5c74aa2be1c1e603d2eb`.
Current PDF SHA256: `ce20891e034b14f80a9215a7ee6acba7af7707e99f8944dc609ae39f9211884b`.
The [input manifest](../../reports/phase-1-report-inputs.json) identifies every imported public input and the HTML bytes. P1-017 source/archive/runtime/lock/image identities remain the application candidate authority. Report generation records are distinct from imported application test results.

## Retained failures and evidence applicability

`red-report-content.json` records missing-report failure before generation. `red-rendered-command-integrity.json` catches the lost PowerShell path-normalization backslash; raw command strings fixed it and `green-rendered-command-integrity.json` passed. Independent Spec review then found the missing database-test preparation step: `red-isolated-test-prerequisite.json` failed, the renderer added `node scripts/prepare-database-tests.mjs` before the PostgreSQL command, and content/configuration/offline/print checks passed. Initial browser/PDF evidence remains in `offline-browser/`; the **current** artifact is in `offline-browser-prerequisite-fix/`.

No application module, dependency lock, migration or security behavior changed. Applicable P1-017 actual results remain467 backend/PostgreSQL,92 overlapping host checks,46 frontend unit checks, build/type/audits and recorded public/Admin/TLS/coordination/gateway browser groups. These are imported candidate-bound results, not newly executed018 tests or additive unique totals. Source/mapping preservation is recorded separately. No destructive database or Git/publication/deployment operation occurred.

## Remaining gate and continuation

The ticket says: “Perform recorded human readability/content/screenshot-secret review; distinguish it from automated rendering assertions and application test outcomes.” No human review has been observed. [Human review record](human-review.json) remains pending. The owner can inspect the supplied HTML/PDF, especially mixed-direction commands, database diagrams/tables, real screenshots and print readability, then report the actual result and any defects. This is a narrow report check, not formal academic or professor acceptance.

After the human result is recorded and confirmed issues resolved, finish018 and its checkpoint; then start019, reconcile all44 scenario sets/eight obligations, prepare the qualified manifest, regenerate the report if acceptance statuses change and rerun affected report checks. Preserve EXT-01/EXT-02 and all44 mappings. No routine next-ticket permission is required.

## Short retrospective

The rendered artifact is the right seam for command integrity: Python string escaping removed a literal backslash even though the source looked plausible. A deterministic rendered-text check now catches it. Independent review also found that a usable demo setup does not implicitly prepare a separate test target. Keep standalone instructions complete, dependent commands sequential and UTF-8 explicit. Preserve failed runs and identify the exact final HTML/PDF hashes before human review. Automated browser/PDF checks and agent visual inspection cannot establish that a human reviewed the report.

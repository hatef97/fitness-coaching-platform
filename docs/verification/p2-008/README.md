# P2-008 — initial assessment, consent and request submission

Status2026-12-01: **ticket complete; no final Phase2 acceptance set passed**. Reviewed fixed point9fb0b73b1e66dbed944cc47018df0bc311c85ded plus this working-tree increment on phase-2. P2-003/P2-007 prerequisites are complete. Storage remains unqualified/unadopted; no evaluation resumed.

## Implemented increment under verification

Real owned Athlete request creation and Athlete/Coach commercial list/detail APIs integrate immutable package terms, two engagement-specific JSONB assessment sections, explicit initial consent and real Persian RTL request/status/review pages. Payloads are schema-validated/encrypted; sensitive fields/files are not collected before activation. Only associated authorized Coaches read current consented initial content. Account participation metadata uses declared age without DOB/identity verification or changing Phase1 authentication.

Actual populated rehearsal introduced two assessment/consent tables and additive AthleteProfile metadata:25 cumulative tables, preserving existing identities/profiles/sessions/security fixtures. Unpaid eligibility closure prevents old grants returning after reactivation/requalification. Its ACTIVE guard is deliberately incomplete until P2-012 supplies paid/refund-aware closure; no public ACTIVE operation exists before P2-013. Initial response/withdrawal, invoice and effective worker expiry finish in P2-009; active drafts/sharing in P2-016. This increment does not implement checkout or files.

## Observed evidence

| Record | Actual outcome and scope |
| --- | --- |
| [Request boundaries before review](request-boundaries-01.json) |20 passed on isolated PostgreSQL; early contribution, predates final corrections |
| [Core compatibility](backend-core-01.json) |63 passed including unchanged historical phone migration; predates final corrections |
| [Initial real browser flow](browser-green.json) |1 passed through actual shared-origin Next/Django/PG/Redis, with unique synthetic screenshots; current-source retry/mobile rerun pending |
| [Populated migration](populated-upgrade.json) |25 tables, no-op repeat, Phase1 fixture preservation and runtime counter restrictions |
| [Resumed frontend checks](resumed-typecheck-2026-12-01.json), [unit](resumed-frontend-unit-2026-12-01.json) |Typecheck passed;89 unit tests passed |
| [Review-finding red](review-findings-red-2026-12-01.json), [first-underage red](first-underage-red-2026-12-01.json) |Reproduced integral-float age bypass and deactivated-package committed-retry404; first underage17.0 incorrectly received201 before correction |
| [Corrections green](review-corrections-green-2026-12-01.json) |23 passed after canonical age parsing and receipt-first creation guards |
| [Broad run with actual report](resumed-backend-with-mail-2026-12-01.json), [JUnit](resumed-backend-with-mail.xml) |687 collected:682 passed,5 fixture failures,0 skipped. All Django applications plus selected security/database/infrastructure checks; four SMTP cases lacked the existing email overlay, one Node tooling test required the host. This is not a clean687-pass run |
| [Corrected SMTP checks](smtp-affected-corrected-2026-12-01.json) |30 passed with the existing p1004 test overlay/real isolated Mailpit, including the four failed mail cases; no assertion or application code weakened |
| [Host Node infrastructure](host-node-infrastructure-2026-12-01.json) |3 passed with existing host Node, including the one failed container-only tooling case. No Node dependency installed into the Python image |
| [Current integrated browser](resumed-browser-integrated-2026-12-01.json), [machine report](resumed-browser-results-2026-12-01.json) |10 Chromium tests passed: existing profile/package/capacity flows plus initial request/Coach review, mobile RTL/no overflow, transport-failure retry preserving the same command key, and independent NUTRITION assessment/request |
| [Linux production build](production-build-2026-12-01.json) |Passed with current readonly source/public assets, matching cached dependency hashes and network disabled |
| [Current populated/no-op rehearsal](resumed-populated-upgrade-2026-12-01.json) |25 tables; prior identity/profile/session/security/private fixtures and runtime counter grants preserved; model state matches migrations |
| [Evidence mount correction](evidence-mount-check-2026-12-01.json), [JUnit](evidence-mount-check.xml) |1 targeted regression passed and actual JUnit appeared in the intended ticket directory after setting FCP_PHASE2_EVIDENCE_DIR |

Earlier CLI attach500 and SQL trigger-record field errors are retained in their failed records. The record-type errors were corrected before the successful populated rehearsal. No failed/partial result is counted as a pass. Evidence dates remain the actual execution dates; earlier screenshots and results are unchanged.

### Evidence-location correction

The original [wrapper diagnostic](resumed-backend-incomplete-2026-12-01.json) inferred missing final JUnit from its missing expected path. Investigation found Compose2.7 retained the inherited `/evidence` mount despite the CLI volume argument: the first complete run's actual report was under p2-002 and also contains687 tests/5 failures. The diagnostic remains unchanged as pre-recovery history; it is superseded by the recovered [actual first report](resumed-backend-regressions.xml) and [byte-preserving reconciliation](evidence-directory-reconciliation-2026-12-01.json). This was a location error, not evidence that the runner passed. Original XML files were preserved and copied byte-for-byte to their linked ticket paths; aliases are not extra test executions. The core overlay now accepts FCP_PHASE2_EVIDENCE_DIR for explicit per-ticket output; a real write verified the corrected target. There are no outstanding code failures from the broad run after the two affected fixture/tooling reruns above. Overlapping counts are never summed.

## Independent Standards review

Fresh read-only Codex p2_008_resumed_standards found one High documented-policy breach: JSON Schema accepted17.0 as an integer, but the prior `type(age) is int` guard skipped eligibility loss. No material smell finding. The interrupted earlier P2-008 review is not claimed complete.

## Independent Spec review and correction recheck

Separate fresh read-only Codex p2_008_resumed_spec found the same High age bypass and Medium failure to resolve an existing request receipt after package deactivation. Normalize finite integral age representations before participation decisions, including17.0/17e0; new-request availability/consent/schema/encryption checks now run only after the command receipt shortcut. Missing crypto keys cannot prevent an authorized commercial replay. Key-file IO stays outside the gate; bounded in-memory validation/encryption remains inside the new-request transaction.

Fresh focused independent p2_008_correction_review cleared both findings and confirmed the no-network/storage-IO transaction boundary. It verified the three recorded source hashes match inspected code. None of these reviewers executed tests/services. The audit action ASSESSMENT_ACCESS_AUTHORIZED truthfully records the permission decision rather than claiming bytes were delivered.

## Completion boundary

Backend, frontend, actual API/schema documentation, source manifest, targeted/affected verification and independent corrections are complete for this ticket. Unique-run screenshots contain synthetic initial assessment data only; private fixture credentials remain ignored local state. The browser test overlay continues to use genuine controlled legacy sessions and does not change or certify production phone authentication. All98 final Phase2 acceptance sets remain unverified until their designated final checks. P2-009 is the next eligible independent ticket; P2-004 remains separately blocked. No phase/professor approval, program delivery, storage adoption or deployment is inferred.

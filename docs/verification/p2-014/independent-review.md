# P2-014 independent review — corrections in progress

2026-12-02; fixed baseline451bd5cf385e888784be90d1e2b47a84b2c9de13 equals HEAD. Fresh read-only Codex Standards/Spec contexts each verified all10complete [pinned source hashes](pre-review-source-manifest.json), including untracked files, before/after review. No tests/services/edits/Git operations were executed by reviewers.

## Standards

**0documented breaches;0optional smells.** Backend ownership/auth, actual provider IO outside transactions, existing verified posting/refund owners, bounded singleton and exact integer IRR display were retained. The suspected same-key contradictory provider outcome was not reported: permitted Mock operations/SQL preserve terminal provider outcomes; distinct additional charge keys remain discoverable.

## Spec

**2P2findings:** (1) BLOCKED independent provider_charge work lacks a shipped requeue path because the command accepts only PaymentAttempt; FR050/055 require actual additional money to be recorded/refunded after recovery. (2) successful pending history never polls; approved TP12 requires bounded backoff while visible. No scope creep or false storage/restore completion was found.

Corrected(1) with mutually exclusive `--attempt-id`/`--provider-charge-id`: verify actual CHARGE and existing matching BLOCKED verification work, update queue metadata under the gate, then reuse the existing actual-provider/verified-accounting path. No new charge, amount, grant or outcome override. Actual red/8pass green is indexed in [evidence](README.md).

Corrected displayed-pending polling with bounded5→10→20→30second reads, visibility/unmount cleanup, existing session-generation checks and parent aggregate refetch on actual financial changes. Actual red/2browser-pass green is indexed separately.

## Fresh focused recheck

Fresh p2_014_correction_recheck verified all10[corrected snapshot hashes](corrected-source-manifest.json) and unchanged HEAD. It confirmed independent-charge recovery resolved. It found one remaining **P2 pagination case**: a first page of20confirmed refunds hides a21stpending debt, suppressing polling; unchanged first pages also cannot detect its confirmation. Polling and change detection must use current aggregate financial state, rather than only the displayed page. This correction and executed regression remain pending.

The parent additionally reproduced a real fcp_app42501 refund-owner row-lock failure while executing the new browser/worker test; this was not a reviewer finding. Restricting the lock to the mutable obligation preserves immutable-event privileges. Final corrected-source independent recheck/verification is required before ticket closure. No final Phase2 AC is passed by these source reviews.

## Second fresh focused recheck

p2_014_final_recheck independently verified11[final-review source hashes](final-review-source-manifest.json) and unchanged HEAD. **Standards0new.** It confirmed guarded same-identity independent retry, aggregate-driven off-page polling and `of=('self',)` refund locking without privilege weakening. The real runtime/off-page red/green evidence is linked from the evidence index.

**Spec1remaining P2 at that reviewed snapshot:** when actual confirmation occurs after the parent detail fetch but before the first history read (including while history is collapsed), previous history state is null, so the new history can stop polling at CONFIRMED while leaving a PENDING header. Compare the first fresh financial summary with the parent's rendered stable financial snapshot, excluding server_now, and verify via the actual marked worker/browser with no manual refresh. No new scope, security boundary or medical-access behavior is requested.

The small comparison is now corrected: parent passes its stable financial snapshot, and a first or later fresh read that differs requests an actual aggregate refetch. It does not install a cached financial result. [Actual14-browser red/targeted green and source applicability](README.md#first-read-correction-and-acceptance-contributions) prove the exact race through the real marked fcp_app worker. No backend/state/security boundary changed and no further independent recheck is claimed for this routine correction. Final affected UI build/integration remain ticket gates.

**Disposition:** Standards0confirmed breaches. Initial Spec2P2, first focused paginationP2 and second focused first-readP2 are corrected; the parent's additional runtime-role bug is separately corrected. Independent source reviews and parent-executed correction tests remain distinct; no final Phase2 AC is passed by either.

[Current236backend/14browser/89frontend/type/build verification](README.md#reviewed-ticket-closure) completes the ticket checks on the final source. The actual runtime worker succeeds while immutable-event UPDATE remains revoked; all confirmed findings are resolved. No additional review or test result is inferred for later tickets.

# P1-010 independent review and correction record

All reviews were fresh native Codex agents, read-only source comparisons/rechecks. No reviewer executed application tests or Git operations. Baseline: `baseline-source-hashes.json` and exact root members in the verified P1-009 external checkpoint archive. No Git HEAD/diff was invented. The implementer executed and retained the red/green tests below.

## Spec — /root/p1010_spec_review

Two Medium findings:

1. Failed logout discarded its intended account before an ordinary retry, allowing cookie-only retry to target a switched independent account.
2. Logout waited for Web Lock acquisition outside the15-second availability budget. A held peer lock could leave the control disabled indefinitely.

`red-review-binding-lock-browser.json` reproduced both as2failures. The implementer retained a private pending identity without credentials/profile data, distinguished explicit browser-cookie cleanup from ordinary retry, and moved the abort budget around lock acquisition with its signal passed to Web Locks. `green-review-binding-lock-browser.json` passed both, including a successful explicit retry after the timed-out queued request was canceled and the peer lock released.

No backend revocation/proof/lock-order defect was reported. Pending full regression/TLS/schema/documentation work was explicitly distinguished from source findings.

## Standards — /root/p1010_standards_review

One concrete Medium/P2 availability finding: the same unbounded Web Lock wait. Corrected and tested as above. No other documented-standard breach was identified.

One optional judgment: possible duplicated creation/deletion cookie attributes. The values currently match; API and actual TLS tests check the required Path/host/HttpOnly/Strict/Secure behavior. This is not a confirmed defect or unresolved security finding. The small duplication is retained without introducing an extra abstraction solely for two fixed configurations.

## Focused recheck — /root/p1010_fix_recheck

The reviewer confirmed the original different-account retry and lock-budget corrections, then found another Medium isolation variant: retaining only account UUID permits refreshing into independent session B for the **same** account and revoking B. The implementer reproduced this in `red-review-same-account-session-browser.json` through real registration and independent fresh-browser OTP login.

Correction: retain the original account/session UUID pair. JWT payload parsing supplies only unverified, fail-closed client binding metadata; Django signature/claim/live-state validation and `/me` remain authoritative. Both expired-proof renewal and retry compare the original session UUID before any logout authority is used. No credential, profile, role/completion authority or browser persistence is introduced. `green-review-same-account-session-browser.json` passed expired proof, ordinary retry and continued independent same-account session usability. Standard restoration also rejects an unexpected known session change; a full reload without a prior binding still restores its current valid cookie.

## Final focused recheck — /root/p1010_session_fix_recheck

The fresh reviewer confirmed that both renewal paths now pass the original session UUID, failures retain only the binding while credentials/private state clear, and same-account session B is rejected. Explicit cookie-only cleanup remains a separate browser-context action. **No concrete new correctness/security issue** was found within this fix. This was source inspection, not independent retesting.

Outcome by axis: original Spec2Medium corrected; original Standards1Medium (same lock issue) corrected,1optional smell retained; focused recheck1additional Medium corrected and final focused source recheck clear. There are3unique corrected Medium issues, not4. Final cumulative browser/TLS results are recorded in the main verification README; source review alone does not establish Phase1 or professor acceptance.

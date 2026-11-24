# P1-022 independent review and corrections

2026-11-23. Fresh native Codex Spec/Standards reviewers inspected source against the verified P1-021 uncommitted archive SHA256 `df159bf96cd094abff8064016bc76dc967f3f1ee8f3903f38f3526d762dbf9c1`. Original nonempty comparison and hash are retained in review-source.diff/review-fixed-point.json. No Git mutation. Reviewers read source/evidence only; no independent test rerun or secret/runtime access.

## Standards

**0 hard documented-standard violations;1Low heuristic.** Possible Mysterious Name: currentEmail/email/otherEmail locals now held canonical phone numbers in public-session-coordination, restoration-identity and public-logout browser assertions. Rename to currentPhone/phone/otherPhone. The reviewer otherwise found substantive session/security assertions preserved, historical email worker fixtures separated, Admin read-only permissions retained and complete/no-replacement atomic source-manifest publication.

Resolution: those locals renamed. TypeScript passed after correction. This was a code-review skill heuristic, not an invented repository prohibition. No independent correction re-review is claimed.

## Spec

**1P2 evidence-privacy finding.** requirePhoneDemo did not enforce PLAYWRIGHT_NO_COPY_PROMPT=1; shared post-submit registration/login helpers could fail while real OTP DOM remained. Installed Playwright can collect an accessibility page snapshot independently of trace settings. This reachable capture path violates approved CP1-01 boundary6/P1-NFR-07. No actual leak was claimed. The executed12-test run already set that environment flag and used cleanup hooks; its retained runner had no quoted8digit/JWT shape.

Resolution: require disabled automatic page snapshots before any synthetic challenge, enforce it in the earlier integrated registration suite too, and wrap shared registration/login failure paths to clear private DOM, navigate away from pending components and throw only a generic safe error. Three real browser guard regressions failed before these changes and passed afterward (12.8s). The latter two deliberately stub transport with the public dummy00000000 and invalid verification; these are privacy tests, NOT real authentication evidence. No real OTP was issued by those stubs. Existing genuine12-case phone/session evidence remains separately identified. TypeScript passed. No server/session security was relaxed or changed; no independent fix retest claimed.

## Outcome and scope

Standards1Low corrected; Spec1P2 corrected with red/green evidence; no unresolved confirmed finding remains within this scoped review. Independent reviews do not establish cumulative acceptance. P1-023 still requires whole-candidate TLS/Admin/browser/demo/academic evidence, followed by018human review and019reconciliation. EXT-01/02 remain unresolved.

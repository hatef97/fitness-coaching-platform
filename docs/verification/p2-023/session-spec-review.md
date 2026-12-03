# P2-023 focused independent Spec review

Reviewed 2026-12-03 against baseline/HEAD `5e8122fd24a3f8f27282d4d0df48d76aab70f390`: `git diff 5e8122fd24a3f8f27282d4d0df48d76aab70f390 -- frontend/src/features/auth tests/e2e`, plus the two untracked browser specs below. No commits intervene. This is an independent source review of the session correction/test harness, not final P2-023 or 98-set acceptance. No tests were executed by this reviewer.

**Findings: none within the reviewed scope.**

The Phase1 v0.1.3 contract requires authenticated public visitors to redirect and states: “Controlled browser failure fixtures must be labeled separately from genuine integrated success paths.” The explicit failed-refresh fixture is labeled, removed after arrangement, and leaves actual OTP verification, session mutation and protected responses real. The ordinary-entry regression separately preserves the authenticated redirect.

P2-AC-083 requires that “an identity/session change prevents stale protected responses from restoring old data.” Logout intent clears memory/generation through the existing identity boundary; the public guard also invalidates its outstanding redirect check and does not automatically refresh on that signal. Authenticated-peer notifications still restore through the existing provider. Inspection of provider/session consumers found no new duplicate store, persistent credentials, CSRF bypass or backend authorization change (AC071/075/077; approved CP2-01 preserves Phase1 protections).

The accessibility addition contributes two real forms, viewport/zoom reflow, focus, reduced-motion and button contrast evidence. It does not alone establish all AC084 journeys/error associations. Existing failed receipts remain explicitly failed; the inspected logout-intent report records four passes/one failure before the whitelist update. Final affected reruns and clause reconciliation remain delivery work, not findings against this bounded correction.

Exact reviewed SHA-256 identities:

| File | SHA-256 |
| --- | --- |
| `frontend/src/features/auth/PublicRouteGuard.tsx` | `24f6a842e37c959f573447818b58869de9ed5a69476a912f35912b92e6f3ff3a` |
| `frontend/src/features/auth/publicSession.ts` | `0d5444b4e4b493ba90acb11425f310b2c75fe5a70208e82ca509cc1ae59b9c48` |
| `tests/e2e/auth-navigation.spec.ts` | `8f8d1767da9f547855ec03fd89f8e76c5790be78a8442b34818884c3967d93d9` |
| `tests/e2e/public-session-coordination.spec.ts` | `2b491cc339a7ebfb5c0cf4d876815e4db1ea946270168b7e9a149fdd6986958e` |
| `tests/e2e/phone-demo-entry-continuity.spec.ts` | `96d75e1bcb28bcb35d5660fcd456b1c2d29483d429882b5d3a58ecb07ee5511c` |
| `tests/e2e/phase2-accessibility.spec.ts` | `e10566e4cd3bf63bee10ec73350a6264c2debe59bca4cba11d3e44469003291e` |

# P2-023 session correction: independent Standards review

Reviewed 2026-12-03. Baseline and HEAD: `5e8122fd24a3f8f27282d4d0df48d76aab70f390`; no intervening commits. Scope: working-tree `git diff 5e8122fd24a3f8f27282d4d0df48d76aab70f390 -- frontend/src/features/auth tests/e2e`, plus the two new browser specifications below.

Standards: root AGENTS.md; PROJECT_RULES; approved development workflow; Phase1 retrospective R05/R06/R08; approved v0.1.3 authentication-navigation contract; installed code-review skill, including its complete twelve-smell baseline. No separate CODING_STANDARDS.md or CONTRIBUTING.md was found. Tool-enforced formatting/type points were excluded.

## Findings

**Hard issues: 0. Optional suggestions: 0.**

The correction preserves the existing AuthProvider/publicSession ownership and generation checks. Distinct nonsecret logout notifications invalidate obsolete public-route checks without automatically restoring a late authentication response. Backend authority, memory-only capabilities and existing cookie/session safeguards remain intact in the inspected change.

The four guest-form fixtures explicitly label their synthetic failed restoration, remove routing controls in `finally`, and retain real issuance, verification and protected-resource requests. The separate continuity test exercises genuine authenticated public entry. Screenshot output can use a new evidence directory. The accessibility harness reuses guarded isolated sessions and checks observable rendering/focus/contrast behavior. No proportionate baseline smell warrants extraction or added abstraction here.

## Reviewed source identity

SHA256 of the inspected working-tree bytes:

| File | SHA256 |
| --- | --- |
| `frontend/src/features/auth/PublicRouteGuard.tsx` | `24f6a842e37c959f573447818b58869de9ed5a69476a912f35912b92e6f3ff3a` |
| `frontend/src/features/auth/publicSession.ts` | `0d5444b4e4b493ba90acb11425f310b2c75fe5a70208e82ca509cc1ae59b9c48` |
| `tests/e2e/auth-navigation.spec.ts` | `8f8d1767da9f547855ec03fd89f8e76c5790be78a8442b34818884c3967d93d9` |
| `tests/e2e/public-session-coordination.spec.ts` | `2b491cc339a7ebfb5c0cf4d876815e4db1ea946270168b7e9a149fdd6986958e` |
| `tests/e2e/phase2-accessibility.spec.ts` (new) | `e10566e4cd3bf63bee10ec73350a6264c2debe59bca4cba11d3e44469003291e` |
| `tests/e2e/phone-demo-entry-continuity.spec.ts` (new) | `96d75e1bcb28bcb35d5660fcd456b1c2d29483d429882b5d3a58ecb07ee5511c` |

Source review only: no tests executed, services changed or application files edited. This is the session correction/harness Standards result; it does not approve pending 98-AC reconciliation or establish ticket/phase completion.

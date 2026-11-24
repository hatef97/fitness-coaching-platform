# Session coordination and failure behavior — P1-011

This completes the approved VS-04 lifecycle contribution, subject to the actual [verification record](../verification/p1-011/README.md). No refresh rotation/reuse detection, Redis active-session authority, logout-all-devices, persistent cross-tab token cache or cancellation of already-authorized work is introduced. P1-010's account/session-bound logout and explicit current-browser cleanup contracts remain unchanged. Phase1/academic acceptance remains separate; EXT-01/02 are unresolved.

## Coordination and ordering

The browser module owns memory-only access capability, current account/session binding and a monotonically changing authentication generation. BroadcastChannel emits only `identity-changed` or `signed-out` strings; no JWT, opaque refresh credential, OTP, email or account/session UUID is broadcast. Same-browser tabs share the narrow HttpOnly refresh cookie. Truly independent browser/device contexts retain separate sessions, including separate sessions for the same account.

Identity invalidation clears capability/account/session state and releases the current refresh-promise slot. Each restore attempt retains its captured generation. Its finalizer clears the shared slot only if it still owns it, so an older response cannot erase a newer generation's pending coordination. Multiple callers for the current generation still share one promise. A fresh view may restore from the current valid cookie before an older held response returns; the older response cannot adopt identity or reset the newer slot.

Temporary refresh used during account logout binds both original account and session UUIDs, without installing authenticated UI/capability. Client JWT parsing provides only fail-closed binding metadata; server signature/claim/current PostgreSQL state and owned-account retrieval remain authoritative. Notifications do not establish permission or imply server revocation. Only a confirmed204logout emits `signed-out`.

## Accepted race outcomes

| Order/context | Required outcome | Verification contribution |
| --- | --- | --- |
| Refresh locks Session before logout | Refresh may return bounded access; following logout revokes it immediately for all later authorization | Existing actual HTTP/independent PostgreSQL connection tests in010, reused in011regression |
| Logout locks Session before refresh | Refresh rejects; no new credential/cookie, row recreation or revocation reset | Same supported API/PostgreSQL seam |
| Profile write locks Session/User before logout | The write may commit; logout then revokes access. Its late response cannot restore UI or navigate back into the old account | PostgreSQL ordering plus real held PATCH browser response and fresh independent login observing the persisted name |
| Logout commits before profile write obtains the Session lock | Write rejects, persisted name stays unchanged | Actual HTTP/PostgreSQL ordering test |
| Read authorized before revocation | It may return200; new authorization fails. A held old response is discarded after client generation changes | Real held owned-read response followed by logout |
| Known conflicting logout proofs | Reject both-proof mismatch, revoke neither; deterministic row ordering avoids reversed-proof deadlock | Reused010concurrent actual HTTP proof tests |
| Same-browser replacement | Old Session access/refresh fail; peer tabs clear private state and restore current cookie only through server checks | D18 baseline plus011fresh-generation and peer cases |
| Independent session, including same account | Logout/replacement of A does not end independent B | Actual independent browser login and PostgreSQL/API cases |
| Authentication completed, response body held while peer requests logout | Client generation prevents stale adoption. Conflicting current/old proofs do not silently revoke another session; explicit browser-context cleanup may close the completed current context | Actual valid login, held body, peer intent, API denials and explicit cleanup |

The held authentication test uses `route.fetch()` then holds delivery of the response body. It does not claim exact wire-level Set-Cookie arrival ordering. A completed server authentication is not retroactively canceled because its UI confirmation was lost. Old revoked sessions never become active again. Already-authorized reads/writes may finish only under the documented order; this does not authorize future work after revocation.

## Bounded availability and truthful failure

A shared15-second AbortController helper supplies availability budgets; these are implementation policies, not authorization lifetimes or performance SLAs. OTP request and verification cover CSRF acquisition, request/body processing and, for verification, Web Lock acquisition. The lock receives the abort signal. A timeout returns a usable form without an automatic resend or OTP-mutation retry. Profile updates separately bound their CSRF bootstrap before the existing bounded authorized mutation; no PATCH is sent if bootstrap fails. Server UTC, approved OTP limits, five-minute access and24-hour absolute session expiry remain unchanged.

A known400/403/429verification rejection leaves the existing session and peer private state untouched. Transport loss or a service failure may follow a committed authentication, so the current generation conservatively clears local and peer cached identity. It sends only `identity-changed`, never a false `signed-out` confirmation, and does not attempt to undo server work. A stale failure from an older generation cannot clear a newly adopted identity.

PostgreSQL is the session/User authority on every relevant request. Missing/revoked/ineligible/unverifiable state fails closed. Redis is required for OTP throttling/delivery controls, not as a cache of active public sessions: an unavailable OTP limiter blocks new OTP requests503 while an independently valid PostgreSQL-backed access/refresh flow remains valid. This is not a limiter bypass; no new OTP request is authorized without its required limiter.

```mermaid
flowchart TD
  A[Receive nonsecret identity change] --> B[Advance generation and clear private capability]
  B --> C[Release old refresh slot]
  C --> D[New view restores current scoped cookie]
  D --> E[One refresh promise for current generation]
  E --> F[Backend validates Session and User]
  F --> G{Generation and known binding still match?}
  G -->|Yes| H[Adopt owned current account]
  G -->|No| I[Discard old response]
  E --> J[Attempt completes]
  J --> K[Clear slot only if attempt still owns it]
```

Use-case contribution: public users coordinate the current browser context safely across tabs, retry bounded unavailable operations, retain independent device sessions and do not mistake unconfirmed work for confirmed logout. No physical table or API route is added. Full academic diagrams/SRS/report/demo/release work remains in the subsequent delivery tickets.

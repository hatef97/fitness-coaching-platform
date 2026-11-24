# Public session restoration (P1-009)

Implementation contribution to VS-03; acceptance remains subject to the actual [verification record](../verification/p1-009/README.md). The approved technical-plan contract and D18 verification routes are unchanged. No migration, dependency, session rotation, reuse detection, sliding lifetime or private SSR/BFF is introduced.

## Authority and lifecycle

`POST /api/v1/auth/session/refresh/` requires the existing opaque HttpOnly cookie and Django CSRF proof. An empty JSON object is accepted; client-supplied refresh/access/session fields are rejected. Bearer authorization alone is not refresh proof. The operation locks the matching PostgreSQL PublicSession, then its current User. Missing/revoked/expired/inactive/non-public/profile-ineligible identities return401 `SESSION_INVALID`; unavailable database/signing material returns503. Incomplete valid public accounts may refresh without gaining dashboard access.

Success returns only `{access_token, token_type: "Bearer", expires_in}`. JWT expiry is capped at five minutes and the original absolute session expiry. Refresh writes no row, sets no refresh cookie and preserves the credential/digest and original expiry. Session revocation remains authoritative on every subsequent authenticated request, including an access response minted before replacement but received afterward. The shared lock orders refresh and D18 replacement; final HTTP logout/race implementation belongs to P1-010/011.

The approved Q27-A trade-off remains explicit: someone who copies a live refresh credential can reuse it until expiry or revocation. This design has no automatic theft/reuse detection and makes no OAuth public-client conformance claim. Reassess before public production with sensitive later-phase data. Memory-only access does not remove XSS risk.

## Browser state and request behavior

A client-only React Context/reducer mounts on protected views. It represents bootstrapping, anonymous, authenticated incomplete/complete and unavailable states; signing-out belongs to P1-010. Access capability and known account identity remain in private module memory. No private account/JWT is serialized into Server Component props, browser persistent storage, URL parameters or BroadcastChannel messages.

After reload the browser obtains masked CSRF material, posts cookie refresh and reads `/api/v1/me/` with the temporary Bearer capability. The capability is installed only after a valid current-account response and unchanged authentication generation. Backend role/completion determine navigation. Invalid restoration leads to sign-in; unavailable state hides account data and offers an explicit retry. A peer identity notification clears private state. A late response cannot install capability across a generation or known-account mismatch.

Overlapping requests share one per-tab refresh promise. `ACCESS_TOKEN_EXPIRED` permits one refresh and one replay; a token already replaced by another caller avoids a second refresh. Terminal401 ends local authentication. `PROFILE_INCOMPLETE` routes to completion; a role rejection grants no extra permission. Only refresh may reacquire CSRF proof once on `CSRF_FAILED`; unrelated failed mutations are not blindly retried. Profile mutations bind their expected account before replay, preventing an old form from editing a replacement account.

Network operations use a15-second AbortController budget as an availability implementation policy. Browser clocks never authorize a request or extend a session. A restoration budget includes CSRF reacquisition and current-account retrieval; a protected retry has its own bounded request budget. There is no automatic unlimited polling/retry.

```mermaid
flowchart TD
  A[Open protected client view] --> B[Acquire masked CSRF]
  B --> C[POST cookie refresh]
  C -->|CSRF_FAILED once| B
  C -->|Invalid session| D[Clear private display and sign in]
  C -->|Unavailable| E[Hide private display and offer retry]
  C -->|Valid bounded access| F[GET owned current account]
  F --> G{Generation and account still match?}
  G -->|No| H[Discard stale response]
  G -->|Yes| I{Backend profile complete?}
  I -->|No| J[Completion page]
  I -->|Yes| K[Backend-authorized matching dashboard]
```

Use-case contribution: a returning Athlete/Coach resumes their own account without another OTP during a valid fixed session; an incomplete account continues completion; an invalid session signs in again. No new business-domain entity or physical table is added. Local TLS verification uses a guarded test database and private test CA, separately from production configuration.

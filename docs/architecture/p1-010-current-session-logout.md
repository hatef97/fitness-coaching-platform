# Current public session logout — P1-010

Approved scope: P1-FR-12/13/14/30 and P1-NFR-02/04/07. Implementation status and actual test/review outcomes are in [verification](../verification/p1-010/README.md); this document does not establish Phase1 or academic acceptance. No new table/migration, authentication method, refresh rotation, reuse detection, logout-all-devices or retroactive cancellation guarantee is introduced.

## Backend contract

`POST /api/v1/auth/session/logout/` accepts an empty JSON object, the existing scoped HttpOnly refresh cookie or a signed Bearer access credential, and Django CSRF proof. It does not accept a client session/User UUID, refresh token or access token in JSON. The shared credential validator enforces the same HS256 allowlist, issuer/audience, required claims, types, UUIDs, five-minute cap and expiry/leeway as ordinary public authentication. That validator establishes only a signed identity; normal account APIs still require live PostgreSQL Session/User eligibility on every request.

Logout resolves the opaque cookie digest and signed session/subject reference under PostgreSQL row locks. When two known rows are involved, locks are taken in UUID order to avoid reversed-proof deadlocks. Distinct known cookie/Bearer proofs return403 `SESSION_PROOF_CONFLICT`; neither row nor cookie is changed. No supplied identity string grants authority. A live Bearer target also rechecks its locked current User eligibility. Cookie proof can close its own identified ended context without conferring read/write/refresh permission.

The identified session is marked revoked atomically and committed before204. Its original UUID/digest/creation/absolute expiry remain unchanged. Repeating valid proof for the same ended row has no additional row effect; a Bearer must still pass signature/standard-claim/expiry checks. A known ended opaque cookie can be explicitly cleared even after the access credential expires. Missing/unrecognized/unverifiable proof returns401/503 rather than claiming success. CSRF/origin rejection returns403 before mutation; strict body validation returns400.

Only confirmed204 deletes the refresh cookie, using the unchanged name, host-only domain, `/api/v1/auth/session/` Path, HttpOnly, Strict and deployed Secure attributes, with an empty value and Max-Age0. Authentication/session responses remain no-store. No Administrator cookie, independent public session or account/profile is deleted.

Refresh and profile mutation use the same Session-before-User ordering. Refresh first may issue a JWT that immediately becomes unusable after the following logout; logout first makes refresh fail. Profile mutation first may commit before logout; mutation following revocation fails. Already-authorized reads may finish. No operation recreates a revoked row, clears revocation or slides expiry. Public JWTs/cookies do not grant Administrator access.

## Browser contract and failure handling

The protected view's Context/reducer enters `signing_out` and hides account data. The module clears its access credential, account projection and generation before waiting for browser coordination or a network response. A local `identity-changed` notification makes no claim of server revocation; `signed-out` is broadcast only after204. Notifications contain no token, email or secret. Navigation to sign-in follows confirmed server success only.

The15-second availability budget includes Web Lock acquisition and all logout network work; its abort signal also cancels a queued lock request. A stalled peer operation produces retryable unavailable state instead of permanently disabling the control. Django/PostgreSQL UTC time, not browser clocks, controls authorization.

Refresh/logout may reacquire CSRF once. Expired access permits one temporary refresh plus current-account check, and one logout replay; the returned capability is never installed into authenticated UI/module state during logout. The account and session UUIDs must match the intended identity and the generation must remain unchanged. Combined permitted CSRF/expiry recovery is bounded; arbitrary failures are not replayed automatically. Unconfirmed failures explicitly say server logout was not confirmed and keep private content hidden.

A failed account logout retains only a private pending account/session UUID pair, without credentials or profile data. The session UUID is parsed only as fail-closed binding metadata from the JWT; Django signature, claim and live-state checks remain authoritative. Ordinary retries preserve both identities; with cleared capability they first obtain temporary proof for the same account. A switched cookie cannot silently retarget the retry. Confirmed logout or a newly adopted authenticated identity clears the pending intent.

An explicitly separate sign-in control, “خروج از نشست قبلی”, closes the current browser cookie context. It is useful when a successful response was lost and a revoked cookie remains, as described by D18. This deliberate action may abandon an old account-specific intent; it still requires the existing cookie proof and CSRF and uses the same backend logout. It grants no authentication/recovery alternative or permission bypass. After confirmation it reloads sign-in, discarding old in-memory OTP challenge context; request cooldowns/limits still apply.

```mermaid
flowchart TD
  A[Public user requests logout] --> B[Hide private view and clear local capability]
  B --> C[Preserve intended account and session IDs only]
  C --> D[Acquire browser lock within abort budget]
  D --> E[Acquire CSRF and POST current proofs]
  E --> F{Locked backend proof resolution}
  F -->|Conflicting identities| G[Reject and preserve both sessions]
  F -->|Valid identified session| H[Commit revocation]
  H --> I[204 and exact cookie deletion]
  I --> J[Notify signed out and navigate to sign-in]
  E -->|CSRF rejection once| E
  E -->|Expired access once| K[Temporary refresh and matching identity check]
  K --> E
  E -->|Unavailable or invalid| L[No success claim; hide content; retain retry binding]
  D -->|Timeout| L
```

Use-case contribution: an Athlete/Coach ends only the current public session; a user with an ended browser cookie explicitly closes that context before a new OTP flow. Administrator logout remains its separate Django password/MFA session flow. Physical ERD is unchanged: revocation uses the existing PublicSession row. Complete cross-tab/lost-response/PATCH matrices remain P1-011; the [verification record](../verification/p1-010/README.md) distinguishes executed checks from pending work and review corrections.

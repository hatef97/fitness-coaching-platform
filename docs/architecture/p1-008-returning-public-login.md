# P1-008 returning public authentication

Approved P1-FR-10 and D18 are implemented; verification and completion status
are recorded in [the evidence record](../verification/p1-008/README.md).
All 44 requirement IDs/mappings and the approved requirements remain unchanged.
EXT-01/EXT-02 remain unresolved; Phase 1 is incomplete.

`POST /api/v1/auth/session/login/verify/` accepts only `challenge_id` and
eight-digit `code`, normalizing Persian/Arabic digits. It returns HTTP200 with
the existing authentication/account representation and a separate HttpOnly
refresh cookie. Registration remains a separate HTTP201 operation. The old
`/api/v1/auth/login/verify/` URL is absent. Django CSRF is required and rotated
on successful authentication. Both verification purposes share the approved
30/15m trusted-IP ceiling, including malformed attempts.

The transaction locks previous cookie-identified Session, LOGIN challenge and
the bound User in that order. It rechecks terminal state, five-minute expiry,
five failures, HMAC context/code, current email, active public category, unusable
password, verified email and exactly the matching role profile. It never creates
a User/profile or rewrites identity, name, completion or Coach verification.
Wrong/inapplicable attempts commit the security counter; all failures return the
generic error and issue no cookie. Storage/key/control outages fail closed.

Success creates a new absolute24h session and consumes the challenge in the
same transaction that revokes the previous live cookie-identified session.
Other sessions remain valid. A revoked stale cookie cannot consume an OTP or
establish another replacement; a fresh independent context may use that still
valid code. Old JWTs fail PostgreSQL-authoritative authorization immediately.
No operation clears revocation or extends expiry. Cookie Path remains
`/api/v1/auth/session/`, host-only, HttpOnly, Strict and Secure in deployed mode.
Q27-A remains non-rotating without reuse detection. Refresh/logout HTTP and
their actual race tests belong to P1-009/010.

The shared verification component uses memory-only challenge/access state,
fresh CSRF proof, optional Web Locks and the existing generation/BroadcastChannel
guards. It navigates using backend completion and role: incomplete users reach
completion, complete users their own dashboard. Peer identity changes discard
stale responses. Server-side revocation remains authoritative even if an older
response later overwrites a cookie. A retained revoked cookie fails closed;
restoration/logout recovery remains the following tickets' responsibility.

Persian sign-in guidance explains that mailbox access is required for fresh
login, the excluded alternate recovery/email reassignment options, permitted
use of a still-valid session, and continuing privacy/deletion/revocation duties.
Reading that guidance or a denied login does not clear current access memory.

```mermaid
flowchart TD
    A[Existing Athlete or Coach] --> B[Request separate LOGIN email]
    B --> C[Generic request acceptance]
    C --> D[Enter emailed OTP with Django CSRF]
    D --> E{Current bound identity, code and browser proof valid?}
    E -- No --> F[Generic denial; preserve prior session]
    E -- Yes --> G[Atomically consume code, create session, revoke prior browser session]
    G --> H{Persisted display name complete?}
    H -- No --> I[Restricted owned profile completion]
    H -- Yes --> J[Backend-authorized matching dashboard]
```

Use-case contribution: public users authenticate from a new browser while
preserving their existing identity/profile; administrators use their separate
password/MFA flow. Mailbox loss has guidance, no alternate recovery use case.
No migration/schema or dependency change is introduced by this ticket.

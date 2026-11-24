# P1-006 registration implementation — incomplete

Status on2026-11-22: **complete within P1-006 scope**, after the approved D18 route amendment, independent review/correction and actual regressions. See [D18 evidence](../verification/p1-006/d18.md). Phase1 remains incomplete.

Fresh registration verification locks its challenge, rechecks purpose, terminal
state, expiry, bound role/eligibility and HMAC, then creates User, matching profile
and a first public session in a transaction. A nested savepoint contains an email
uniqueness race. Existing identities are never signed in or overwritten. Durable
wrong-code counters commit before a generic failure; the fifth invalidates the
challenge. A real Redis 30/15m IP ceiling is charged before JSON parsing.
Persian/Arabic digits normalize to ASCII strings without dropping leading zeros.

Only three tables are added by accounts.0004/public_auth.0002: AthleteProfile,
CoachProfile and PublicSession. Profiles have UUID PK/unique User FK/creation time;
Coach credential verification defaults false. Session has UUID PK, User FK, unique
SHA-256 refresh digest, UTC creation/expiry/revocation; expiry must follow creation.
Cross-table profile/category consistency is enforced by creation and request
authorization, not a fictitious cross-table CHECK. The guarded rehearsal and
development schema were migrated additively. Other runtime environments remain
at P1-005; no existing user data was reset. Development's pre-migration dump is
outside the repo and indexed in verification/p1-006/development-backup.json.

Five-minute access JWTs use locked PyJWT 2.15.1 with HS256 fixed by application
configuration, independent mounted random signing material, issuer/audience and
required sub/sid/iat/exp/jti/type. UUID/type/time-shape checks supplement library
validation; each protected request reads live PostgreSQL session and User/profile
eligibility. Storage/key failure is 503 without account data. Session lifetime is
24h absolute; refresh is random 256-bit, only its digest stored. The current local
cookie is host-only HttpOnly/SameSite=Strict at `/api/v1/auth/session/`; production
uses Secure and `__Secure-fcp_refresh`. No rotation/reuse-detection is claimed.
Library API reference: [PyJWT validation](https://pyjwt.readthedocs.io/en/stable/api.html).

The implemented public routes follow approved §10.2: registration verify (201),
own `/api/v1/me/`, and deny-only role dashboard boundaries. The authenticated
representation follows §10.1 (`access_token`, `token_type`, `expires_in`, `account`),
including nested `profile.display_name` and Coach-only `coach_verification_status`.
All account responses are private/no-store. No other-user selector, profile write,
ordinary dashboard content, login verification, refresh or logout is delivered.

The Persian registration page retains challenge context in component memory,
accepts an eight-digit text code and navigates with client routing to restricted
completion. A module value holds access in memory only; it cannot survive reload.
The completion screen reads the real own account API. Every unsafe request obtains
fresh Django CSRF proof. Successful authentication rotates Django's CSRF secret;
an optional subsequent bootstrap outage no longer masks committed success. The
safe own-account GET does not need CSRF proof. D18 locks the presented previous cookie session before the challenge and revokes it atomically with replacement. Peer tabs clear stale identities through secret-free notifications; generation checks discard late responses. Restoration remains009.

```mermaid
flowchart TD
  A[Guest requests role-bound registration code] --> B[Real local email]
  B --> C[Persian verification form]
  C --> D[CSRF and shared verification limit]
  D --> E[Lock cookie session then recheck challenge]
  E --> F{Valid and eligible?}
  F -- No --> G[Commit failure count and generic denial]
  F -- Yes --> H[Atomic User + profile + replacement session + prior revocation + consumption]
  H --> I[Access in memory and HttpOnly refresh cookie]
  I --> J[Read own account on restricted completion]
  J --> K[Ordinary dashboard denied]
  I --> L[Notify peer tabs and discard stale responses]
```

Use case contribution: a Guest becomes one incomplete Athlete or unverified Coach
after successful email verification; that public actor can read only its real
basic account through the implemented protected interface. Editing/completion is
P1-007, login P1-008, restoration P1-009 and logout P1-010. Formal acceptance remains
pending. EXT-01/EXT-02 remain unresolved.

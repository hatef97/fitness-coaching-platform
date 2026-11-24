# Returning Administrator authentication and restricted accounts

P1-013 is implemented and verified within scope. It extends the actual
[controlled enrollment](p1-012-administrator-enrollment.md), retains Django auth,
sessions and django-otp, and introduces no new database table or dependency.
Recovery-code authentication and operator resets remain P1-014/P1-015.

Returning login always starts with the dedicated Administrator password, creates
a fresh five-minute partial session and requires a current authenticator step.
Enrollment and previous logins consume their accepted timestep; replay is rejected
across independent sessions. Successful authentication records `factor=totp`,
cycles the session key and applies the full gate. No remembered-device/password-only
bypass exists. Public OTP/JWT/refresh credentials do not authorize Administration;
an Admin cookie does not authenticate public APIs, which require their own Bearer.

The authentication service owns User → Device locking and the transaction spanning
TOTP step/throttle state and the `ADMIN_TOTP_LOGIN` audit outcome. An unavailable
audit cannot consume a successful step or establish privilege. Successful events
record the authenticated Administrator actor; rejected factors record only the
known partial-session target and a bounded reason, never a code. No audit dashboard
or raw factor model is registered. Database/key/limiter unavailability fails closed;
relevant password/factor/gate paths return a generic Persian503.

The full gate checks current category/activity/staff state, Django permission,
password-session hash, security/MFA epochs, confirmed owner-bound encrypted Device,
password timestamp and activity timestamp on every privileged or auxiliary request.
Server limits are30 minutes idle and eight hours absolute from password verification;
the partial state lasts five minutes. A cookie's existence is not authorization.
Password attempts are limited to five per canonical account/15 minutes and20 per
trusted client IP/15 minutes, including missing identities. Factors share five
attempts per partial session/device/five minutes and20 per IP/15 minutes, with
django-otp throttling as well. Actual trusted-proxy validation is retained.

Only `accounts.User` is registered in the secure AdminSite. Its read-only projection
contains identifier, registered email, role, display name, active state, email
verification and creation/update times. It exposes no password hash, permission
editor, staff/superuser editor, epoch, reset, grant, QR or recovery material.
Add/change/delete permissions and bulk actions are disabled even for a superuser.
Query filters are explicitly limited to the visible category/activity controls;
Django's permissive local-field lookup default is overridden to prevent a hidden
hash/flag/epoch oracle. Email/identifier output is escaped and isolated LTR.
Coach verification approval and all later business workflows remain excluded.

`/admin/api-schema/` and `/admin/api-docs/` pass through the same AdminSite verified
permission wrapper. Their schema describes the actual public API, whose adapters
still use Bearer credentials; showing documentation grants no API session fallback.
Deployed `/api/docs/` and `/api/schema/` remain absent. All Administration/session
responses are private/no-store. Deployed cookies remain Secure/HttpOnly/Strict
and `/admin/` scoped; local HTTP is an explicit development/test exception.

```mermaid
flowchart TD
  P[Dedicated Administrator password and CSRF] --> L[Shared Redis password limits]
  L --> S[Fresh restricted five-minute session]
  S --> T[Authenticator and CSRF plus shared factor limits]
  T --> A[Atomic User and Device locks: current epochs, replay check, audit]
  A -->|accepted| V[Fresh verified session with TOTP factor]
  A -->|rejected or unavailable| D[No privilege]
  V --> G[Per-request MFA lifetime and permission gate]
  G --> R[Read-only accounts and protected API documentation]
  G -->|stale expired revoked or ineligible| D
  R --> O[CSRF POST logout removes current Django session]
```

Use cases contributed: returning Administrator signs in with two factors; authorized
Administrator views limited account/status data and API documentation; Administrator
signs out. No mutation or password-only privileged use case is introduced.
Actual evidence, source identity and remaining limitations belong to the
[verification checkpoint](../verification/p1-013/README.md). EXT-01/EXT-02 and all
unfinished cumulative academic gates remain visible.

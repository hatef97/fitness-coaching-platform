# Administrator emergency authentication — P1-014

The approved password and TOTP framework remains the only Administrator session mechanism. An unused emergency code substitutes for the second factor after a successful password login; it is not a reset, passwordless login or public-account recovery. Returning public OTP and Q27-A session policies remain separate.

## Interface and lifecycle

`GET /admin/security/verify/?factor=recovery` displays the existing Persian RTL verification template in emergency mode only for an eligible password-authenticated partial session. `POST /admin/security/verify/` accepts `factor=recovery`, `code` and Django CSRF proof. Omitted `factor` preserves TOTP mode; unsupported factor/payload fields deny access. The masked recovery input accepts the exact generated format:32lowercase hexadecimal characters,128random bits. Error feedback is associated with the field; the form never echoes the submitted code.

Initial enrollment still creates ten independent codes and presents them once in its original protected response. PostgreSQL stores only subject/MFA-version-bound HMAC-SHA-256 digests under the separately mounted recovery pepper. No new table, migration, redisplay or regeneration route exists. Lost codes require the approved controlled operator procedure, implemented separately in015.

## Authoritative transaction and gate

The factor service locks **User → confirmed current-version Device → matching unused/unrevoked Code**. It rechecks password-partial-session age, account eligibility and both epochs using the locked User. Required MFA decryption and recovery-pepper availability fail closed. The existing django-otp device backoff applies alongside the shared per-partial-session, per-account and IP Redis limits. New partial sessions cannot bypass the account/IP limits.

On success, consumption timestamp, device throttle/last-use update and secret-free `ADMIN_RECOVERY_LOGIN/SUCCESS` audit insert commit atomically. The audit records the actual Administrator actor and target; no operator identity is invented. A rejected eligible attempt records DENIED without credential material. An audit/authoritative-code-store failure rolls consumption back. Lock order shares the User-first order with TOTP/enrollment and the approved future reset, preventing competing recovery attempts from both consuming one code. TOTP replay timestep is not advanced by recovery.

The view re-reads current epochs, cycles Django's session key, attaches the existing confirmed Device through django-otp, and records **factor=recovery**. This does not pretend that TOTP was supplied. Every privileged request still checks category, activity, password hash, epochs, device ownership/current version, verified state,30-minute idle/eight-hour absolute limits and the appropriate Django permission. Public JWTs/cookies never become Administrator authority; Administrator cookies never authorize public APIs. CSRF, no-store and deployed cookie protections are unchanged.

## Failure boundary

Factor consumption/audit commit precedes Django session persistence and network confirmation. A later session-save or response failure can spend one code without completing login; consumption is never reversed to make a failed response retry appear successful. The user can use another unused code after service recovery, or an authorized operator procedure if necessary. There is no guarantee that every failed HTTP response leaves the code unused. Database/secret/limiter uncertainty never confers privilege. New tests explicitly observe both pre-commit rollback and post-commit session-storage failure.

```mermaid
flowchart TD
  A[Valid password partial session and CSRF] --> B[Shared factor limits]
  B --> C[Lock current User then Device then Code]
  C --> D{Eligible, current, unused and available?}
  D -->|No| E[Deny without privilege]
  D -->|Yes| F[Consume and audit atomically]
  F --> G[Recheck epochs and establish existing Django verified session]
  G --> H{Session persistence succeeds?}
  H -->|No| I[Code remains spent; no privilege]
  H -->|Yes| J[Same permission-gated read-only administration]
```

This is the014use-case/activity contribution. It does not establish the complete SRS/diagram/report/demo delivery gates or resolve EXT-01/02. No academic acceptance or deployment is inferred.

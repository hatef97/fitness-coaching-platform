# Encrypted Administrator MFA gate (P1-003)

This is the reusable VS-00 feasibility integration, not the complete operator,
enrollment, recovery or returning-Administrator journey. Application Admin
requests remain denied by `FCP_ADMIN_LOGIN_ENABLED=False`. Only private automated
fixtures enable the real URLConf and create synthetic confirmed Devices.

## Integration and trust boundary

Django database sessions and the restricted `AdministratorBackend` establish the
password factor. Only active dedicated Administrator identities with consistent
staff/category/Argon2 state qualify. Public credentials do not authenticate this
backend. A five-minute partial session grants no privileged functionality.

`AdministratorGateMiddleware` protects the entire `/admin` namespace before URL
dispatch, including auxiliary and unknown routes. Login/logout and valid partial
MFA/enrollment requests have narrow exceptions. A verified session requires the
password timestamp, current security and MFA versions, confirmed owner-bound
Device, eight-hour absolute and thirty-minute idle limits. The OTP AdminSite also
requires `accounts.view_user` (or superuser permission); model permissions remain
necessary when read-only models are introduced in P1-012. There is no routed
default AdminSite or Device editing UI. Default password-change routes are removed;
controlled audited recovery is a later ticket.

The integration uses django-otp's middleware/session binding and OTPAdminSite.
Its default Device loader casts IDs to integers. A narrow middleware subclass
loads only this UUID Device and retains the upstream ownership/confirmation
checks. It does not accept arbitrary model labels or create parallel sessions.
The upstream `django_otp.verify_token` integer-ID loader is not this adapter's
verification entry point; use `AdminTOTPDevice.verify_token`.

## Device and secret protection

`AdminTOTPDevice.generate` is a trusted persistence interface for later controlled
enrollment, not public enrollment authorization. It creates an unconfirmed Device
with twenty cryptographically random bytes, encrypted with Fernet. The model has
no plaintext secret field. One Device per Administrator is enforced by a unique
constraint. The approved fixed parameters are six digits, thirty-second steps,
one adjacent step of tolerance and no drift learning. `django_otp.oath.TOTP`
performs verification. User then Device locks serialize accepted-step and library
throttle state. Replayed or stale-MFA-version codes cannot verify.

`ADMIN_MFA_KEY_FILE` names a restricted mounted Fernet key file; `key_id` identifies
the initial `admin-mfa-v1` envelope policy. No rotation workflow is introduced.
Missing/wrong key or damaged ciphertext fails closed, including already verified
sessions. `LIMITER_PEPPER_FILE` is a separate independent mounted random secret.
Neither secret is generated into application source or ordinary output. Tests
create private temporary keys, passwords and factors; none is demo provisioning.

The Redis Lua adapter charges rolling buckets atomically using Redis server time,
HMAC-derived subjects and expiring sorted sets. Password attempts use the approved
five/account and twenty/IP per fifteen minutes. Factor attempts use five/session
and five/Device per five minutes and twenty/IP per fifteen minutes. The library
also supplies exponential Device failure throttling. Unavailable Redis or pepper
denies new authentication; existing verified sessions retain PostgreSQL checks.
The isolated test Redis has AOF and `noeviction`, no published port and no access
to development/demo networks. AOF's ordinary restart-loss limitation remains.

All forms use Django CSRF. Auth POSTs and secret-bearing function frames carry
Django sensitive-data annotations so exception reports redact inputs and decrypted
material. A simulated database failure after verification exercises the reporter.
Responses are private/no-store, and templates escape untrusted values. No secret
presentation or QR screenshot is retained as evidence.

## Database and delivery boundaries

Only the new Device support table and framework Admin/session migrations were
introduced. PostgreSQL migration rehearsal adds them to the preceding schema;
normal development/demo/E2E databases remain unmigrated. The physical ERD references
actual introspection. Full provisioning/auditing/enrollment is P1-012, returning
login P1-013, and recovery P1-014/P1-015. Public authentication remains later work.

EXT-01 and EXT-02 remain unresolved. A feasible gate does not establish complete
P1-AC-21/22/23/28/34/37 acceptance or Phase 1/professor acceptance.

References: [approved technical plan](../specifications/phase-1-technical-plan.md),
[django-otp Device extension](https://django-otp-official.readthedocs.io/en/stable/extend.html),
[upstream TOTP implementation](https://django-otp-official.readthedocs.io/en/stable/_modules/django_otp/plugins/otp_totp/models.html).

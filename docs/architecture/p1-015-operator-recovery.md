# Controlled Administrator recovery — P1-015

Only explicitly authorized host/deployment operators may reset Administrator credentials. The existing operations profile authenticates a hidden credential against an Argon2-hashed, individually identified operator store and checks the requested action permission. Web/worker processes do not receive that store. Host/root operators remain in the trust base; this workflow does not defend against malicious host root.

## Commands and authority

`reset_admin_password --operator ID --target UUID --reason NONSECRET` accepts the replacement password twice through the existing fail-closed hidden-input helper. `reset_admin_mfa` uses the same bounded identity/action/reason interface and additionally requires `--grant-output NEW_PRIVATE_FILE`. Neither accepts password/token flags or a public request. Both display concrete target/action/reason and require exact confirmation before mutation. The operator must independently verify that the requested recovery is authorized for that target; a caller-supplied operator name is not proof.

The shared command adapter authenticates the operator, checks the exact permission, validates UUID/nonsecret reason, obtains action-specific input, confirms, and calls the matching service. Denial records distinguish an authenticated operator lacking permission from an unverified name claim. Failed actions record failure without secret material. Success auditing and account/factor changes share the authoritative PostgreSQL transaction. Audit storage failure fails closed and cannot leave a successful unaudited change.

Existing stores are never silently escalated. `scripts/prepare-operator.py` creates only a new exclusive private file with explicitly selected supported permissions and hidden strong-credential input. `infra/compose.operator-store.yaml` selects that file for the existing operations-only secret; it creates no service/port/web mount. The original provisioning-only setup/store remains unchanged. Configuration grants host operator authority, so only an authorized host operator may create/select a store. The new synthetic browser procedure uses a separate store and newly created targets, preserving original development/demo data and credentials.

## Transactions and lifecycle

All resets acquire the target **User** lock first, matching enrollment, TOTP and recovery-code verification. Account password/epoch mutation remains behind the accounts module; reset services own the transaction and associated MFA state. A public/wrong/missing target cannot become an Administrator. Resets do not change category, staff/superuser flags, permissions, email or activity; an inactive account does not become active.

| Operation | Password | Session security version | MFA version/material | Privilege afterward |
| --- | --- | --- | --- | --- |
| Password reset | Validated replacement Argon2 hash | Incremented | Version, Device and code/grant records preserved | Old verified/partial sessions deny; new password still requires current TOTP or an unused recovery code |
| MFA reset | Preserved | Incremented | Version incremented; old Device removed; old codes/grants revoked; new controlled15-minute256-bit grant | Old sessions/factors/grants deny; password-only session cannot access Admin; controlled new enrollment and verification required |

Django's password-session hash and the per-request epochs/device/permission/time gate invalidate old Administrator sessions without scanning/deleting the Django session table. Other accounts/public sessions are outside the target mutation. A factor accepted before reset may have committed consumption; reset does not undo that work. A factor checked after reset sees new epochs/revoked material and cannot confer old authority. A stale in-flight verification response cannot authorize future privileged requests after reset. No global public logout, reset endpoint or password-only bypass is introduced.

One shared private-grant boundary generates the approved digest/expiry, creates the file exclusively with restrictive mode, flushes/fsyncs and cleans only its own newly created output if the enclosing transaction/commit fails. Existing output remains untouched. Provisioning and MFA reset use the same boundary; the caller's database transaction stays inside the output context. Losing a successfully committed private grant later does not permit redisclosure; an authorized new recovery action is required. Output paths must be in a restricted host-owned directory. OS/host ACLs and operator verification remain operational responsibilities.

## Audit and finite verification

`RESET_ADMIN_PASSWORD` and `RESET_ADMIN_MFA` events contain target/reference, verified operator or clearly unverified claim, action, server timestamp and outcome, plus bounded nonsecret reason. They contain no credential/password/OTP/TOTP/recovery code/grant. Append-only runtime restrictions and the absence of an audit Admin editor remain unchanged. Operators cannot infer successful recovery from command exit alone: test actual old-session denial, correct factor behavior, mandatory enrollment and audit outcome.

```mermaid
flowchart TD
  A[Operator verifies recovery authorization and target] --> B[Operations-only hidden credential and action permission]
  B --> C[Validate and confirm UUID action nonsecret reason]
  C --> D[Lock Administrator User]
  D --> E{Approved reset}
  E -->|Password| F[Replace validated hash and advance session epoch]
  E -->|MFA| G[Advance both epochs and invalidate old factors/grants]
  G --> H[New exclusive private enrollment grant]
  F --> I[Atomic secret-free success audit]
  H --> I
  I --> J[Commit or rollback owned changes/output]
  J --> K[Old privileged sessions denied]
  K --> L[New password plus preserved factor, or controlled new enrollment]
```

Observed synchronized races cover both reset types versus recovery-code verification in both User-lock orders. Fresh preserved-TOTP and old-secret rejection are also exercised; no exhaustive enrollment/TOTP/reset interleaving claim is made. Independent review found no demonstrated Spec/security defect; optional duplicate command/output logic was consolidated and passed88 affected and467 full backend regressions. Core recovery browser flows passed in Chromium, Firefox and Linux WebKit. Exact outcomes and additional WebKit diagnostic limitations belong in verification/p1-015/README.md. This is a scoped Use Case/Activity/security contribution; EXT-01/02 and cumulative academic delivery remain unresolved/incomplete.

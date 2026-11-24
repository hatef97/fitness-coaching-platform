# Fitness Coaching Platform

The Persian RTL Next.js shell calls the real Django CSRF bootstrap through one
Caddy origin. P1-002 adds the custom identity schema and isolated PostgreSQL
verification. P1-003 adds a verified encrypted Device and reusable MFA gate under
private integration fixtures. Application administration stays denied until
controlled provisioning/enrollment is ready. P1-004 adds the real registration
request-to-email path. P1-005 adds login requests and delivery/abuse safeguards.
P1-006/007 provide verified registration, scoped session replacement, owned profile completion/editing and protected Athlete/Coach dashboards in development. VS-02 is complete; Phase1 remains incomplete.

Start with [local setup](docs/setup/p1-001.md),
[architecture](docs/architecture/p1-001-foundation.md) and
[verification](docs/verification/p1-001/README.md).

For current database work, use [P1-002 setup](docs/setup/p1-002.md),
[identity schema/physical ERD](docs/database/phase-1-identity.md) and
[P1-002 verification](docs/verification/p1-002/README.md). P1-001 evidence is a
historical foundation record; P1-002 records the schema changes and regressions.

Current MFA foundation: [P1-003 setup](docs/setup/p1-003.md),
[architecture](docs/architecture/p1-003-administrator-gate.md),
[executed evidence](docs/verification/p1-003/README.md) and
[autonomous progress checkpoint](docs/implementation/phase-1-progress.md).

Registration request: [P1-004 setup/demo](docs/setup/p1-004.md),
[architecture/activity](docs/architecture/p1-004-registration-request.md),
[OpenAPI](docs/api/phase-1-openapi.json) and
[executed evidence](docs/verification/p1-004/README.md).

Approved scope and decisions remain in the existing specification, checklist and
technical plan under docs/specifications/. Permanent tickets live in .scratch/.

P1-006 is complete within scope after the approved [D18 amendment](docs/architecture/p1-006-session-contract-decision.md). P1-007/VS-02 are complete with [actual verification and limits](docs/verification/p1-007/README.md). Read the [durable checkpoint](docs/implementation/phase-1-progress.md) for the active ticket. This remains an unfinished Phase1 release.

P1-012 controlled Administrator provisioning/enrollment is complete within scope:
[private setup](docs/setup/p1-012.md), [architecture](docs/architecture/p1-012-administrator-enrollment.md)
and [actual verification/review](docs/verification/p1-012/README.md). The isolated
shared origin is8084; existing environments are preserved. P1-013/VS-05 are complete
within scope with [returning-login setup](docs/setup/p1-013.md) and
[actual security/browser/review evidence](docs/verification/p1-013/README.md).
Administrative recovery remains later approved work.

P1-008 returning public OTP login is complete within scope. See
[actual verification](docs/verification/p1-008/README.md) and
[setup/activity](docs/setup/p1-008.md). Full post-review/runtime verification passed; all temporarily stopped app processes were restored. P1-009 restoration and VS-03 are complete within scope: [setup](docs/setup/p1-009.md), [session architecture](docs/architecture/p1-009-session-restoration.md), and [actual tests/reviews/limits](docs/verification/p1-009/README.md). P1-010 logout is complete within scope: [setup](docs/setup/p1-010.md), [session revocation architecture](docs/architecture/p1-010-current-session-logout.md), [actual tests/review/limits](docs/verification/p1-010/README.md). P1-011 lifecycle/race verification is next. Phase1 remains incomplete.

Login request/security: [P1-005 setup](docs/setup/p1-005.md),
[architecture](docs/architecture/p1-005-login-request-safeguards.md) and
[executed evidence/VS-01 retrospective](docs/verification/p1-005/README.md).

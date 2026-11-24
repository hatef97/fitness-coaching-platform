# P1-001 implemented foundation boundaries

## Module and process responsibilities

Django/DRF is a single Modular Monolith with accounts, public_auth,
admin_security and security_audit app boundaries. Only public_auth's safe CSRF
bootstrap and an explicit administration denial are exposed. There are no domain
models, migrations, account creation, session/JWT behavior or MFA implementation.

Next.js/React/TypeScript owns the Persian presentation and browser interaction.
It calls a relative same-origin API, keeps masked CSRF material only in memory
and never renders it. It does not authenticate users or implement business rules.

Caddy routes pages/assets to Next.js; /api/ and /admin/ to Django; genuine
installed Django Admin assets through /django-static/; and the local prefixed
Mailpit inbox. No business API is mocked and no technical status dashboard is
added to the public product.

```mermaid
flowchart LR
  Browser[Persian RTL browser] --> Gateway[Caddy: single loopback origin]
  Gateway -->|pages and assets| Frontend[Next.js process]
  Gateway -->|CSRF API and denied Admin| Backend[Django/DRF ASGI process]
  Gateway -->|local-only inbox| Mailpit[Mailpit]
  Backend --> PostgreSQL[(PostgreSQL)]
  Backend --> Redis[(Redis)]
```

## Custom User migration safety

AUTH_USER_MODEL deliberately identifies accounts.User before it exists.
Auth, sessions, contenttypes and Admin framework apps remain disabled.
The accounts app overrides migrate/makemigrations with fail-closed commands.
There are no application models. collectstatic uses asset-only settings without
a runtime key or database connection. P1-002 owns actual schema/integrity/testing
and intentional removal of these temporary migration guards.

Installed Django Admin CSS assets are made available independently of enabling
its models/site; a 403 administration page is not a functioning Admin interface.

## Browser and proxy security

The CSRF bootstrap uses Django's get_token, a masked JSON token and an HttpOnly
SameSite=Strict cookie. Global CSRF middleware rejects unsafe requests without
proof. The bootstrap is safe/read-only and has no account data.

Uvicorn is started with --no-proxy-headers. Django accepts a canonical client-IP
header only from the configured exact gateway IP and validates Host/scheme.
Caddy overwrites forwarding/client-IP claims from its actual connection peer.
Caddy rejects hostile Host headers before any routing, including inbox routing;
this protects the local inbox from a DNS-rebinding Host request. Real browser
tests verify spoofed forwarding inputs through the gateway and hostile Host
rejection. Direct requests from a non-gateway private peer are denied.
API/Admin errors as well as successful responses receive private/no-store
protection. Source IP is not returned by the API. Full effective Redis
abuse-limit spoofing verification belongs to P1-005, not this ticket.

Local cookie/HTTP exceptions are isolated in local settings; production settings
have secure defaults and reject development environment/inbox/HTTP-origin inputs.
The local HTTP gateway cannot be treated as an approved deployment.

## Infrastructure and secret separation

Each local/demo/test project has a separate private network, named data volumes
and randomly generated secret files. Only Caddy publishes a loopback host port.
PostgreSQL bootstraps an unprivileged fcp_app connection role using a mounted
secret and creates no Django tables. The backend never receives the bootstrap
superuser password. Redis is private with AOF/noeviction; no session/limiter
implementation or caching role is introduced yet.

The gateway has a fixed .2 address; dynamic private addresses use .128/25 within
each environment's separate /24. The pools do not overlap the gateway. The
infrastructure SQL strips trailing secret-file whitespace, including CR/LF,
consistently with Django secret loading. Read-only real service probes confirmed
fcp_app is unprivileged, all three public schemas have zero tables, Redis answers
PING and Mailpit answers SMTP NOOP. No framework/default-User schema was migrated.

Versions remain exactly the approved candidates unless evidence documents a
necessary reviewed change. No version downgrade is used to conceal build/type
errors. TypeScript 7 uses Next's CLI integration, with explicit generation of
route types before standalone checking. Root E2E imports are resolved by an
explicit tsconfig mapping, not fake ambient declarations or skipLibCheck.

## Academic and scope status

The physical account ERD cannot claim implemented business tables at P1-001.
SRS/Use Case/Activity material and the separate Planned semester ERD will be
maintained as their actual features land. This foundation record contributes to
that delivery package, not a completed academic phase/report.

EXT-01/EXT-02 remain unresolved. G1–G6 and Q27 Option A remain approved; no
authentication implementation or later-phase feature is pulled into P1-001.

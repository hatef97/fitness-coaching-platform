# P1-005 separate login requests and VS-01 safeguards

The separate `/sign-in` form and `POST /api/v1/auth/login/request/` are implemented.
They request email verification for existing public identities; they do not verify
codes, create accounts or establish sessions. P1-008 supplies login verification.
Public profile models begin in P1-006. Current request eligibility checks identity,
activity, category, verification/password/flag invariants; the later verifier must
recheck current eligibility and matching-profile integrity before session issuance.

## Shared issuance and purpose separation

Registration and login use the same bounded issuance, outbox, request/API/error
and Persian form machinery. Login accepts email only and rejects role overrides.
Only active verified Athlete/Coach identities with unusable public passwords and
consistent non-staff/non-superuser flags are bound as LOGIN subjects. Missing,
Administrator and inactive identities get ineligible decoys with no bound subject.
Registration still cannot authenticate or overwrite an existing identity.

Purpose, original role/context and LOGIN subject are part of the protected HMAC
context. Cooldowns are per canonical email/purpose, while IP ceilings are shared
across both request flows. The worker uses the purpose-appropriate email subject.
Responses remain identical generic 202 acceptances for valid input across states;
SMTP does not run on the HTTP request path. All existing CSRF/JSON/secret/limit
and ciphertext-erasure controls remain in force.

## Trusted IP and concurrent limits

Caddy overwrites X-FCP-Client-IP/X-Forwarded-For/forwarded scheme from its actual
connection peer and discards Forwarded/X-Real-IP. Django accepts these claims only
from configured exact gateway addresses; backend ports remain private. A shared
canonical IP helper also maps IPv4-mapped IPv6 to its IPv4 equivalent. A failing
real-Redis test showed that treating those equivalent forms as separate subjects
split the quota; the correction and retest preserve one subject. This test used a
trusted-gateway fixture, not attacker-controlled headers as fake distinct peers.

The dedicated gateway-test stack uses separate secrets, PostgreSQL/Redis/inbox,
loopback :8083 and private subnet 172.29.190.0/24. Three edge-only Python probes
establish genuine distinct connection peers. Probes receive only synthetic fixture
JSON and test code, never application/operator secret mounts. They call real
supported CSRF/request endpoints; there is no test authentication/debug endpoint.

Executed checks synchronized thirty HTTP issuances from one peer: twenty were
accepted and ten throttled. Six forged/conflicting/duplicate forwarding-header
follow-ups remained throttled. Another peer remained accepted and could not reach
the backend directly. Exact peer addresses, statuses and source image identities
are recorded. Old limiter namespaces/data remain intact; each isolated verification
run creates a new explicitly test-only namespace instead of clearing live state.

Real-Redis adapter checks also exercise the approved 60/900/86400-second bucket
ceilings, concurrent cooldown winner and atomic rejection. A short one-second
fixture window exercises expiration; it is not a claim that a day elapsed in tests.

## Transport faults and measured request behavior

A real private SMTP receiver deliberately pauses after reading a message, without
retaining its body. A second DB connection can lock the committed leased row while
SMTP waits, and HTTP requests still complete. A real spawned management-command
worker was terminated during that wait; after its lease expired under the approved
test-clock seam, another worker reclaimed it. The receiver accepted the same
message twice, final state became SENT and ciphertext was erased. This demonstrates
the documented duplicate-delivery possibility, not exactly-once SMTP. Retries,
terminal expiry, key/service failures and temporary metadata cleanup are also
covered. Only the already-created isolated test database is available to that
private child; no application/production DB is a fault-test target.

`OTP_CHALLENGE_RETENTION_SECONDS` configures expired metadata cleanup (default
86400; range zero through 86400). Cleanup always requires expiry, so shortening
metadata retention cannot delete an active challenge or change its five-minute
OTP lifetime. Zero cleans metadata promptly after expiry. Startup rejects negative
or over-24-hour values. Focused cleanup cases and both startup bounds passed their
configuration checks. Cleanup
depends on the worker running; no host-outage deletion deadline is claimed.

The real gateway matrix interleaves six identity states and both purposes with
Mailpit running or independently paused. All thirty-six responses were generic
202 with the same field set/message. Three samples per state/purpose (one baseline,
two paused SMTP) are retained with min/median/max. They establish observed request
behavior and SMTP separation, not statistical proof of constant time or a numerical
latency guarantee. The first registration sample includes a cold-start outlier;
small sample size and local Docker scheduling remain explicit limitations. Source
review confirms one issuance path and no eligible-only SMTP wait on that path.

## Deployed provider boundary

Production settings now require a configured non-local SMTP host, provider identity,
mounted nonempty SMTP credential and valid canonical sender. TLS and certificate
validation use Django's normal SMTP transport; no insecure certificate override is
introduced. Local/demo retain the private Mailpit adapter. Production rejects local
inbox/loopback host configurations and omits local Swagger/schema/inbox routes;
secure HttpOnly/SameSite cookie checks run through the production settings in an
isolated subprocess without DB/provider connection. This is configuration/HTTP
boundary evidence, not live provider delivery, TLS deployment or production hosting.

## Use Case / activity contribution

A final development regression exposed an action enabled before client handlers
were available. Controlled browser runs delayed JavaScript and confirmed this for
the existing bootstrap and both request forms. Actions/inputs now remain disabled
until hydration; pending requests also disable their editable inputs. Three
failing-then-passing real-browser cases verify that startup behavior. This final
small correction was source-reviewed by the implementer after the independent
core reviews; no independent re-review is claimed for it.

```mermaid
flowchart TD
  A[Existing public user opens Persian sign-in] --> B[Acquire Django CSRF proof]
  B --> C[Submit canonical email only]
  C --> D[Shared request controls and IP limits]
  D --> E{Current eligible public subject?}
  E -- Yes --> F[Bind LOGIN challenge to subject]
  E -- No --> G[Create ineligible decoy without subject]
  F --> H[Protect context and queue bounded encrypted payload]
  G --> H
  H --> I[Same generic 202 response]
  H --> J[Separate worker delivers or suppresses]
  I --> K[UI shows conditional delivery and resend guidance]
```

No schema migration was needed: P1-004's approved challenge table already contains
LOGIN purpose and nullable subject FK. The same physical schema remains current.
VS-01 completion is technical scoped delivery only. EXT-01 and EXT-02, full
authentication/phase acceptance and the later professor package remain unresolved
or incomplete as recorded in the project checkpoint.

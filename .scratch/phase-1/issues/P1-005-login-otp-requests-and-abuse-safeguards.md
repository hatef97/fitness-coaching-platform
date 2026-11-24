# P1-005: Add login OTP requests and verify delivery and abuse safeguards

**ID:** P1-005
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-01
**Implementation status:** complete
**Blocked by:** [P1-004: Request a registration OTP and receive real local email](P1-004-registration-otp-requests-and-email-delivery.md)
**Recommended execution position:** 5 of 19
**Execution authorization:** Owner authorized P1-003–P1-019 implementation on 2026-11-22. Git/publication/deployment actions remain unauthorized.
**Implementation evidence:** Complete shared login/registration request, trusted-client abuse safeguards, bounded delivery and provider/retention configuration. See docs/verification/p1-005/README.md.
**Execution evidence:** Final 190 PostgreSQL/container, 62 overlapping host, 6 frontend unit, 22 gateway browser and 17 browser checks per other local environment passed. Independent Standards/Spec reviews: zero confirmed findings; late hydration/retention corrections source-reviewed and regression-tested.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

The listed ticket dependencies must deliver their required observable outcomes and evidence before this work starts. Recommended execution position follows the approved single-developer order; it does not add an unstated blocking edge.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Add the separate existing-account sign-in request-to-email path using the shared issuance/outbox machinery, and complete adversarial verification of both request flows, delivery faults and trusted-client-IP abuse limits.

## Exclusions

No successful login verification yet, external paid email-service requirement, fake timing guarantee, client-supplied IP trust, exactly-once SMTP claim or new job service.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Bind LOGIN challenges only to eligible existing public accounts, suppress decoy delivery, preserve generic responses and reuse atomic Redis limits. Verify the gateway-derived client identity and bounded worker retry/lease/cleanup behavior.

## Frontend and operator responsibilities

Connect the Persian sign-in request/resend form, generic guidance and unavailable/throttled feedback without revealing existence/category. Registration remains on its separate purpose-bound path.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-02](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-02](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-04](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-04](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-06](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-06](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-07](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-07](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-08](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-08](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-09](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-09](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-28](../../../docs/specifications/phase-1-specification.md#initial-administration-recovery-and-authorization) | [P1-AC-28](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-02](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-32](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-08](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-38](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-DEL-01](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-39](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write real login-request/mail-receipt and account-state matrix tests first; reuse the registration request security primitives.
- [x] Implement distinct LOGIN purpose/subject eligibility and connect the real sign-in request UI.
- [x] Complete gateway header sanitization/trust checks using actual request endpoints, not a new test-only authentication endpoint.
- [x] Synchronize Redis limiter requests and send forged/conflicting forwarding headers; prove altered claims cannot change effective client identity or reset its limits.
- [x] Exercise slow/unavailable SMTP, bounded retry/lease recovery, duplicate-send possibility, terminal expiry and code-material cleanup.
- [x] Measure interleaved observable responses across account states with independent SMTP delay and record distributions/limitations rather than an invented latency threshold.
- [x] Verify deployed-profile provider configuration boundaries and local inbox/debug exclusion; document actual contracts and observed failures.

## Observable completion conditions

- [x] Eligible existing public users receive login mail while missing/Administrator/ineligible subjects cannot gain a usable login challenge.
- [x] Forged Forwarded/X-Forwarded-For/X-Real-IP claims do not spoof the trusted client-IP identity or bypass real Redis limits.
- [x] Concurrent limits, Redis/DB failures and SMTP faults preserve approved fail-closed/generic behavior.
- [x] The bounded worker releases locks before SMTP, respects expiry and retries, clears secret material and honestly documents possible duplicate delivery.

## Testing and reproducible verification

- Run actual shared-origin API/browser plus Mailpit integration for both request purposes across Athlete, Coach, missing, Administrator, inactive and ineligible identities.
- Use real Redis/concurrent workers and controlled network peers; cover conflicting/duplicate header forms, applicable IPv4/IPv6 normalization, gateway trust, direct-backend isolation and invalid trust configuration.
- Exercise controlled SMTP delay/failure/worker interruption and cleanup; compare public status/body and practical timing behavior without leaking codes into logs/evidence.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Update request-flow OpenAPI, delivery/limiter/proxy configuration and error guidance; retain actual security and measured integration evidence.
- Document worker guarantees/limitations, configurable retention behavior and deployed email provider boundaries accurately; no live provider delivery is claimed from configuration checks alone.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01 and EXT-02 remain unresolved academic matters and do not block this request/delivery/abuse gate.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | Shared OTP request path, Persian login form, canonical trusted IP, provider configuration, guarded real gateway/SMTP test tools. |
| Delivered documentation/diagrams | docs/setup/p1-005.md; docs/architecture/p1-005-login-request-safeguards.md; actual OpenAPI; current physical ERD. |
| Real application/report screenshots | docs/verification/p1-005/screenshots/gateway-final (real safe application screenshots; report later). |
| Automated test results and runner counts | 190 container, 62 overlapping host, 6 unit, 22 gateway browser, 17 per development/demo/test; raw JSON/XML in docs/verification/p1-005/. |
| Security/configuration/concurrency verification | Final gateway run 8b204eed050b4014819be2733fa2be8f; SMTP process interruption/duplicate acceptance; provider/configured-retention bounds. |
| Manual/browser/demo/document inspection | Browser automation and safe screenshot/source/document inspection; no live production provider or full professor demo claim. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | 2026-11-22; docs/verification/p1-005/README.md and command records; guarded test_fcp_identity and fcp_gateway_tests; source/image manifests. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Public login verification is P1-008. Real deployed provider delivery remains unclaimed unless separately configured and actually exercised.
- Redis restart durability has the documented bounded limitation; do not erase live limiter state as a demonstration shortcut.

- Implementation and all application/manual verification remain unstarted at publication. Relevant prerequisites/build/MFA feasibility checks must actually execute before they can satisfy a gate.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Do not start this ticket merely because its file exists; wait for explicit implementation authorization.

## Comments

2026-11-22 — Started after P1-004's actual request/SMTP/browser/security outcomes,
independent review and documentation completed. Retaining the approved seams and
scope: separate login requests and deeper safeguards, no login verification yet.

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.

2026-11-22 ? Completed VS-01 scoped request/delivery gate. Final evidence and short retrospective are in docs/verification/p1-005/README.md. Historical publication statements above describe publication time only. Later verification/session tickets and formal phase delivery remain incomplete; EXT-01/EXT-02 unresolved.


2026-11-23 CP1-01 v0.1 scope-amendment record: Request identity, canonical limiter keys, eligibility/state matrix and generic demo-code envelope require amendment; existing email tests do not prove phone behavior. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

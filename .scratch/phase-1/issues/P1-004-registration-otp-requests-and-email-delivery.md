# P1-004: Request a registration OTP and receive real local email

**ID:** P1-004
**Status:** ready-for-agent
**Category:** enhancement
**Priority:** high
**Vertical slice:** VS-01
**Implementation status:** complete
**Blocked by:** [P1-003: Prove encrypted django-otp Device and the complete MFA gate](P1-003-encrypted-device-and-mfa-gate-feasibility.md)
**Recommended execution position:** 4 of 19
**Execution authorization:** Owner authorized P1-003–P1-019 implementation on 2026-11-22; Git/publication/deployment actions remain unauthorized.
**Implementation evidence:** Integrated Persian registration request, role-bound pending challenge, encrypted outbox/real SMTP worker, versioned migration, API and architecture/setup documentation.
**Execution evidence:** Final 159 PostgreSQL/container, 55 overlapping host, 6 frontend unit and 14 Chromium checks per development/demo/E2E environment passed; docs/verification/p1-004/README.md.

## Authority and decision baseline

Use the approved [Phase 1 specification revision 0.2](../../../docs/specifications/phase-1-specification.md), [acceptance checklist revision 0.2](../../../docs/specifications/phase-1-acceptance-checklist.md), [Technical Plan revision 0.2](../../../docs/specifications/phase-1-technical-plan.md), [project rules](../../../docs/PROJECT_RULES.md) and [agent instructions](../../../AGENTS.md).

G1–G6 and Q27 Option A are approved: non-rotating opaque refresh credentials, PostgreSQL-authoritative session validation and immediate current-session revocation. Historical open/proposed annotations in earlier documents do not reopen those approved technical decisions. Exact version pins remain conditional on real dependency/security/build/type/compatibility verification.

Follow the configured [local tracker](../../../docs/agents/issue-tracker.md), [triage vocabulary](../../../docs/agents/triage-labels.md) and [domain-document rules](../../../docs/agents/domain.md). A ready-for-agent triage state is neither evidence of implementation/tests/acceptance nor execution permission.

## Dependencies and sequencing

P1-003 is an approved VS-00 completion and implementation-sequencing gate. Public OTP delivery does not technically depend on Administrator MFA. Preserve this approved ordering edge; do not describe it as an OTP/MFA technical dependency.

The phase order is VS-00 → VS-01 → VS-02 → VS-05 → VS-03 → VS-04 → VS-06 → VS-07. Stable ticket IDs are retained even where recommended execution order differs from numeric order. Preserve all existing dependency relationships.

## Scope and outcome

Deliver the registration request-to-email path: a Persian email/public-role form calls the real backend, retains expiring role-bound pending state and receives an eligible OTP in the local inbox without creating a User.

## Exclusions

No registration verification/account creation, existing-account sign-in, Administrator selection, synchronous SMTP in the request or always-valid demonstration OTP.

All tickets inherit approved Phase 1 exclusions: no maps/location discovery, coaching transactions/packages/payments, advanced assessments/medical/body data, chat/real-time implementation, dual-role accounts, public email/role reassignment or speculative later-phase tables. No automatic refresh rotation or reuse detection is added. Preserve all approved security and four-phase cumulative delivery obligations.

## Backend responsibilities

Apply approved canonical ASCII email handling, generic/decoy responses and limits before eligibility branching. Generate eight-digit OTPs with five-minute expiry, protected digests and bounded encrypted asynchronous outbox delivery; preserve original selected role.

## Frontend and operator responsibilities

Provide email and Athlete/Coach selection, Persian format guidance, CSRF-protected submission, generic response, resend/cooldown feedback and direction-isolated content using actual API outcomes.

## Requirement and acceptance references

Each row preserves the approved requirement-to-acceptance mapping. A reference denotes this ticket's contribution; a partial implementation or test does not establish that the complete scenario set has passed. Cumulative execution and final evidence reconciliation remain required.

| Requirement | Acceptance scenario set |
| --- | --- |
| [P1-FR-02](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-02](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-04](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-04](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-07](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-07](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-08](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-08](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-FR-09](../../../docs/specifications/phase-1-specification.md#identity-registration-and-public-authentication) | [P1-AC-09](../../../docs/specifications/phase-1-acceptance-checklist.md#functional-acceptance-scenario-sets) |
| [P1-NFR-03](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-33](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-04](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-34](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-07](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-37](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-NFR-08](../../../docs/specifications/phase-1-specification.md#approved-non-functional-and-infrastructure-requirements) | [P1-AC-38](../../../docs/specifications/phase-1-acceptance-checklist.md#non-functional-and-infrastructure-acceptance-scenario-sets) |
| [P1-DEL-01](../../../docs/specifications/phase-1-specification.md#mandatory-phase-1-delivery-requirements) | [P1-AC-39](../../../docs/specifications/phase-1-acceptance-checklist.md#academic-and-release-acceptance-scenario-sets) |

## Implementation checklist

Use the approved seams: real shared-origin browser integration; supported API/security interfaces; isolated PostgreSQL constraint/migration/concurrency integration; operator/Admin integration; focused pure behavior; and configuration/delivery inspection.

Apply the approved [test-first workflow](../../../.agents/skills/tdd/SKILL.md) during separately authorized implementation: one observable failing behavior check → minimal integrated implementation → repeat. Do not batch all backend work before frontend/tests, mock away real backend acceptance, test private internals merely to mirror code, or introduce a new unapproved test seam. For configuration/delivery work, define the observable check before the corresponding setup/artifact change. No failing or passing application test is claimed here.

- [x] Write the registration-request/browser-mail-receipt test and no-premature-User assertions first, then implement the minimal real path.
- [x] Validate/normalize email and bind only an approved public role; create expiring eligible or decoy challenge state with the same public acceptance shape.
- [x] Apply the approved per-email/purpose/IP limits and 60-second resend cooldown; serialize challenge replacement and invalidate earlier unconsumed challenges.
- [x] Add bounded database worker leasing, encrypted mail payload, real local SMTP/inbox routing and prompt code-material erasure without holding database locks during SMTP.
- [x] Connect the Persian request/resend UI and safe CSRF/error handling to the actual backend.
- [x] Execute the role/state matrix, real mail integration and basic security tests; update actual API/schema/migration/setup documentation.

## Observable completion conditions

- [x] Both public role requests produce real eligible local mail and no persistent User.
- [x] Existing, Administrator, inactive/ineligible and missing-email states do not leak account state through the accepted status/body; eligibility determines delivery internally.
- [x] Expired/replaced requests cannot silently change the originally bound role; resend and request limits are server-enforced.
- [x] Email bodies/codes and internal eligibility are absent from ordinary responses/logs; local inbox visibility remains environment-bounded.

## Testing and reproducible verification

- Use real frontend/Django/PostgreSQL/Mailpit integration for request/receipt, role binding, leading-zero generation, no User creation and CSRF rejection/success.
- Test approved canonical email cases, invalid input independently of account existence, account-state response consistency and request/resend boundaries.
- Verify basic worker leasing/expiry/secret erasure and Redis/DB failure denial; P1-005 adds the full delivery-fault and forwarding-header adversarial gate.

For each implemented behavior, record the actual runnable command or manual procedure, prerequisites/configuration, expected observable result, execution date, environment and isolated database identity where relevant, real source/artifact identities and output. Use the approved pytest/Vitest/Playwright tools at their appropriate seams. Keep pure non-database tests database-independent. Distinguish automated, manual, failed, blocked, skipped and unexecuted checks; a skipped check is not a pass. Do not invent commands as already working or fabricate counts/screenshots.

## Technical and academic documentation

- Document actual registration request/resend contract, generic responses, email/OTP policy and local inbox/startup procedure in OpenAPI and technical material.
- Update actual challenge/outbox migration/physical ERD and registration activity/use-case notes; retain real safe mail-test evidence for the professor package.

Update documentation and actual API/schema material as behavior lands; do not defer all documentation to the final packaging tickets. Keep Planned/Unresolved entities separate from the implemented physical ERD. Feed genuine, secret-safe results/screenshots into the later professor report rather than inventing evidence. The report remains self-contained Persian RTL, responsive, printable and readable offline. A completed ticket is not a completed phase; the full delivery gate in the project rules still applies.

## External dependencies

EXT-01/EXT-02 remain unresolved; neither is a technical blocker for OTP delivery. The P1-003 blocker is the approved VS-00 sequencing gate only.

Keep EXT-01 (12-table ERD interpretation) and EXT-02 (conflicting academic deadline) explicitly unresolved until an authoritative answer is obtained. Apply only their actual scope/compliance/calendar impact; they are not blanket blockers for unrelated implementation. Record any necessary scope/acceptance change for review instead of silently changing the baseline.

## Evidence record

| Evidence field | Current record |
| --- | --- |
| Implemented behavior/source/artifacts | public_auth request/challenge/outbox/worker, /register, shared error/body controls, migration, local Compose/secrets; P1-004 source hashes. |
| Delivered documentation/diagrams | docs/setup/p1-004.md, docs/architecture/p1-004-registration-request.md with Use Case/activity contribution, actual ERD, validated docs/api/phase-1-openapi.json. |
| Real application/report screenshots | Actual safe registration/shell screenshots at 360/768/1440 in test/dev/demo. No secret-bearing screenshot or final professor report claimed. |
| Automated test results and runner counts | Final 159 PostgreSQL/container, 55 overlapping host, 6 frontend unit and 14 Chromium per environment passed; zero final failures/errors/skips. |
| Security/configuration/concurrency verification | Real cooldown/role replacement, concurrent worker claims, account-state matrix, expiry/retries/erasure, CSRF/16KiB/dependency-failure checks. Audit: no known vulnerabilities. |
| Manual/browser/demo/document inspection | Actual browser request/mail/Swagger integration; mobile screenshot visually inspected separately. Independent Standards/Spec source reviews; no full professor demo or deployment. |
| Reproducible commands, execution date, environment, database and source/artifact identity, raw-output references | 2026-11-22; docs/verification/p1-004/README.md links command JSON/JUnit/Playwright/schema/image/source evidence. Local DBs inspected empty, externally backed up and migrated additively. |

Complete evidence only from actual authorized implementation and executed verification. Protect passwords, OTPs, refresh/access credentials, TOTP secrets, grants and recovery codes from logs, traces, screenshots and reports. Ticket-file publication and ticket-structure validation do not count as application implementation or application-test evidence.

## Remaining issues and limitations

- Account verification is P1-006. No full registration or Phase 1 acceptance claim follows from receiving an email.
- Request/delivery safeguards must be present here; P1-005's deeper verification is not permission for an unprotected initial endpoint.

- Scoped implementation, required tests and documentation are complete; verification/account creation and deeper VS-01 safeguards remain later tickets.
- Preserve existing user work and permanent ticket history; follow the tracker's approved persistence/backup policy. Publication alone creates no backup or Git checkpoint.
- Owner-authorized scoped work is complete. No Git release or academic acceptance is implied.

## Comments

2026-11-22 — P1-004 completed. Independent Standards/security review had zero
confirmed findings. Spec found one Medium/P2 parser-exception disclosure; it was
reproduced, corrected and retested. Final suites and per-environment browser runs
passed as recorded above. Intermediate failures and the overwritten initial
browser-failure artifact limitation are disclosed in
[evidence](../../../docs/verification/p1-004/README.md). Existing local DBs were
empty at inspection, externally backed up and migrated additively; no data/volume
reset or Git operation. P1-005 is next eligible. VS-01 and Phase 1 remain incomplete.

2026-11-22 — Implementation started after P1-003 completed its actual encrypted
Device/gate verification and independent review. Approved API/browser/PostgreSQL/
configuration seams apply. No routine approval or requirements interview needed.

The owner approved the 19-ticket breakdown and publication only, including the stable-ID filename convention, internal checklists and the P1-004 sequencing clarification. No implementation, successful application verification, phase completion or professor acceptance is recorded.


2026-11-23 CP1-01 v0.1 scope-amendment record: Public email request/delivery scope is superseded in direction by phone/demo-visible actual challenge. New local-only disclosure/decoy/abuse tests and revised contract require approval; historical email delivery evidence remains preserved. Direction approved by owner; detailed proposal awaiting review, implementation not authorized. See [proposal](../../../docs/specifications/phase-1-amendment-01-phone-ui-proposal.md). This is a new scope change, not a defect in the earlier ticket. Historical completion/evidence remains scoped to the original candidate.

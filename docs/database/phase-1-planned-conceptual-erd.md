# Semester conceptual ERD — Planned and Unresolved

P1-016, 2026-11-23. This is a conceptual view of the four-phase semester, **not the physical schema**, a new requirement approval, a migration plan or evidence of later-phase implementation. Source: detailed specification PDF p.5 (named entities and relationships), phases PDF p.3 (phase allocation), approved Phase1 scope and PROJECT_RULES exclusions. The phases PDF takes precedence. EXT-01 (12-table interpretation) and EXT-02 (calendar conflict) remain Unresolved. This model intentionally does not fabricate twelve implemented business tables.

```mermaid
erDiagram
  USER ||--o| ATHLETE_PROFILE : implemented_basic_identity
  USER ||--o| COACH_PROFILE : implemented_basic_identity
  COACH_PROFILE ||--o{ COACH_CREDENTIAL_PLANNED : proposed_credential_review
  COACH_PROFILE ||--o{ SERVICE_PACKAGE_PLANNED : proposed_offer
  ATHLETE_PROFILE ||--o{ ENGAGEMENT_PLANNED : proposed_athlete
  COACH_PROFILE ||--o{ ENGAGEMENT_PLANNED : proposed_coach
  SERVICE_PACKAGE_PLANNED ||--o{ ENGAGEMENT_PLANNED : package_relation_unresolved
  ENGAGEMENT_PLANNED ||--o| INTAKE_FORM_PLANNED : proposed_two_level_assessment
  ENGAGEMENT_PLANNED ||--o{ BODY_FILE_PLANNED : proposed_private_files
  ENGAGEMENT_PLANNED ||--o{ PLAN_PLANNED : proposed_delivery
  PLAN_PLANNED ||--o{ PLAN_ITEM_PLANNED : proposed_structure
  ENGAGEMENT_PLANNED ||--o| CONVERSATION_PLANNED : proposed_chat_boundary
  CONVERSATION_PLANNED ||--o{ MESSAGE_PLANNED : proposed_messages
  ENGAGEMENT_PLANNED ||--o{ PAYMENT_PLANNED : payment_cardinality_unresolved
  PAYMENT_PLANNED ||--o{ LEDGER_ENTRY_PLANNED : proposed_immutable_finance
  COACH_PROFILE ||--o{ PAYOUT_PLANNED : settlement_relation_unresolved
  ENGAGEMENT_PLANNED ||--o| REVIEW_PLANNED : proposed_unique_review
  USER ||--o{ NOTIFICATION_PLANNED : delivery_policy_unresolved
```

| Entity group | Status and boundary |
| --- | --- |
| User, AthleteProfile, CoachProfile | Implemented **basic Phase1 identity only**. Later assessment/biography/experience/professional fields remain Planned. CoachProfile does not imply approval. |
| CoachCredential, ServicePackage, Engagement | Planned semester concepts. Exact qualification, activation, states/timeouts, cart-versus-single-package and capacity rules are Unresolved (D02/D05/D07/D08/D17). Edges show source relationships, not approved final cardinality. |
| IntakeForm, BodyFile | Planned. Two-level access, consent, retention/deletion and private-file policies need later approved requirements (D12/D14). No medical/body data implemented in Phase1. |
| Plan, PlanItem | Planned structured exercise/nutrition delivery. Supplement/progress details remain Unresolved (D09); do not infer them from source examples. |
| Conversation, Message | Planned active-engagement chat. Activation/access and attachment/notification depth remain Unresolved (D02/D10). No Channels/socket implementation in Phase1. |
| Payment, LedgerEntry, Payout | Planned sandbox/mock academic payment and immutable ledger. Refund/commission/currency/settlement/access/financial cardinality remain Unresolved (D03/D08/D13); a displayed relationship is not escrow implementation. |
| Review | Planned unique engagement review/ranking input. Exact Bayesian parameters, aggregation and experience mappings remain Unresolved (D11). |
| Notification | Planned source concept; channels, triggers and schema remain Unresolved (D10). OTP delivery outbox is already a distinct Phase1 security-support mechanism. |
| Audit | Implemented limited secret-free security events; broader financial/moderation/access audit remains Planned and policy-dependent. It is represented in the physical ERD, not duplicated here as a fictitious general audit implementation. |

Map/location discovery and `coach_locations` are excluded for the entire semester; no spatial entity, PostGIS or map service is included. `progress_logs` is an unresolved source mention (D09), not an implemented/planned commitment in this graph. Dual roles, mobile/SMS authentication and provider-specific requirements from the older PDF do not override approved email-only Phase1 scope.

The one-to-many/optional edges are source-level conceptual relationships. Specifically payment/invoice/cart and settlement mappings require later review and may change; no FK/unique/check constraint is promised for them. Phase1 actually has18physical tables classified separately in the [physical ERD](phase-1-physical-erd.md). University interpretation of12tables requires authoritative clarification, and no final deadline is inferred.

![Planned conceptual overview](../architecture/diagrams/phase-1-conceptual-planned.svg)

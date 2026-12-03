# Cumulative Phase2 delivered architecture

2026-12-03; candidate, not stable release. [Source/evidence](../verification/p2-024/README.md), [Phase1 baseline](phase-1-delivered-architecture.md), [incremental history](phase-2-delivered-increment.md), [approved design](../specifications/phase-2-technical-plan.md). CP2-01v0.2.1/ADR0009 and owner-approved ADR0010 govern simplified operations/storage; earlier proposed journal/per-chunk/independent-provider mechanisms are historical, not deployed.

```mermaid
flowchart LR
  Browser[Persian RTL browser] --> Caddy[Loopback Caddy shared origin]
  Caddy --> Next[Next.js and memory-only JWT]
  Caddy --> Django[Django DRF ASGI modular monolith]
  Django --> PG[(PostgreSQL authoritative state)]
  Django --> Redis[(Redis abuse counters)]
  Django --> Gateway[Private authenticated file gateway]
  Gateway --> SILO[(Private SILO encrypted objects)]
  Worker[Lightweight management-command worker] --> PG
  Worker --> SILO
  Operator[Explicit local operator maintenance] --> Checkpoint[Encrypted matched checkpoint and current manifest]
  Checkpoint --> Restore[New isolated fail-closed restore target]
```

Existing account/public-auth/Admin-security/shared modules remain. Four added Django apps have concrete responsibilities: `coaching` owns profile/eligibility/packages/capacity; `engagements` owns lifecycle, commercial snapshots, command receipts/gate/work; `assessments` owns encrypted JSONB sections/consent/attachments/privacy/cleanup; `finance` owns invoice/attempt/local Mock events/immutable transfers/refund obligations. Ordinary functions, DRF views and PostgreSQL transactions are used; no microservice, second authentication, Celery or enterprise journal.

Database runtime role cannot mutate protected ledger history/guards. A single durable transaction gate and consistent lock order serialize correctness-sensitive business commands; unique/check constraints independently protect duplicate open tuples, occupancy and immutable relationships. Time comes from PostgreSQL; deadline guards deny at equality before background materialization. Canonical terminal transitions immediately release capacity and revoke access, creating refund obligations without waiting for provider confirmation. Local Mock state is independently committed **inside the same PostgreSQL service**, not an external provider deployment. Ledger amounts are integer IRR; UI whole toman converts exactly10:1. No release to Coach exists.

Initial assessment is fixed until activation; approved D24 permits optional single-field deletion only ACTIVE/closed, with whole-section consequence-aware deletion still allowed. JSONB envelopes authenticate/encrypt private/shared payloads under separate local data keys. Draft/shared revision and explicit consent prevent draft/superseded disclosure. No sensitive value is copied into immutable audit/finance. At closure Coach access ends; owner retention ends at30days even before cleanup. Deletion stays pending until actual controlled stored versions are verified absent.

Private JPEG/PNG/PDF uses content validation, safe processing/EXIF stripping,10MiB/10/50MiB quotas, encrypted immutable object generations and atomic reservations. ASGI permits bounded pre-auth tmpfs spooling, not unauthorized media processing/MinIO writes. Sixty-second signed **application** links still require current session/actor/ownership/state/eligibility/consent/version/deletion checks on every new read and after storage IO. Already-authorized bytes may finish; downloaded copies cannot be recalled. No direct browser storage URL, public bucket or medical Admin bypass exists.

The worker runs `run_phase2_work`, durable WorkItem attempts/retries and the simplified singleton command gate; expired/uncertain work is recoverable. Explicit maintenance refuses unexplained writers/multipart state. Backup is a bounded in-memory PostgreSQL+encrypted-object bundle encrypted again, with ALL local Mock state. Current operator HMAC manifest/live witness applies all five revocation causes before restore readiness. Restoration preserves current closure/expired lifecycle restrictions, invalidates sessions and reconciles capacity without inventing payment events. Controlled rollback discards later synthetic activity. Unknown current privacy fails closed; seven-day expiry derives from effective deletion when needed. These are local demo guarantees, not production availability/DR claims.

Normal browser entry8087 uses the original guarded phone-demo plus additive storage keys/separate bucket and production runtime images. Secondary8089 uses explicitly isolated legacy synthetic fixtures for API/operations verification; it never enables phone auth. Source data, original keys/volumes, v0.1.3 artifacts and Admin factors remain preserved. Reproduction, resource precautions and licensing are in the [current demo guide](../demo/phase-2-professor-demonstration.md).

Actual schema:32tables,305columns,206constraints,150indexes,30noninternaltriggers. [Full physical ERD/catalog](../database/phase-2-physical-erd.md) distinguishes18existing/14new and14domain/9security-support/9framework tables. Counts describe implementation, not academic approval. [API](../api/phase-2-delivered-contract.md) and generated OpenAPI describe actual routes. Phase3 delivery/revisions/commission/settlement/credential review/chat/rating and Phase4 deployment remain excluded. Phase2 itself remains incomplete pending report/human/release gates.

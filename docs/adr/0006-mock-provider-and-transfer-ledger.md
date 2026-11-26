# Independent Mock provider receipts and immutable transfer postings

**CP2-01 v0.2 revision:** approved in principle with owner conditions; final contract review pending; not implemented. The adapter, durable confirmed events, balanced immutable ledger and idempotency remain. Mock uses the application database/authority, not a separate provider role. Controlled synthetic rollback restores application DB and ALL Mock state from one matched checkpoint, discarding later synthetic activity. No production financial disaster recovery or post-checkpoint preservation is claimed. See [ADR0009](0009-cp2-01-academic-operational-boundaries.md) and [amendment](../specifications/phase-2-amendment-01-academic-simplification.md).

## Historical approved decision before CP2-01

**Status: accepted by explicit owner approval with the Phase2 technical plan; status recorded2026-11-26. Not implemented.** A Mock payment must have an authoritative outcome independent of browser assertions and application transaction rollback. Keep a provider-owned MockTransaction table behind a narrow adapter with separate PostgreSQL role/independent transaction and stable merchant keys; no application-invoice FK crosses that independently committed boundary.

Use append-only balanced transfer postings between PROVIDER_CLEARING, ESCROW_HELD, REFUND_DUE and PROVIDER_RETURNED, with a narrow SQL posting function, receipt/business-key uniqueness and runtime immutability grants/triggers. A single mutable paid/refunded flag cannot represent uncertain/late/additional payments; a separate service/microservice would add unnecessary operations. Closure durably creates full-refund obligations without awaiting provider completion, and no Phase2 posting releases funds to a Coach. See [TP6](../specifications/phase-2-technical-plan.md#tp6--mock-gateway-escrow-and-ledger).


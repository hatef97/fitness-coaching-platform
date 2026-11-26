# Short PostgreSQL transaction gate for Phase2 commands

**CP2-01 v0.2 revision:** approved in principle with owner conditions; final contract review pending; not implemented. The short PostgreSQL domain gate and session-to-gate lock order remain. Worker leases/fencing are replaced by a singleton management worker with durable pending records; ledger-function proof belongs in P2-010 rather than the application foundation gate. See [ADR0009](0009-cp2-01-academic-operational-boundaries.md) and [amendment](../specifications/phase-2-amendment-01-academic-simplification.md).

## Historical approved decision before CP2-01

**Status: accepted by explicit owner approval with the Phase2 technical plan; status recorded2026-11-26. Not implemented.** The domain combines capacity, transitions, consent and finance, while existing public mutators already lock PublicSession before User. Use a short PostgreSQL transaction advisory gate for Phase2 mutations/current private-read authorization, preserving session→gate→sorted users/aggregates ordering; never hold it across provider/MinIO IO or streaming.

This deliberately sacrifices parallel write throughput to make a single-developer academic monolith's invariants inspectable; per-aggregate multi-lock choreography and Redis locks were considered but add deadlock/durability complexity without a demonstrated throughput need. Database partial uniques/checks/state-counter triggers remain mandatory; a coarse lock does not replace them. Worker leases are claimed and committed before entering the gate. See [TP5](../specifications/phase-2-technical-plan.md#tp5--concurrency-transaction-ordering-and-idempotency).


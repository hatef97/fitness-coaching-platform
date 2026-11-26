# Signed application grants in front of private MinIO

**CP2-01 v0.2 revision:** approved in principle with owner conditions; final contract review pending; not implemented. Signed application gateway and all current authorization checks remain for EVERY NEW request, including old links, retries and range requests. An already-authorized in-flight response may complete after revocation. Per-chunk checks/journal barriers are superseded; no direct public/object-store URL is introduced. See [ADR0009](0009-cp2-01-academic-operational-boundaries.md) and [amendment](../specifications/phase-2-amendment-01-academic-simplification.md).

## Historical approved decision before CP2-01

**Status: accepted by explicit owner approval with the Phase2 technical plan; status recorded2026-11-26. Not implemented.** Direct object-store presigned URLs remain usable until expiry independently of current application consent, so they cannot satisfy Q13/Q15 immediate old-link denial. Issue short-lived signed **application** access grants bound to actor/session/current file and consent epochs, and serve authorized bytes through the shared-origin Django gateway; never expose a direct MinIO object URL.

The gateway rechecks current session, role/ownership, effective engagement state/eligibility, consent/version and deletion barriers before access and each bounded streamed chunk. This costs a backend data hop versus redirecting to storage, but preserves revocation with existing auth. Previously transmitted/buffered bytes and recipient-downloaded copies cannot be remotely recalled. See [TP8](../specifications/phase-2-technical-plan.md#tp8--minio-private-storage-and-access).


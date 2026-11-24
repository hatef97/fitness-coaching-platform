# Browser diagnostic privacy incident and containment

2026-11-23/24 UTC. During conversion of a request-form test, `getByRole("status")` matched both the generic message and the semantic OTP output. Playwright's strict-locator error serialized matching DOM, including the transient real synthetic code, into stdout/JSON/error context. Disabling automatic snapshots and teardown cleanup did not prevent this separate diagnostic path. The application OTP/authorization behavior was not bypassed, but the evidence boundary was violated. This is a confirmed harness privacy finding, not a passing test.

The failed run remains **1failed/15notrun**. Its public artifacts were explicitly redacted, with original byte hashes and redaction timestamps retained. Raw copies were isolated temporarily for containment, then also redacted; no raw OTP value is retained in those private copies. The exact newly generated test context was identified using read-only timestamp/purpose/contact checks. A normal limited CSRF-protected resend invalidated that context, without changing another account/session or clearing limits. The real verification API subsequently rejected the old context/code with400. Its value is never repeated here. See browser-locator-privacy-incident.json, -containment.json and -final-check.json. Public text artifacts were checked for remaining occurrences and none remained. A prior transient tool output cannot be withdrawn; its code was invalidated and cannot authenticate.

Correction: select the message paragraph explicitly and execute all private phone browser test bodies inside a failure boundary. The boundary discards original Playwright errors, clears private DOM, navigates away from pending components and returns only a generic error. Mode/no-snapshot guards remain in place. No application security, limiter or database rule was weakened.

Actual verification:

- Five private-action/configuration/strict-locator/closed-page browser guard tests passed13.0s. They use only public dummies/nonsecret sentinels, not real authentication proof.
- An actual reporter integration test compared deliberately failing unprotected and protected Playwright CLI probes with a nonsecret sentinel. The control reproduced diagnostic exposure; protected stdout and JSON did not contain the sentinel. The host test passed4.07s. Its intentional child failures are negative privacy probes, not application failures reclassified as successful authentication.
- TypeScript passed. The real request/profile browser suite must be rerun separately after the correction; read its actual corrected command record before claiming success.

Do not state that no OTP ever reached a diagnostic in this session. State the incident, containment, corrected evidence handling and actual verification. Final artifacts must contain no usable authentication secrets. Report/source/independent review must include this history without copying the value.

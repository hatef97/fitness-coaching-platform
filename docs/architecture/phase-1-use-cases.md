# Phase 1 Use Cases

CP1-01v1.0/P1-023 current model, 2026-11-23. Public flows below supersede the historical email model. Guest is not a stored category; Athlete and Coach are mutually exclusive; Administrator remains independent. Operator is operational authority, not a fourth stored category. EXT-01/EXT-02 remain unresolved; these diagrams do not claim professor acceptance.

```mermaid
flowchart LR
  G[Guest] --> R([Register Athlete or Coach])
  G --> L([Sign in existing public account])
  R -. includes .-> E([Consume real local synthetic phone challenge; NOT ownership])
  L -. includes .-> E
  E -. registration success .-> C([Complete own profile])
  P[Authenticated Athlete or Coach] --> V([Read own account])
  P --> N([Update own display name])
  P --> D([Enter matching completed dashboard])
  P --> F([Restore current public session])
  P --> X([Revoke current session and logout])
  A[Administrator] --> I([Password plus TOTP login])
  A --> B([Password plus unused emergency code])
  A --> Q([Controlled MFA enrollment])
  A --> U([Read permitted account status])
  A --> O([Admin logout])
  H[Authorized Deployment Operator] --> J([Provision dedicated Administrator])
  H --> K([Reset Administrator password])
  H --> M([Reset Administrator MFA])
  J -. controlled grant .-> Q
  M -. requires new enrollment .-> Q
  K -. invalidates old sessions .-> I
  K -. atomic success .-> Z([Protected secret-free audit])
  M -. atomic success .-> Z
  J -. atomic success .-> Z
```

Rounded nodes represent system use cases; solid lines associate an actor with a use case; labelled dashed lines describe required subflows or consequences. These are readable use-case relationships, not a claim that flowchart notation is full UML interchange syntax.

| Use case / requirements | Preconditions | Successful result | Rejection and alternatives |
| --- | --- | --- | --- |
| Register, P1-FR-01–09 | Dedicated enabled local demo, trusted loopback client, Iranian phone, original Athlete/Coach selection, CSRF/abuse controls | Real transient code only for allowlisted synthetic number; successful purpose/channel-bound consumption atomically creates phone User/profile/session without email or ownership claim | Existing phone unchanged and never signed in by registration; other phones receive null-code decoys; wrong/expired/reused/ineligible challenges fail; no persistent User before verification |
| Public login, P1-FR-10–13 | Existing eligible allowlisted PHONE_DEMO User in the local mode | Same UUID/category/profile, independent session or approved D18 browser replacement | Admin/inactive/missing subjects cannot authenticate; disabled/deployed phone auth unavailable pending approved SMS; no alternative public recovery |
| Own account/name, P1-FR-15–18/29 | Live public proof; owned backend identity | Persisted valid2–80codepoint plain-text name; correct read-only status | Unknown/read-only/owner fields rejected; another user's data inaccessible; incomplete dashboard blocked |
| Role dashboard, P1-FR-19/20 | Complete, active public User of matching category | Real persisted account; Coach verification remains backend-controlled | Wrong category, incomplete, stale/revoked/ineligible authority denied; no coaching packages/statistics |
| Restore/logout, P1-FR-11–14/30 | Narrow current cookie; CSRF for POST; current authoritative session | Refresh issues bounded memory-only access without rotation/extension; logout revokes current session | Missing/expired/revoked/unverifiable authority fails closed; conflicting logout proofs revoke neither; independent devices survive |
| Provision/enroll, P1-FR-21–23 | Verified per-action operator; new dedicated account; valid password/partial session/grant/CSRF | Confirmed encrypted TOTP, ten initial one-time codes, permission-gated access | No public grant/enrollment authority; expired/replayed grant or code denied; confirmed secret/codes never redisplayed |
| Returning Admin, P1-FR-22–24/28 | Dedicated eligible identity, valid password, current factor, permissions | Separate MFA-verified Django session and permitted read-only account status | Staff flag/public JWT/password alone insufficient; invalid/reused factors, limits, epochs, timeout or storage/key failure deny |
| Operator recovery, P1-FR-25/26 | Verified explicit permission, independent target authorization, hidden input, exact confirmation | Password reset: old sessions deny, MFA preserved. MFA reset: old material/authority deny, new grant and re-enrollment required | Unauthorized actor/target/weak password/output collision/audit failure cannot complete reset; attribution distinguishes verified actor from unverified claim |
| Public access limitation, P1-FR-27 | Unsupported/nonallowlisted phone, missing real SMS ownership, or preserved legacy email-only identity | Persian demo/nonownership/recovery boundary; existing independently valid legacy sessions keep their original policy | No linking/reassignment/bypass; real/unconfirmed legacy users block cutover without separate owner decision; no production phone login simulation |

Professor evaluation is an external use of delivered setup/demo/evidence/report artifacts, not an extra runtime permission. The [current SRS](../specifications/phase-1-srs-v1.1.md) preserves all44 mappings; [Activities](phase-1-activities.md) give state/transaction paths. No later-phase use case is represented as implemented.

![Standalone diagram](diagrams/phase-1-use-cases.svg)

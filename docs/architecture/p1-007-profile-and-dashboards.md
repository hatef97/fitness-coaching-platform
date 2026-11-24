# P1-007 owned profile and dashboards

Complete within ticket scope in the working tree on2026-11-22; actual final results are in [verification](../verification/p1-007/README.md). This is a VS-02
contribution, not formal Phase1 or academic acceptance.

`PATCH /api/v1/me/profile/` accepts only `display_name`, authenticated by the
existing public Bearer session and Django CSRF. Identity comes exclusively from
validated server state. Unknown owner, email, role, status and permission fields
are rejected without mutation. The response is the approved current-account
representation. There is no public user-list/detail or arbitrary profile CRUD.

The HTTP adapter validates input and delegates. `public_auth.sessions.update_owned_profile`
owns the atomic transaction, locks/revalidates its session first, then calls the
accounts update interface. `accounts.services.update_public_display_name` locks
the User, rechecks public eligibility, validates/persists the name and returns
owned state. No cross-module ORM or transactional invariants remain in that view.
The lock serializes a write against replacement and future refresh/logout. A
write authorized before revocation can finish under the approved in-flight
policy; a waiter after committed revocation fails. Database errors return503.

Display names trim outer whitespace, count2–80 Unicode code points and require
at least one Unicode L or Nd character. Internal spaces/ZWNJ and ordinary
punctuation are preserved; no normalization or uniqueness constraint is added.
Controls, surrogates, line/paragraph breaks and Bidi_Control characters fail,
including at the edges. Python and TypeScript share40 named fixtures, including
1/2/80/81 boundaries and supplementary letters. An invalid surrogate fixture is
encoded as code-point numbers so the JSON toolchain never has to parse an
unpaired scalar. It is reconstructed and rejected in each test runtime.

Completion is derived from a valid canonical persisted name, rather than merely
a nonempty value. The two dashboard APIs return only `{account}` after backend
completion and matching-role gates. Coach status remains backend-controlled and
truthful. No coaching actions, statistics, credentials workflow or future fields
are presented. Existing User.display_name and profile/session tables suffice;
there is no new table or migration and no academic table-count interpretation.

The Persian RTL pages are `/complete-profile`, `/account/profile`,
`/athlete/dashboard` and `/coach/dashboard`. They use real APIs and memory-only
access. The name form counts code points, shows Persian errors and retains the
stored value on failure. Names render as React text in bidirectional isolation;
emails are LTR. Account displays clear on identity change, and generations reject
late reads/writes. Reload restoration and logout remain009/010.

```mermaid
flowchart TD
  A[Authenticated Athlete or Coach] --> B[Read own account]
  B --> C{Valid persisted display name?}
  C -- No --> D[Dedicated completion form]
  C -- Yes --> E[Matching dashboard]
  D --> F[CSRF + owned display-name PATCH]
  E --> G[Own profile edit]
  G --> F
  F --> H{Valid name and strict fields?}
  H -- No --> I[Persian error, persisted state unchanged]
  H -- Yes --> J[Atomic lock session, then User]
  J --> K{Still authorized?}
  K -- No --> L[Deny mutation]
  K -- Yes --> M[Persist and return owned state]
  M --> E
```

Use cases: incomplete public actor completes its name; complete actor reads the
correct private dashboard and edits its own name. Wrong role, other-owner input,
invalid completion and revoked authorization do not grant normal access. All44
requirement/acceptance mappings and EXT-01/EXT-02 remain unchanged.

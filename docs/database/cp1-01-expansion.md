# CP1-01 phone identity expansion

P1-020 implements approved schema expansion; it does not itself switch public authentication, establish phone ownership or complete the amendment. P1-021 subsequently applied the full history to a new separate phone-demo volume after observing zero public tables; no pre-existing local application database has been migrated/cut over. Migration rehearsals use the marked disposable PostgreSQL test cluster only. The existing physical catalog remains the historical email runtime until P1-023 introspects the new candidate. Recovery read-only checks confirmed four phone accounts, matching profiles and eight session rows preserved.

| Versioned migration | Expansion / preserved behavior |
| --- | --- |
| accounts/0005_expand_phone_identity | Nullable unique canonical phone, nullable email retaining non-null uniqueness; EMAIL/PHONE_DEMO identity kind with ORM **and SQL** EMAIL default; nullable genuine phone timestamp and separate demo completion timestamp. No old field values/UUIDs/profile references/session rows rewritten. |
| public_auth/0003_expand_phone_challenge | EMAIL/PHONE_DEMO channel with ORM/SQL EMAIL default, nullable phone/email, phone/purpose index and contact/outbox CHECK. Existing email digests/ciphertext/purpose/subject/expiry preserved. |

EMAIL identities require their email and no phone/demo proof; public legacy accounts retain the email-verification prerequisite, and Administrator category/flags/password constraints remain. PHONE_DEMO requires a public role, canonical phone, demo completion, no email and no genuine phone/email verification timestamps. It cannot represent an Administrator. PostgreSQL enforces uniqueness and canonical format even on writes bypassing serializers/model save.

PHONE_DEMO challenges have no email/mail ciphertext/SMTP lease/delivery attempts. Their delivery states can only denote suppressed, invalidated or expired material; the existing mail worker cannot select them as pending/leased messages. This is not an SMS delivery record. Later request/verification implementation must bind the phone/channel into its digest and eligibility checks; this schema does not authorize those flows by itself.

The SQL defaults matter for expand compatibility: old binaries do not supply the new columns. A real failing original-column INSERT test exposed the missing identity-kind database default; it was added and the test passed. A normal Django `default` alone would not preserve that contract. Admin `USERNAME_FIELD` remains email; no global login-field switch or fabricated email is used.

## Data and cutover gate

`scripts/inspect-legacy-inventory.py` performs fixed-target SELECT-only aggregate inventory with PostgreSQL default_transaction_read_only. It observed333accounts across7local databases, all using reserved example.test addresses; this alone does not prove every row's provenance. Three selected historical synthetic identities match their generated manifest/source conventions. **No existing environment is selected for cutover.** A new isolated phone-demo target is the intended candidate.

Before any future old-environment cutover, establish affected identities' synthetic provenance and take a protected backup. A real or unconfirmed account that would lose sign-in blocks that environment pending a separate owner compatibility decision. Confirmed synthetic legacy accounts may retain data/current sessions under their original expiry/revocation rules while new public login becomes phone-only. No guessed phone, merge, reassignment or automatic recovery is provided.

Existing development/demo volumes and unrelated workloads are preserved. Do not copy a production database or credentials into tests. Do not use `down -v`, reset/flush a populated local database, or reverse these migrations after phone rows exist. The backwards state used by the test is an explicitly guarded disposable-database rehearsal, not an operational rollback procedure.

## Actual verification

Records live under `docs/verification/cp1-01/schema/`. The pure phone/email/name suite passed77checks; new source-capture verification raises that focused group to78. The account suite passed156checks. The combined targeted phone schema/challenge/populated migration group passed26checks. The populated rehearsal compares every original field of users/profiles/Admin factor/recovery/Django-session/public-session/challenge rows, including revoked/expiry state, before and after the real history; Administrator password checking also succeeds afterward.

Initial failures, incomplete broader runs and final pinned outcomes remain separate in the schema evidence README. Earlier command records lacked exact source pinning; preserve them honestly as historical observations. Current recorder captures source/lock/approved-contract SHA manifests before and after execution, with source changes visible. No previous email result establishes phone-flow behavior, and none of these checks establishes actual phone ownership or Phase1 acceptance. EXT-01/EXT-02remain unresolved; there are no speculative extra tables.

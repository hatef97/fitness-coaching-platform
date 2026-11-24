# P1-006 D18 session-contract decision

Status: **approved by owner 2026-11-22; implemented and verified within P1-006 scope**. Original proposal/provenance retained below.
Origin: independent P1-006 Spec review and reproduced browser failure.

## Conflicting approved provisions

The [technical plan §6.1](../specifications/phase-1-technical-plan.md#61-approved-sessiontoken-settings--g3g4)
requires a successful authentication that replaces a still-valid browser cookie
context to revoke only that previous browser session transactionally. Other
devices/sessions must remain active. Peer tabs must learn of identity changes.

The same plan §6.2 scopes the sole refresh proof to
`Path=/api/v1/auth/session/`. Section 10.2 requires verification at
`POST /api/v1/auth/registration/verify/` and
`POST /api/v1/auth/login/verify/`. Browsers withhold that cookie on these paths.
After a reload the approved memory-only Bearer token is also gone. Verification
therefore cannot identify and revoke the previous browser session reliably.
Bearer-only revocation does not resolve the reload or peer-tab case.

The real Chromium regression
`tests/e2e/registration-session-replacement.spec.ts` created an account, retained
its HttpOnly cookie, navigated/reloaded, then registered a second account. It
confirmed the old cookie was absent from verification and replayed the old JWT:
expected 401, observed 200. See
[raw run](../verification/p1-006/post-review-browser.json).

No requirement is reopened. This is an implementation-time inconsistency within
the already approved routing/session design. No refresh rotation, reuse-detection,
new login method, or speculative later-phase feature is proposed.

## Recommended concrete amendment

Move the two **verification** POSTs under the existing cookie scope:

| Existing approved route | Proposed replacement |
| --- | --- |
| `/api/v1/auth/registration/verify/` | `/api/v1/auth/session/registration/verify/` |
| `/api/v1/auth/login/verify/` | `/api/v1/auth/session/login/verify/` |

Keep request routes, CSRF bootstrap, refresh/logout routes, the narrowly scoped
HttpOnly refresh cookie, five-minute JWT and 24-hour absolute non-rotating session
policy. Old verification URLs must cease mutating state; an old POST redirect
does not solve proof delivery. No published clients exist; local frontend,
tests, OpenAPI, ticket examples and plan route table would change together only
after approval. Do not silently widen the cookie or retain a second proof cookie.

Once approved, validate/hash the presented old opaque proof, lock its session row
in the agreed order, recheck its live state and create the new User/profile/session
plus old-session revocation in the same transaction. A failed verification or
creation must leave the previous session untouched. Never accept an arbitrary
session ID as authority. Notify peer tabs with secret-free identity-change events
and integrate the later approved restoration/logout/generation policies. Verify
independent contexts remain authorized, old JWT/refresh proofs are denied after
replacement, races cannot resurrect/revoke unrelated sessions, and rollback
preserves the previous valid context.

Alternative requiring approval: widen the existing refresh-cookie path to
`/api/v1/auth/`, retaining the current verification URLs. This sends the credential
to more authentication operations and changes the explicitly approved security
scope. The route amendment above preserves the narrower credential boundary.

## Work preserved and stop state

P1-005/VS-01 is complete. P1-006 is **blocked/incomplete**, with the High
replacement/revocation issue unresolved. Fresh registration/account/profile/session
creation, live authorization and both-role restricted UI are implemented in the
working tree. Three smaller review findings are fixed with executed regressions:
approved authentication metadata/account representation and post-authentication
bootstrap failure navigation. No new architecture amendment has been applied.

User authorization permits approved implementation but explicitly excludes
unapproved requirement/architecture changes and unresolved High acceptance.
The next action is owner approval or selection of a concrete contract resolution,
then implement/retest that resolution and finish P1-006 before its dependents.
No Git operation or application data deletion/reset occurred. EXT-01 and EXT-02
remain independently unresolved; Phase 1 is incomplete.

## Owner authorization and current execution

The owner approved only the recommended two-route amendment, preserving the existing cookie Path and attributes. The login-verification route is recorded for P1-008; P1-006 does not implement login early. The alternative cookie widening is explicitly rejected. Atomic prior-session replacement, failed-OTP preservation, independent contexts, CSRF and stale-response/race verification are required. No refresh rotation/reuse detection or unrelated contract change is authorized. All44 approved requirement/acceptance mappings and EXT-01/EXT-02 remain unchanged.

The stop-state above is historical. P1-006 is now in progress. Original failing evidence is preserved; High resolution remains unverified until the actual required regressions and focused review pass.

## Implemented result

D18 replacement and old-route retirement are implemented. Actual final245 backend/PostgreSQL,4targeted and20broader Chromium checks passed. Original High resolved; focused Standards Medium reporter issue fixed and tested. See [exact evidence/review/limits](../verification/p1-006/d18.md). The historical blocked state is superseded. Login route implementation remains008; refresh/logout HTTP remain009/010. No44 mapping, cookie Path, Q27-A or unrelated requirement changed.

P1-008 continuation2026-11-23local: login verification now implements the approved
route and same transactional browser-session replacement. Actual focused19
PostgreSQL/security and5Chromium checks (4fresh-role/completion journeys plus
cookie-delivery/old-JWT rejection) passed. Retained OpenAPI validated. P1-008
remains incomplete: subsequent full regression/integrated build and process
restoration are blocked by an unresponsive Docker engine. This does not rewrite
P1-006's historical completed evidence. See008verification for exact limits.

P1-008final: the temporary runtime blocker above is resolved.370fullbackend +20focused,11productionpublic+1AdminChromium and4WebKitrerun passed; runtime87Pythonmatches andvalidatedOpenAPI retained. Allprocessesrestored/5originshealthy.008complete within scope;009/010remain next. No D18scope,44mapping,cookiePath orQ27-Achange.

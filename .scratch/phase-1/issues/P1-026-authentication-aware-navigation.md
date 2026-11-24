# P1-026: Authentication-aware brand and public routes

**ID:** P1-026
**Status:** ready-for-human
**Category:** bug
**Priority:** high
**Vertical slice:** VS-07
**Implementation status:** complete
**Blocked by:** None for approved fix; commit/tag requires separate approval.

## Scope

Owner-approved v0.1.3 correction after immutable v0.1.2. Read [contract](../../../docs/specifications/phase-1-patch-013-auth-navigation.md). Fix frontend navigation using existing session state; backend authorization/API/security behavior unchanged. Reproduce then verify both-role logo routes, guest root, authenticated public-route redirects, delayed restoration, incomplete accounts, direct URLs, hard refresh, history, logout and expired/revoked proofs. No UI redesign, migrations, counter reset, new auth system or persistent JWT storage.

## Completion and evidence

- [x] Original profile-logo failure reproduced.
- [x] All required navigation and session behaviors verified with actual frontend/browser/backend/security tests and production type/build.
- [x] Independent Spec/Standards reviews and confirmed fixes recorded.
- [x] Local demo updated; docs/evidence/candidate inventory and durable checkpoint accurate.
- [x] Existing data, private configuration, backups and tags preserved; no commit/tag/deploy/Phase2.

Actual verification:571 PostgreSQL/auth/security passed197.13s,141host passed41.77s,83frontendunits, final type/build passed,13Chromium tests passed26.5s. Independent reviews identified2P2, then1P1+1P2 and1Low advisory; all corrected, fresh final independent recheck0remaining. See [evidence](../../../docs/verification/v0.1.3/README.md) and [manual/setup](../../../docs/setup/v0.1.3-auth-navigation.md). Backend contracts/data untouched, local demo updated. Retain all44 acceptance IDs and the unresolved EXT-01/EXT-02 qualifications. This AI-maintained permanent local record reflects explicit owner authorization; it is not phase or professor acceptance.

## Comments

2026-11-24: Owner clarified this is a new v0.1.3 patch candidate; v0.1.2 is already committed/tagged and must remain unchanged.

2026-11-24 closure: implementation verified; ready-for-human denotes requested candidate review before any commit/tag, not a coding blocker.

2026-11-24 owner checkpoint approval: verified v0.1.3 accepted for local main commit and annotated tag with the requested message/description; external verified Git bundle authorized. This supersedes prior pending commit/tag approval only. No push/remote/deploy/history rewrite/Phase2 or counter reset.

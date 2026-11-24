# v0.1.3 navigation candidate: actual verification

Owner-approved P1-026 correction2026-11-24 over immutable v0.1.2 b108a1c0b2ef075aaa5b70d3e97dda8cea20b9dc. No commit/tag/push/deployment/Phase2 authorized or performed. See [contract](../../specifications/phase-1-patch-013-auth-navigation.md) and [setup/manual steps](../../setup/v0.1.3-auth-navigation.md).

Root cause: Brand always linked `/`, public pages did not restore/check an existing session, and the AuthProvider originally lived only in protected views. Reused that provider once at RootLayout, added a public-route guard and shared role/completion destination, and retained the same publicSession memory-only capability, cookie refresh and backend authority. Brand is noninteractive pending restoration. Public-route redirects replace history; no authentication mutation occurs merely by navigating.

## Executed results

| Record | Actual result |
| --- | --- |
| navigation-red.json / navigation-red-confirmed.json | Both reproduced the original failure. Safe exact diagnostic in the second: expected Athlete dashboard, reached `/`. No OTP value retained. |
| navigation-green.json | Initial both-role logo regression2 passed3.8s. |
| navigation-full.json | Preserved intermediate run:4 passed,2 failed due overly broad Next.js status/alert selectors and early route unregistration in guest fixtures. Scope selectors to main and await completion before removing interception; no product safeguard changed. |
| navigation-fixture-recheck.json | Both corrected guest/outage fixtures passed1.8s. |
| review-red.json | Peer-login finding reproduced. First stale-response fixture timed out because hard navigation changed documents; not accepted as the stale-state reproduction. |
| stale-review-red-confirmed.json | Corrected client-navigation repro failed: obsolete503 response removed the newer dashboard identity. |
| backend-security.json | **571 passed197.13s**, actual isolated PostgreSQL/Redis/backend account/auth/session/security/Admin contracts, expiry/revocation/concurrency/ownership/completion. Source stable. Subsequent corrections were frontend-only; all backend inputs retain these tested bytes. |
| host-security.json | **141 passed41.77s**, host/configuration/production/operator/security contracts. Source stable and backend host inputs unchanged afterward. |
| verified-frontend-unit.json | **83 passed**, five files: existing API/CSRF/session-generation/retry behavior plus four shared destination cases. Earlier overlapping83runs retained, not summed. |
| final-frontend-production-build.json | Final production Next.js type generation, TypeScript and build passed. No dependency change. |
| final-browser.json / final-browser-runner.json | **13 Chromium tests passed26.5s**:9 new navigation/concurrency/error cases and4 existing real phone/OTP/registration/login/profile/reload/logout regressions. Source stable. |

The role cases cover complete/incomplete brand destinations, direct `/`, `/sign-in`, `/register`, hard refresh, client Back/Forward, unchanged HttpOnly session cookie, no new verification/logout requests during navigation, bounded refresh count, logout/Back denial, and DOM observation for guest-form/landing navigation flashes. Guest restoration is held until the loading/no-link/no-form assertions pass. Server revocation is genuine: revoke only the fresh fixture via the CSRF-protected endpoint, then replay its old credential in RAM. Browser expiry expires only that fresh fixture's cookie, not the server clock/database row. The backend suite supplies authoritative JWT and elapsed-session expiry tests. Controlled503/held responses test frontend availability and stale-state handling and are not claimed as genuine server failures. Real cross-tab OTP authentication, obsolete-read and obsolete-save fixtures also passed. No browser private database modification was needed.

Screenshots: only completed profile/account or pre-code form surfaces; all codes/tokens stay transient in RAM, never screenshots/trace/video or persistent evidence. The two navigation profile PNGs and navigation observation files are final-run outputs at shared fixture paths; earlier intermediate copies were replaced before candidate assembly and are not claimed as retained immutable artifacts. Historical v0.1.2 artifacts remain unchanged. No Firefox/WebKit rerun is claimed for this candidate. Shared preview opened a guest landing tab but its snapshot timed out; it was closed and is not counted as successful manual visual evidence. Actual Playwright screenshot/layout observations and journeys are the browser evidence.

## Independent review and corrections

- **Spec:** spec-review.md found2P2: obsolete route read could overwrite persistent provider state; public guest tabs ignored identity notifications. Reproduced the relevant browser failures, added provider/check ordering and peer revalidation.
- **Standards:** standards-review.md found0documented violations,1Low duplication advisory. Reused accountHome in existing completion/OTP/dashboard links and redirects.
- **Focused recheck:** focused-recheck.md found1P1 local401 retry loop in the intermediate notification fix, and1P2 stale unmounted save callback. That intermediate version was not applied to the local app. Mark local/peer identity provenance so only peer notifications restart public checks; guard NameForm callbacks by view lifetime. Both behaviors covered in final passing suite. No separate executed RED of that intermediate401loop or save fixture is claimed.
- **Final fresh independent recheck:** final-focused-recheck.md identified no remaining finding. Source-only independent review; the root agent executed the tests. No Critical/High finding remains unresolved.

Installed diagnosing-bugs, implementation, TDD and code-review skill instructions were read and followed compatibly. No callable Skill-invocation tool exists; no invocation is claimed. User prohibition overrides the implementation skill's commit step. Independent reviews used fresh native agents against the actual working diff and untracked source over v0.1.2. Review reports and failed command evidence remain unchanged.

## Integrity, preservation and limits

Current service/preservation/hash audit is recorded separately. No backend source/model/migration, runtime secret, rate policy, OTP/security contract or Administrator behavior changed. Existing account rows/private configuration/backups, prior commits/tags, v0.1.2 manifest and historical report/evidence artifacts remain preserved. New synthetic journey fixtures are retained rather than resetting/deleting data. No active counter reset or namespace/pepper/key replacement. Four stateless app services were paused only to serialize heavy verification on the2GiBVM, then restored; PostgreSQL/Redis persisted. No Docker/WSL restart/prune/destructive cleanup. All44 acceptance mappings remain stable; this supplies scoped regression evidence, not a new unconditional academic acceptance. EXT-01/EXT-02 unresolved.

## Retrospective

Moving a provider to a longer lifetime requires reviewing every asynchronous writer, not only reads. Order shared reads, suppress callbacks from departed views, and distinguish terminal local invalidation from peer-change revalidation. Keep guest/API-failure fixtures scoped to the visible main region so framework announcers do not mask product behavior. Test client navigation for persistent-provider races; hard navigation creates another document and cannot reproduce that specific failure. Existing browser infrastructure caught these cases without a new dependency, hook, skill modification or backend change.

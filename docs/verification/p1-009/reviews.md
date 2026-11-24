# P1-009 independent source reviews

Fresh native Codex agents reviewed current work against the exact root members of the P1-008 external checkpoint ZIP and `baseline-source-hashes.json`. There is no Git HEAD/diff or invented commit list. Both were read-only source reviews; neither independently ran application tests. Test/build/TLS/documentation work was explicitly pending at review time.

## Standards — /root/p1009_standards_review

Documented-standard findings: none. The reviewer found PostgreSQL checks, Session→User lock order, cookie-only proof, fixed expiry and non-rotation consistent with project rules and technical-plan sections200–224.

Optional judgment: possible Duplicated Code in `publicSession.ts`, where restoration and authorized requests repeated AbortController/15-second timeout/finally cleanup. This was not an acceptance blocker. Implementer accepted the small cleanup, extracting private `withNetworkBudget` without a generic request framework. `typecheck-review-cleanup.json` passed; affected browser regression is still required after cleanup. No independent recheck is claimed.

Standards outcome: **0 hard findings, 1 optional smell**, addressed by implementer.

## Spec — /root/p1009_spec_review

No confirmed Spec/security findings. Source inspection found locked cookie-only non-rotating refresh, capped expiry/no writes/Set-Cookie, generation/account guards, bounded retries and failure display consistent with the technical plan and P1-FR-30.

Pending coverage was explicitly identified: no held-refresh or held-PATCH identity-change assertion in the inspected restoration test. The reviewer found the source defenses present and classified this as a verification gap, not a demonstrated defect; complete cross-tab/race coverage belongs to P1-011. A real held-refresh/peer replacement browser test was added afterward in `restoration-identity.spec.ts`; execution remains pending at this record's creation. Existing P1-006 held-own-account regression will also rerun. Final held-PATCH/replacement coverage remains explicitly allocated to P1-011.

Spec outcome: **0 confirmed findings**, with pending verification retained. Full suite, build, TLS browser, actual schema and final documentation reconciliation must pass before ticket closure. This review does not establish Phase1 or academic acceptance.

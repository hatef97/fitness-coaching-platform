# P2-016 independent review and corrections

2026-12-02. Fixed baseline `145f21df8e94dbc591ad6b4519ef8b9bbdef7ff5`; fresh parallel Codex Standards and Spec contexts reviewed tracked WIP and complete relevant untracked sources, excluding historical SILO evaluation files/private runtime state. Read actual ticket, rules, workflow, approved FR033/035-042/070, TP5/7/10, API and CP2-01. Source inspection only; no reviewer test execution claimed.

## Standards

0documented-standard breaches. One optional Low heuristic: decimal/text/Unicode validation duplicated between `validate_section` and `validate_initial`. Corrected by delegating full initial validation to the common validator. Existing request schema/age/negative cases were included in the actual36-pass affected run. Conventional Django services, transaction gate, JSONB encryption and existing UI/session seams retained; no speculative framework introduced.

## Spec

1. **P1 exact consent/display race:** saving returned current data/revision, including after same-key replay, but the editor kept the older textarea body. Another tab could supply a newer draft that would be shared after consent to the stale visible body. FR036 requires exact section/content scope. Corrected by synchronizing visible draft to the actual returned payload, using its current revision, setting saved state from the real draft and clearing consent. The actual two-tab lost-response/retry browser case failed before this correction and passes afterward in the complete run; no response body or payment fact was fabricated.
2. **P2 retained owner draft:** a SENSITIVE section with no shared body was omitted after closure even when a private draft remained within retention. TP7 preserves latest authorized owner drafts/shared content until deletion/cutoff. Corrected the owner predicate independently of ACTIVE/shared status and added separately labeled retained-private-draft display. Coach denial and existing retention/account/session guards remain.

Fresh independent focused recheck: **0findings**, both fixes resolved; no purge/restore completion inferred. It also read the common-validator correction and supporting regression source. Later routine presentation/test synchronization adds visible confirmed shared revision and waits for it before Coach refresh; no new authorization/state boundary or extra independent recheck claimed.

Review totals: Standards0hard/1optionalLow(corrected); Spec1P1+1P2(corrected); focused recheck0. No unresolved required review finding. Actual commands/results, failed attempts and limitations are indexed in [evidence](README.md).

Later parent diagnosis reproduced an existing P2-015 test-order dependency: process-cached default-disabled Admin URLConf was loaded by an earlier API case. Nine projection tests now use a private combined test URLConf, preserving actual password/TOTP/site permissions and all production routing/settings. The real two-case sequence failed before and passed after the fixture correction. This routine test-isolation correction is parent-reviewed; no additional independent security review is claimed for it.

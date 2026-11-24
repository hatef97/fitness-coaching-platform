# P1-017 review and reproduction outcomes

Fresh read-only Spec and Standards reviewers verified the exact016ZIP SHA256 and all697 source-manifest entries against root archive members. They reviewed the scoped operational/test/documentation delta without inventing Git history, editing code, reading private credentials or running application tests. No application business-module change was found.

## Spec — p1017_spec_review

**One Low finding:** the selected account manifest contained corrupted Persian display names, inconsistent with the real dataset. The API/browser source used correct Persian. The parent reproduced the mismatch with a read-only query against the exact synthetic professor database, then refreshed only documentation names through explicit UTF-8 decoding/encoding. `red-demo-manifest-encoding.json` failed; `green-demo-manifest-encoding.json` and `final-selected-account-check.json` passed. Identities and application data were unchanged. No additional confirmed specification/security/isolation/bypass defect was found.

## Standards — p1017_standards_review

**One P2 finding (the same unique manifest defect):** actual UTF-8 bytes decoded to mojibake, breaching application/documentation/demo consistency. The correction above addresses it. No additional actionable standard breach or worthwhile baseline smell was identified. No separate CODING_STANDARDS.md/CONTRIBUTING.md was present. Original review was read-only; correction execution is parent evidence, not an independent retest claim.

## Independent procedure reproduction — p1017_reproduction_review

The reviewer followed the original guide on the already initialized suitable host, prepared/provisioned another new synthetic fixture and checked93runtime product files/operator-store isolation. The original combined browser command produced **3 passed / 1 timed out**, with an unexplained approximately29.5-minute wall-clock gap inside returning Admin. The error's original stage was masked by cleanup after browser closure. No cause such as host suspension or product defect was established. A separate bounded returning-only run using the same private material **passed1case**, without another public OTP request. All original records and16actual screenshots remain in [independent reproduction](independent-reproduction/README.md).

The guide incorrectly promised order from filename filters. It now invokes recovery, returning and public stages as separate commands with explicit failure checks. The parent executed the corrected sequence with a new fixture: **1recovery +1returning +2public passed**. The original combined command is not relabelled passing. Returning-stage diagnostics now retain safe timestamp/stage metadata, and cleanup cannot mask the original failure. Its affected parent check passed. No independent correction recheck is claimed; the independent report preserves the original procedure's actual result and limits.

## Late configuration diagnosis and source review

Parent source/behavior review of a legacy gateway full-authentication failure identified a mounted signing-key path that was an empty directory. Real focused verification returned503, while normal request delivery still worked; the application correctly failed closed. A preparation regression proved that the script silently accepted directory paths. New file-type checks now reject directories while preserving them;3preparation cases passed after2initial failures. No application security control was relaxed.

The exact empty test directory was preserved under a new name after resolved-path/empty checks; no existing credential file was overwritten. The normal preparation generated the missing synthetic signing key, with zero previously issued gateway public sessions observed. Docker rejected rebinding the changed original path; that failure remains retained. An exclusive new filename holding the same generated key material was selected only in the isolated gateway overlay; original key/configuration and empty directory were preserved. The original limiter namespace was verified unchanged, and the complete affected6browser cases passed afterward. No data reset, JWT/refresh rotation policy or production credential access was introduced.

The parent also tightened browser-file selection to avoid accidentally including the TLS-only file, and scrubbed OTP-bearing DOM before failure snapshots. The earlier HTTP selection's3fail/3pass/1TLSskip is retained; the same TLS scenario separately passed in the11case HTTPS suite. A Windows batch-regex launch failure ran no tests; direct installed Playwright Node CLI produced the intended6case selection. Late small configuration/harness fixes were parent-reviewed, without a claimed independent source retest. Final host92/type checks and actual affected browser checks passed.

## Result and limits

Spec:1Low resolved. Standards:1P2 resolved, shared with Spec. Independent reproduction exposed two procedure/diagnostic issues, corrected and parent-verified. The parent found and corrected a local preparation/configuration readiness defect. **No unresolved Critical/High application finding** was identified. Failed history and finite platform coverage remain explicit. Native Windows WebKit metadata and the extra WebKit cross-site engine-closure diagnostic from015remain limited; actual Linux core flows passed. EXT-01/EXT-02, the report and final44scenario/release gate remain separate from this scoped review.

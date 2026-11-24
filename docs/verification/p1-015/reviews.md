# P1-015 independent source review

Fresh read-only native Codex agents compared the scoped delta with exact root members of the verified014ZIP and015baseline hashes. ZIP SHA256 and relevant original member hashes were verified; Standards also verified all661manifest members. No Git HEAD/diff/commit was invented. Neither agent changed files or ran application tests.

## Spec/security — /root/p1015_spec_review

**Zero actionable specification/security defects.** Reviewed TP8.3 password/session/MFA-version separation, User-first serialization, old-device/code/grant invalidation, mandatory re-enrollment, authorization/target checks, hidden inputs, protected audit and new private grant output. Existing public/Admin separation and generic password-change prohibitions were preserved. Pending architecture/procedure/diagram/full-regression/evidence work was acknowledged as completion work, not an implementation defect.

Nonblocking coverage limit: synchronized new races exercise recovery-code verification against both reset types/orderings; they do not independently demonstrate every enrollment/TOTP/reset interleaving. Shared User-first locking was inspected. Fresh preserved TOTP and fresh old-secret rejection after MFA reset have separate actual tests. No exhaustive interleaving claim.

## Standards — /root/p1015_standards_review

**Zero documented violations; two optional possible Duplicated Code findings.** Common target/operations/authorization/confirmation/failure-audit logic was repeated in the two reset command adapters. Grant generation/exclusive file/flush/fsync/rollback cleanup repeated provisioning behavior. The parent consolidated them during review into the small `management/recovery_command.py` adapter and `grants.py` private presentation boundary. Separate action-specific prompts/services remain explicit; each transaction stays enclosed by the output cleanup context. Existing enrollment imports the shared grant digest. No generic authentication system or installed-skill modification was added.

These small corrections were parent source-reviewed. The affected88 tests and full467 backend tests passed afterward; current-source core browser flows passed in Chromium, Firefox and Linux WebKit, along with the public TLS regression. No independent fix retest is claimed. Exact results and retained failures are in README.md.

The parent also inspected the late test-only Linux driver/browser adapter and cookie diagnostic. Private endpoint capabilities remain excluded; canonical application URLs and assertions are preserved. An actual Chromium cross-site check passed; WebKit engine closure during that extra diagnostic remains an explicit limitation, without an application defect or upstream bug claim. The failed native metadata probe is not promoted to passing evidence. No unresolved Critical/High application finding was identified in these reviews.

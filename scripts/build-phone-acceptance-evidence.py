"""Reconcile stable mappings with actual CP1-01 case IDs, without granting acceptance."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/verification/cp1-01/cumulative"
AMENDED = {2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 27, 28, 29, 30, 33, 37, 38, 42}

# These are deliberately reviewed contributions, not a blanket assertion that
# every case in a module proves every clause in the mapped scenario set.
CONTRIBUTIONS = [
    ("Identity/category/profile and Administrator invariant", "test_identity test_postgresql test_phone_schema test_gate", "public-demonstration-browser-runner.json"),
    ("Canonical Iranian phone/digit normalization; preserved Admin email rules", "test_phone test_email test_phone_schema", "request-profile-browser-corrected-runner.json"),
    ("Canonical phone uniqueness and retained nullable/unique legacy email", "test_phone_schema test_phone_migration test_registration_verification", "phone-schema.json"),
    ("Purpose/role/phone-bound pending challenge, no premature User and real resend", "test_requests test_phone_challenge_schema", "request-profile-browser-corrected-runner.json"),
    ("Atomic phone-demo User/profile/session creation; rollback and competing consumers", "test_phone_registration test_registration_verification", "public-demonstration-browser-runner.json"),
    ("Existing-phone protection and non-destructive legacy/Admin migration", "test_phone_migration test_registration_verification", "phone-schema.json"),
    ("Expiry, five attempts, cooldown/rates, replay, no failed-attempt session replacement", "test_limiter test_requests test_login_verification test_phone_session_contract", "request-profile-browser-corrected-runner.json"),
    ("Generic eligible/ineligible response and code-field behavior; canonical limits", "test_requests test_login_requests test_limiter", "request-profile-browser-corrected-runner.json"),
    ("Real allowlisted local code, decoys, no ownership claim and deployed denial", "test_phone_registration test_phone_session_contract", "public-demonstration-browser-runner.json"),
    ("Both roles complete/incomplete fresh-browser login; stable identity and legacy gate", "test_login_verification test_phone_migration", "returning-login-complete-runner.json"),
    ("JWT claims/lifetime and memory-only access; persistent storage empty", "test_security test_registration_verification", "restoration-foundation-final-runner.json"),
    ("Cookie-only restoration, fixed absolute expiry and nonrotation", "test_refresh", "restoration-foundation-final-runner.json"),
    ("PostgreSQL-authoritative session/user/role and fail-closed dependencies", "test_security test_session_dependencies test_phone_session_contract", "phone-tls-browser-runner.json"),
    ("Revocation and independent-session survival; synchronized refresh/logout races", "test_logout test_phone_session_contract", "logout-browser-runner.json"),
    ("Incomplete profile restrictions and completion after refresh/returning login", "test_profile_api test_login_verification", "restoration-foundation-final-runner.json"),
    ("Actual owned phone/name/role/proof; demo is distinct from phone ownership", "test_profile_api test_phone_registration", "public-demonstration-browser-runner.json"),
    ("Name-only edits persist across reload/logout/new login, foreign mutation denied", "test_profile_api", "public-demonstration-browser-runner.json"),
    ("Unicode/code-point/ZWNJ and invalid input; escaped rendering", "test_display_name test_profile_api", "request-profile-browser-corrected-runner.json"),
    ("Both dashboards use real data and enforce backend category/completion", "test_profile_api", "public-demonstration-browser-runner.json"),
    ("Coach remains UNVERIFIED; public API cannot alter status", "test_profile_api test_registration_verification", "public-demonstration-browser-runner.json"),
    ("Controlled synthetic Admin provisioning after shared User migration", "test_provisioning test_phone_migration", "provision-phone-demo-administrator.json"),
    ("Independent Admin password/MFA gate, throttling, CSRF and permissions", "test_gate test_returning_administration", "admin-returning-browser-runner.json"),
    ("Encrypted TOTP enrollment, replay/attempt protection and no redisclosure", "test_enrollment test_returning_administration", "operator-recovery-browser-runner.json"),
    ("Password plus one-use recovery, atomic competing consumption", "test_recovery_authentication", "operator-recovery-browser-runner.json"),
    ("Operator reset epochs and previous factor/session invalidation", "test_operator_recovery", "operator-recovery-browser-runner.json"),
    ("Protected append-only secret-free security audit and operator identity", "test_operator_recovery test_recovery_authentication", "final-runtime-and-source.json"),
    ("Explicit demo/nonownership/legacy re-login guidance; no reassignment bypass", "test_phone_session_contract test_profile_api", "public-demonstration-browser-runner.json"),
    ("Public phone proof cannot create/promote/login an Administrator", "test_gate test_returning_administration test_phone_schema", "admin-returning-browser-runner.json"),
    ("Identity/proof/role/privilege fields and foreign profile are protected", "test_profile_api test_phone_schema", "request-profile-browser-corrected-runner.json"),
    ("Inactive/revoked/deployed demo identities and unavailable authority fail closed", "test_session_dependencies test_phone_session_contract test_security", "logout-browser-runner.json"),
    ("Modular Next/Django/PostgreSQL integration, no later-phase workflows", "test_public_contract test_profile_api", "public-demonstration-browser-runner.json"),
    ("Shared gateway, trusted proxy, no-cache and hostile-host boundaries", "test_security", "restoration-foundation-final-runner.json"),
    ("Cohesive Persian RTL UI, 360/768/1440, keyboard/focus/contrast and 200% scaling", "", "request-profile-browser-corrected-runner.json"),
    ("CSRF, scoped HttpOnly/Strict cookie, local HTTPS Secure behavior", "test_security test_refresh test_logout", "phone-tls-browser-runner.json"),
    ("Real isolated PostgreSQL target marker, runtime user constraints/concurrency", "test_database_safety test_phone_schema", "final-postgresql-application-regression.json"),
    ("Fresh/populated additive migration and actual 18-table physical catalog", "test_phone_migration test_phone_schema test_phone_challenge_schema", "phone-schema.json"),
    ("Least privilege, no persistent OTP; diagnostic incident contained and guard retested", "test_security test_phone_registration", "actual-reporter-privacy-regression.json"),
    ("Strict dedicated local phone profile, real data/services and safe preparation", "test_public_contract", "restore-candidate-after-final-postgresql.json"),
    ("Actual HTTP OpenAPI export, 11 operations and representative real calls", "test_public_contract", "final-openapi-identity.json"),
    ("SRS v1.1 and current UseCase/Activity/physical/planned ERDs", "", "current-documentation-check.json"),
    ("Executed current suites and source/command/environment identities", "", "final-postgresql-application-regression.json"),
    ("Actual ordered public/Admin demo; independent results retained separately", "", "public-demonstration-browser-runner.json"),
    ("Renewed offline HTML/PDF and human readability/setup/secret review gate", "", ""),
    ("Final all44/eight-deliverable manifest reconciliation after018 approval", "", ""),
]


def main():
    checklist = (ROOT / "docs/specifications/phase-1-acceptance-checklist.md").read_text(encoding="utf-8")
    pairs = [list(p) for p in re.findall(r"^\| (P1-AC-\d{2}) \| (P1-(?:FR|NFR|DEL)-\d{2}) \|", checklist, re.M)]
    baseline = json.loads((ROOT / "docs/verification/p1-015/final-acceptance-mapping-preservation.json").read_text())["approved_mappings"]
    assert pairs == baseline and len(pairs) == len(CONTRIBUTIONS) == 44
    catalog_path = ROOT / "docs/verification/p1-017/cp1-final-application-regression.xml"
    catalog = ET.parse(catalog_path)
    cases = list(catalog.iter("testcase"))
    assert len(cases) == 523 and not any(case.find(tag) is not None for case in cases for tag in ("failure", "error", "skipped"))
    rows = []
    for number, ((acceptance, requirement), (scope, modules, artifact)) in enumerate(zip(pairs, CONTRIBUTIONS), 1):
        selected = [case.get("classname") + "::" + case.get("name") for case in cases if case.get("classname").split(".")[-1] in modules.split()]
        if modules:
            assert selected, acceptance
        if artifact:
            assert (OUT / artifact).is_file(), artifact
        status = "اجرای فعلی و شواهد موجود؛ تطبیق نهایی P1-019 باقی است"
        if number == 33:
            status = "بررسی خودکار/بصری موجود؛ قضاوت انسانی نهایی رابط/گزارش باقی است"
        if number == 42:
            status = "دموی پیاده‌ساز و بازآفرینی مستقل موفق؛ شکست قبلی نرخ محفوظ است"
        if number == 43:
            status = "گزارش و چاپ آفلاین خودکار بررسی شد؛ تأیید انسانی P1-018 باقی است"
        if number == 44:
            status = "P1-019 بعد از تأیید انسانی؛ فاز کامل نیست"
        rows.append({"acceptance_id": acceptance, "requirement_id": requirement,
                     "amendment_treatment": "amended" if number in AMENDED else "regression-or-regenerated-evidence",
                     "status": "evidence-contribution-final-acceptance-pending", "status_fa": status,
                     "observed_contribution": scope, "backend_case_ids": selected,
                     "primary_current_artifact": "docs/verification/cp1-01/cumulative/" + artifact if artifact else None,
                     "limits": "Selected module cases contribute to this set; source/browser/configuration and full clause reconciliation remain separate. No blanket acceptance inferred."})
    value = {"generated_utc": datetime.now(timezone.utc).isoformat(), "candidate": "FCP-P1-CP1-01-CANDIDATE-20261124",
             "approved_pairs_unchanged": True, "amended_sets": 18, "regression_or_regenerated_sets": 26,
             "backend_junit": catalog_path.relative_to(ROOT).as_posix(), "backend_junit_sha256": hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
             "scenarios": rows, "academic_qualification": "EXT-01/02 unresolved;018human/019final pending; no professor/academic acceptance"}
    (OUT / "scenario-evidence.json").write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# CP1-01 current scenario evidence contributions", "", "All44 stable pairs are preserved:18amended/26regression or regenerated. This is an evidence index, not final scenario acceptance. See JSON for actual executed523JUnit case IDs and explicit limits. Old email evidence is historical. Human018/final019/EXT-01/02 remain open.", "", "| Acceptance / requirement | Current contribution | Status |", "| --- | --- | --- |"]
    lines += [f'| {r["acceptance_id"]} / {r["requirement_id"]} | {r["observed_contribution"]} | {r["status_fa"]} |' for r in rows]
    (OUT / "scenario-evidence.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"stable_pairs": len(rows), "amended": len(AMENDED), "regression_or_regenerated": 44-len(AMENDED), "actual_backend_case_catalog": len(cases), "final_acceptance_granted": False}))


if __name__ == "__main__":
    main()

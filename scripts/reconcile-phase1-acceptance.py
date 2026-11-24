"""Produce the final technical44-set assessment from actual CP1-01 evidence.

The clause assessments below are a source/evidence review, not a rule that a
module's passing count automatically accepts every requirement. Academic gates
remain distinct. The final package manifest/verifier accounts for artifact bytes.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CUM = "docs/verification/cp1-01/cumulative/"
P19 = "docs/verification/p1-019/"
RELEASE = "FCP-P1-CP1-01-TECHNICAL-20261124"

# Complete reviewed clauses, including negative behavior and explicit limits.
CLAUSES = [
    "Shared UUID identity and exclusive Athlete/Coach profiles;public Administrator/combined roles and flag inconsistencies rejected;dedicated Administrator has no public business role",
    "National/international/Persian/Arabic phone variants canonicalize;malformed country/landline/spacing/control/bidi inputs rejected on both layers;Administrator and retained email validation unchanged",
    "PostgreSQL phone canonical/unique and identity-context checks;concurrent equivalent identities create one matching profile;nullable legacy/Admin phone and retained unique email preserved",
    "Request creates challenge without User/profile;purpose/channel/originalrole/phone context cannot be substituted;real permitted resend invalidates previous challenge",
    "Both roles create User/profile/session atomically on successful realOTP;rollback/concurrent consumers/replay cannot duplicate or orphan;email and genuine ownership timestamps stayNULL, demo proof distinct",
    "Existing-phone registration neither overwrites nor signs in its account;role/security/profile stay unchanged;populated additive migration preserves UUID/email/profile/MFA/session without linking",
    "Expiry/singleuse/five attempts/cooldown/request/IP/verification limits enforced;failed/expired/ineligible proofs preserve existing session;only allowlisted synthetic challenge codes disclosed and decoys cannot authenticate",
    "Common202/envelope/code shape across legal account-state/purpose matrix;36current-phone request timings observed within existing15s availability budget;canonical shared limiting and forwarding boundaries retain protection, no statistical constant-time claim",
    "Actual generated code shown and consumed through local shared origin;allowlist/exactdemo/loopback/transport peer and deployed flag guards enforced;no SMS or ownership/production authentication simulated",
    "Both roles complete/incomplete fresh-browser login preserve UUID/name/category;wrong/expired/reused/otherpurpose/inactive/Admin credentials denied;legacy absolute session policy and real-user cutover stop explicit",
    "Short JWT valid only with associated current session and Bearer;controlled-time lifetime/claim checks;no access/refresh/OTP material in application persistent browser storage",
    "Real HttpOnly cookie restoration after reload;refresh absent from publicJSON/applicationJavaScript, invalid/expired/revoked context denied;Q27-A fixed credential/absolute expiry without rotation or sliding",
    "Signature/standardclaims/expiry/current User and session checked;missing/revoked/unavailable authority fails closed;backend ownership/category remain authoritative",
    "Logout revokes current authority and clears matching cookie/memory;oldaccess/refresh fail and independent sessions survive;locked refresh/logout and delayed response schedules never resurrect, no retroactive cancellation claim",
    "Incomplete account reaches completion and only approved ownprofile/CSRF/refresh/logout remain;dashboard/category/foreign resources denied before valid name;completion restrictions persist across reload/login/refresh",
    "Own API/UI match persisted phone/name/nullableemail/role/status;demo proof is labeled nonownership and Coach status separate;anonymous/foreign reads and extra sensitive fields denied",
    "Name-only edits persist through reload and returninglogin for both roles;foreign references and readonly fields rejected;invalid names preserve stored state with Persian feedback",
    "2-80codepoint boundaries and supplementary Unicode parity;Persian/Latin/ZWNJ/space/punctuation/duplicates accepted as specified, controls/bidi/invisible-only rejected;markup rendered as escaped text",
    "Both dashboards use genuine ownedbackend data;wrongrole/anonymous/incomplete routes and API access denied;no fabricated statistics or later-phase workflows",
    "New Coach is backend UNVERIFIED;public payload cannot modify credential status;no credentialreview or publiccoach discovery delivered",
    "Authorized one-shot provisioning and private credential input;category/permission/password/hash/bootstrap safeguards;public promotion and unsafe operator attempts denied",
    "Django password partialsession alone cannot authorize Admin;category/permissions/currentfactor/epochs/throttling/CSRF gates enforced;publicJWT and Admincookie do not cross-authorize",
    "Controlled encrypted TOTP enrollment and factor session gate;wrong/expired/replayed/rate-limited factors denied;maintained django-otp used, confirmed secret not redisclosed",
    "Password plus unused protected recovery code required;invalid/missingpassword/reuse and concurrent doubleconsumption denied;initial-only presentation and no ordinary secret logging",
    "Only authorized operator commands can reset;password reset preservesMFA but endsoldsessions, MFA reset endsoldfactors/codes/sessions;controlled reenrollment and no public/password-only recovery bypass",
    "Recovery audit identifies operator/target/action/time/outcome for success anddenial;append-only runtimeprivilege and inaccessible privileged projection;no credential values or general auditdashboard",
    "Persian demo/nonownership and legacy re-login limitations explicit;no public linking/reassignment/alternate recovery;no existing environment cutover, real/unconfirmed affectedusers require separate decision",
    "Public phone proof cannot create/promote/authenticate Admin;Admin remains independent email/password/TOTP/recovery;distinct synthetic fixtures and category/flag/phone identity invariants tested after migration",
    "Authoritative owner/role/completion and name-only mutation;forged identity/proof/timestamps/phone/email/flags/verification fields rejected;foreign User references neither read nor mutate anotheraccount",
    "Current account/session eligibility checked each request;copied demo identity/JWT/refresh denied by deployed policy;inactive/revoked/dependency errors fail closed with generic UI",
    "Four Django domain modules within ModularMonolith and genuine Next/Django/PostgreSQL journeys;UI bypass does not bypass backend rules;future Channels/chat/later-phase scope not implemented",
    "One Caddy origin routes frontend/API/Admin/static correctly;trusted forwarding/host/no-cache boundaries inspected and exercised;future WebSocket routing documented only, no socket-test claim",
    "Persian RTL/LTR coherent real-data UI and human-approved screenshots;entry and authenticated completion/profile/dashboard/loading/error/validation/empty/saved states checked at360/768/1440 and200%zoom-equivalent reflow;keyboard enabledcontrols/labels/reducedmotion/computedcontrast verified, no exhaustiveWCAG/nativeChromeUIzoom claim",
    "Unsafe public/Admin requests require valid CSRF;scoped HttpOnly/Strict/hostonly cookies and localHTTPS Secure behavior observed;production HTTPS/CORS/proxy separation checked, localprivateCA is notdeployment proof",
    "PostgreSQL used for DB integration and migration/concurrency;marker/role/internalnetwork hooks reject runtime DB/reuse/no-migrations shortcuts;pure tests separate and sevenlegacy DBs/data retained",
    "Fresh/populated additive migrations and real physical18table catalog agree;User/domain/security/framework and plannedconceptual ERD clearly separated;EXT-01 academic12table interpretation unresolved and not waived",
    "Authoritative validation/escaping/leastprivilege and demo mode boundaries;transientOTP stays out of final usable evidence and storage;historical diagnostic incident invalidated/redacted, wholebody guard and actualreporter regression plus human/finite scans verified",
    "Safe dedicated phone-demo setup with real PostgreSQL/Redis/sharedorigin;explicit private allowlist/profile/peer guards reject unsafe combinations;no paidSMS/inbox dependency or datareset, independent reproduction on existinghost recorded",
    "Actual11operation HTTP OpenAPI agrees with delivered schema;representative realcalls and protectedvendoredSwagger observed;request/response/CSRF/errors and no later-phase routes documented",
    "Current SRSv1.1 preserves all44approved requirement rows and originalv1.0 history;UseCase/Activity/architecture/migration/physical/planned diagrams match observed application;implemented/planned/unresolved differences and EXT qualifications explicit",
    "Executed523PG/165host/62unit/type/build/browser/security/operator results bound to source and locks;additional12timing and rendered2cases close audit gaps;commands/dates/environment/failures/skips/fixturelimits disclosed without summing overlapping suites",
    "Actual independent newAdmin recovery/returningMFA and both public-role phone demonstrations passed;setup/sampleprivate handling and ownership/production/legacy limits explicit;existinghost reproduction is not cleanOS/deployment proof",
    "Exact46pageHTML/PDF pair ownerhumanPASS and immutable hashes preserved;final status-only derivative retains approvedstyle/assets and gets offline/print/input checks;selfcontainedPersian report covers all required sections, safe screens and setup, application itself is notoffline",
    "All44stable mappings and eight technical delivery obligations reconciled;local reproducible source/locks/images/artifacts/checkpoint manifest, no selfhash or inventedGit release;unqualifiedphase/academic/professoracceptance remains blocked by EXT-01/02 and Phase2 notstarted",
]

EXTRA = {
    8: [P19 + "current-phone-timing.json", P19 + "phone-request-timing-observations.json"],
    33: [P19 + "authenticated-surfaces-complete.json", P19 + "authenticated-surfaces-complete/athlete.json",
         P19 + "authenticated-surfaces-complete/coach.json", P19 + "navigation-frontend-image-build.json"],
    36: [CUM + "final-phone-schema.json", "docs/database/phase-1-physical-erd.md", "docs/database/phase-1-planned-conceptual-erd.md"],
    37: [CUM + "human-review.json", CUM + "browser-privacy-incident.md", CUM + "actual-reporter-privacy-regression.json"],
    38: ["docs/demo/phase-1-phone-professor-demonstration.md", CUM + "independent-reproduction/README.md"],
    39: [CUM + "final-openapi-identity.json", CUM + "final-api-probes.json", "docs/api/phase-1-openapi.json"],
    40: ["docs/specifications/phase-1-srs-v1.1.md", "scripts/verify-phase1-documentation.py"],
    41: [CUM + "final-postgresql-application-regression.json", CUM + "final-host.json", CUM + "final-frontend-unit.json", P19 + "current-phone-timing.json"],
    42: [CUM + "independent-reproduction/public-final.json", CUM + "independent-reproduction/operator-recovery.json", CUM + "independent-reproduction/admin-returning.json"],
    43: [CUM + "human-review.json", "docs/reports/archive/cp1-01-human-approved-20261124/phase-1-professor-report.html",
         "docs/reports/archive/cp1-01-human-approved-20261124/phase-1-professor-report-print.pdf"],
    44: ["docs/PROJECT_RULES.md", ".scratch/phase-1/issues/P1-019-acceptance-reconciliation-and-release-checkpoint.md"],
}


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def passing(name):
    value = read(name)
    if value.get("exit_code") != 0:
        raise ValueError("Required successful record did not pass: " + name)


def main():
    previous = read(CUM + "scenario-evidence.json")
    checklist = (ROOT / "docs/specifications/phase-1-acceptance-checklist.md").read_text(encoding="utf-8")
    rows = [line.split("|") for line in checklist.splitlines() if re.match(r"^\| P1-AC-\d{2} \|", line)]
    baseline = read("docs/verification/p1-015/final-acceptance-mapping-preservation.json")["approved_mappings"]
    assert [[r[1].strip(), r[2].strip()] for r in rows] == baseline and len(rows) == len(CLAUSES) == 44
    human = read(CUM + "human-review.json")
    assert human["status"] == "passed-human-review" and human["reviewer"] == "Project owner (user)"
    for item in human["artifacts"]:
        assert hashlib.sha256((ROOT / item["approved_immutable_copy"]).read_bytes()).hexdigest() == item["sha256"]
    for name in [CUM + "final-postgresql-application-regression.json", CUM + "final-host.json",
                 CUM + "final-frontend-unit.json", P19 + "current-phone-timing.json",
                 P19 + "authenticated-surfaces-complete.json", P19 + "navigation-frontend-image-build.json"]:
        passing(name)
    timings = read(P19 + "phone-request-timing-observations.json")
    assert timings["cases"] == 12 and timings["samples"] == 36 and timings["same_generic_shape_across_all_states_and_purposes"]
    for role in ("athlete", "coach"):
        observed = read(P19 + f"authenticated-surfaces-complete/{role}.json")["observations"]
        assert len(observed) == 48 and len({x["view"] for x in observed}) == 8
        assert all(x["noOverflow"] and x["reducedMotionViolations"] == x["unlabeledInputs"] == 0 for x in observed)
    catalogs = ["docs/verification/p1-017/cp1-final-application-regression.xml", "docs/verification/p1-017/p1019-phone-request-timing.xml"]
    actual = set()
    timing_ids = []
    for name in catalogs:
        for case in ET.parse(ROOT / name).iter("testcase"):
            assert not any(case.find(tag) is not None for tag in ("failure", "error", "skipped"))
            identity = case.get("classname") + "::" + case.get("name")
            actual.add(identity)
            if name == catalogs[1]: timing_ids.append(identity)
    scenarios = []
    for number, (row, origin, assessment) in enumerate(zip(rows, previous["scenarios"], CLAUSES), 1):
        acceptance, requirement, criterion = (row[index].strip() for index in (1, 2, 3))
        assert origin["acceptance_id"] == acceptance and origin["requirement_id"] == requirement
        case_ids = origin["backend_case_ids"] + (timing_ids if number == 8 else [])
        assert set(case_ids) <= actual
        refs = [p for p in [origin.get("primary_current_artifact"), *EXTRA.get(number, [])] if p]
        assert refs and all((ROOT / p).is_file() for p in refs)
        qualified = number in {36, 44}
        scenarios.append({"acceptance_id": acceptance, "requirement_id": requirement,
            "amendment_treatment": origin["amendment_treatment"], "approved_acceptance_criterion": criterion,
            "status": "technically-verified-academic-qualification" if qualified else "passed-technical",
            "status_fa": "فنی تأیید؛ وابستگی دانشگاهی حل‌نشده" if qualified else "پذیرش فنی تأیید شد",
            "reviewed_clauses": assessment.split(";"), "backend_case_ids": case_ids,
            "evidence_refs": refs, "academic_dependencies": ["EXT-01", "EXT-02"] if number == 44 else ["EXT-01"] if number == 36 else [],
            "assessment_method": "Manual source/evidence clause review plus referenced actual tests/human record; module counts alone do not establish acceptance."})
    result = {"release_identifier": RELEASE, "reconciled_utc": datetime.now(timezone.utc).isoformat(),
        "baseline": "Approved revision0.3/CP1-01v1.0; Q27-A and D18 retained", "stable_pairs_unchanged": True,
        "amended_sets": 18, "regression_or_regenerated_sets": 26,
        "summary": {"scenario_sets": 44, "passed_technical": 42, "technically_verified_academic_qualification": 2,
                    "failed_technical": 0, "unverified_technical": 0},
        "scenarios": scenarios, "case_catalogs": catalogs,
        "human_report_review": {"status": human["status"], "record": CUM + "human-review.json", "scope": "Original exact reportpair approved; final status derivative verified separately without claiming another human review"},
        "external_dependencies": [{"id": "EXT-01", "status": "unresolved", "impact": "12table academic interpretation; physical18table technicalschema not academicwaiver"},
                                  {"id": "EXT-02", "status": "unresolved", "impact": "Academic deadline conflict; no confirmed deliverycalendar"}],
        "unqualified_phase_completion": False, "professor_acceptance": False, "phase2_started": False,
        "limits": "Technical local university-demo scope, not productionphoneownership/SMS or unqualified academiccompliance. Finalartifact/manifest consistency is independently verified by the release checker. Failures/privacyincident/finitecoverage/fixturelimits retained."}
    destination = ROOT / "docs/releases/phase-1-acceptance.json"
    with destination.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    text = ["# Phase1 final technical acceptance reconciliation", "", "42technicalPassed +2technicallyverifiedwithacademicqualifications.44stablepairs,18amended/26regressed. EXT-01/02unresolved; no unconditionalphase/professoracceptance. See JSON for exact approvedcriteria, reviewedclauses, actual executedcaseIDs and evidence paths. Human018PASS recorded separately; finalmanifest checks artifact consistency. Historical failures remain visible.", "", "| Acceptance / requirement | Technical result | Reviewed clauses |", "| --- | --- | --- |"]
    text += [f'| {r["acceptance_id"]} / {r["requirement_id"]} | {r["status"]} | ' + "; ".join(r["reviewed_clauses"]) + " |" for r in scenarios]
    (ROOT / P19 / "acceptance-reconciliation.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"]))


if __name__ == "__main__":
    main()

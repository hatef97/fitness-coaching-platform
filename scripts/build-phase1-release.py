"""Assemble a reproducible local technical manifest after actual verification.

No self-referential hashes, Git actions, data changes or publication. Volatile
ticket/checkpoint closure and the archive's detached metadata are kept outside
the hashed artifact inventory; the external checkpoint preserves those records.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUM = "docs/verification/cp1-01/cumulative/"
P19 = "docs/verification/p1-019/"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-record", required=True)
    args = parser.parse_args()
    source_record = read(args.source_record)
    assert source_record["exit_code"] == 0 and not source_record["source_identity"]["changed_during_command"]
    identity = source_record["source_identity"]["after"]
    source = read(identity["manifest"])
    assert hashlib.sha256(json.dumps(source["files"], sort_keys=True, separators=(",", ":")).encode()).hexdigest() == identity["sha256"]
    files = {item["path"] for item in source["files"]}
    for item in source["files"]:
        assert hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"], "Public source changed after identity: " + item["path"]
    passing = [CUM + "final-postgresql-application-regression.json", CUM + "final-host.json", CUM + "final-frontend-unit.json",
        P19 + "current-phone-timing.json", P19 + "navigation-frontend-image-build.json", P19 + "final-typecheck.json",
        P19 + "authenticated-surfaces-complete.json", P19 + "non-otp-surface-regression.json",
        P19 + "final-report-build.json", P19 + "final-report-structure.json", P19 + "final-offline-report.json",
        P19 + "final-artifact-inspection-command.json", args.source_record]
    browsers = [CUM + "request-profile-browser-corrected-runner.json", CUM + "returning-login-complete-runner.json",
        CUM + "restoration-foundation-final-runner.json", CUM + "logout-browser-runner.json",
        CUM + "firefox-demonstration-runner.json", CUM + "linux-webkit-demonstration-runner.json",
        CUM + "phone-tls-browser-runner.json", CUM + "independent-reproduction/public-final-runner.json",
        CUM + "independent-reproduction/operator-recovery-runner.json", CUM + "independent-reproduction/admin-returning-runner.json",
        P19 + "authenticated-surfaces-complete-runner.json", P19 + "non-otp-surface-regression-runner.json", P19 + "final-offline-report-runner.json"]
    for name in passing:
        record = read(name)
        assert record["exit_code"] == 0, name
        for boundary in ("before", "after"):
            captured = record.get("source_identity", {}).get(boundary)
            if captured: files.add(captured["manifest"])
    for name in browsers:
        stats = read(name)["stats"]
        assert stats["expected"] > 0 and stats["unexpected"] == stats["skipped"] == stats["flaky"] == 0, name
    acceptance = read("docs/releases/phase-1-acceptance.json")
    for row in acceptance["scenarios"]:
        # Tickets express workflow status, not the runnable release contents.
        files.update(name for name in row["evidence_refs"] if not name.startswith(".scratch/"))
    files.update(passing + browsers + acceptance["case_catalogs"])
    files.update(item["path"] for item in read("docs/reports/phase-1-report-inputs.json")["files"])
    public = ["README.md", "docs/releases/README.md", "docs/releases/phase-1-acceptance.json",
        "docs/reports/phase-1-professor-report.html", "docs/reports/phase-1-report-inputs.json", "docs/reports/phase-1-cp1-01-ui-review.html",
        "docs/demo/phase-1-phone-professor-demonstration.md", "docs/demo/phase-1-phone-demo-accounts.json",
        P19 + "acceptance-reconciliation.md", P19 + "README.md", P19 + "reviews.md", P19 + "runtime-source.json",
        P19 + "source-applicability.json", P19 + "final-service-health.json", P19 + "layout-fixture-guard-check.json",
        P19 + "closure-service-health.json", P19 + "observed-tooling.json",
        P19 + "final-offline-report/phase-1-professor-report-print.pdf", P19 + "final-offline-report/observations.json",
        P19 + "final-offline-report/artifact-inspection.json", P19 + "report-scope-comparison.json",
        CUM + "human-review.json", CUM + "external-checkpoint-final.json"]
    files.update(public)
    files.add(identity["manifest"])
    for item in read(CUM + "human-review.json")["artifacts"]:
        files.add(item["approved_immutable_copy"])
    rows = []
    for name in sorted(files):
        path = (ROOT / name).resolve()
        assert path.is_relative_to(ROOT) and not ({".local", ".git"} & set(path.relative_to(ROOT).parts)) and path.is_file(), name
        rows.append({"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size})
    runtime = read(P19 + "runtime-source.json")
    obligations = [
        ("integrated_application", [P19 + "runtime-source.json", P19 + "final-service-health.json", P19 + "authenticated-surfaces-complete.json"]),
        ("preserved_functionality", [CUM + "final-postgresql-application-regression.json", P19 + "source-applicability.json"]),
        ("technical_academic_documentation", ["docs/specifications/phase-1-srs-v1.1.md", "docs/database/phase-1-physical-erd.md", "docs/api/phase-1-openapi.json"]),
        ("actual_tests_and_instructions", [P19 + "README.md", CUM + "final-host.json", P19 + "current-phone-timing.json"]),
        ("persian_professor_report", ["docs/reports/phase-1-professor-report.html", P19 + "final-offline-report.json", CUM + "human-review.json"]),
        ("reproducible_demo", ["docs/demo/phase-1-phone-professor-demonstration.md", CUM + "independent-reproduction/README.md"]),
        ("acceptance_checklist", ["docs/releases/phase-1-acceptance.json", "docs/specifications/phase-1-acceptance-checklist.md"]),
        ("identified_local_checkpoint", [identity["manifest"], CUM + "external-checkpoint-final.json", "docs/releases/README.md"]),
    ]
    result = {"release_identifier": acceptance["release_identifier"], "assembled_utc": datetime.now(timezone.utc).isoformat(),
        "kind": "local-technical-delivery-uncommitted-unpublished", "scope_amendment": "CP1-01v1.0",
        "technical_scope_complete": True, "unqualified_phase_completion": False, "professor_acceptance": False,
        "phase2_started": False, "git_or_deployment_actions": [], "source_identity": identity,
        "runtime_images": runtime["images"], "locks": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in ("backend/uv.lock", "frontend/package-lock.json")},
        "observed_tooling": read(P19 + "observed-tooling.json")["observed_versions"],
        "acceptance_summary": acceptance["summary"], "external_dependencies": acceptance["external_dependencies"],
        "delivery_obligations": [{"id": key, "technical_status": "verified", "evidence_refs": refs} for key, refs in obligations],
        "required_passing_command_records": passing, "required_passing_browser_records": browsers, "files": rows,
        "checkpoint_policy": "Manifest and detachedSHA256 identify matching local contents; final externalZIP metadata records archiveSHA/CRC/byteverification after creation and is not self-referential. Tickets/progress and archiveclosure metadata remain in that checkpoint, not immutable runtime inventory.",
        "limits": "EXT-01/02unresolved, no unqualified academic/professor acceptance; phone-demo is not phoneownership/productionSMS; finite tests and historical incident/failed attempts retained. Currentquota and naturalcapacity are recorded; never reset limits for a demonstration."}
    destination = ROOT / "docs/releases/phase-1-release-manifest.json"
    with destination.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    checksum = hashlib.sha256(destination.read_bytes()).hexdigest()
    destination.with_suffix(".sha256").write_text(checksum + "  phase-1-release-manifest.json\n", encoding="utf-8")
    print(json.dumps({"release_identifier": result["release_identifier"], "hashed_files": len(rows), "manifest_sha256": checksum,
        "technical_obligations": 8, "unqualified_academic_acceptance": False, "phase2_started": False}))


if __name__ == "__main__":
    main()

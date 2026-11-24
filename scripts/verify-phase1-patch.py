"""Read-only v0.1.1 candidate integrity/verification gate; never operates Docker or Redis."""
import hashlib
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
BASE = "467868007923545883a345f237191f3b0243c91c"
TAG = "3d4103a658053410de17ee55f714f47793111764"
NAME = "docs/releases/phase-1-v0.1.1-candidate.json"
EXCLUDED = {NAME, NAME.removesuffix(".json") + ".sha256",
    "docs/verification/v0.1.1/candidate-verification.json",
    "docs/verification/v0.1.1/external-checkpoint.json",
    "docs/implementation/phase-1-progress.md",
    ".scratch/phase-1/issues/P1-024-local-demo-otp-limits-and-retry-feedback.md"}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def main():
    assert (ROOT / NAME).is_file(), "Candidate manifest has not been assembled"
    manifest = read(NAME)
    assert manifest["candidate"] == "v0.1.1" and manifest["committed"] is False
    assert manifest["active_demo_counter_reset"] is False and manifest["phase2_started"] is False
    assert git("rev-parse", "HEAD").decode().strip() == BASE
    assert git("rev-parse", "v0.1.0").decode().strip() == TAG
    assert git("rev-parse", "v0.1.0^{commit}").decode().strip() == BASE
    assert git("branch", "--show-current").decode().strip() == "main"
    assert not git("diff", "--cached", "--name-only").strip()
    assert not git("tag", "--list", "v0.1.1").strip()
    assert not git("remote").strip()
    raw = (ROOT / NAME).read_bytes()
    expected = (ROOT / (NAME.removesuffix(".json") + ".sha256")).read_text().split()[0]
    assert hashlib.sha256(raw).hexdigest() == expected
    rows = {row["path"]: row for row in manifest["delta_files"]}
    changed = {name.decode() for name in git("diff", "--name-only", "-z", "v0.1.0").split(b"\0") if name}
    assert not any(name.startswith(("docs/reports/", "docs/verification/")) for name in changed), "Historical artifacts must remain unchanged"
    changed.update(name.decode() for name in git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0") if name)
    assert changed - EXCLUDED == set(rows), "Candidate delta is incomplete or contains stale files"
    for name, row in rows.items():
        path = (ROOT / name).resolve()
        assert path.is_relative_to(ROOT) and path.is_file() and not path.is_symlink()
        assert not {".local", "node_modules", ".venv", ".next", "__pycache__"} & set(Path(name).parts)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], name
    for name in manifest["unchanged_baseline_files"]:
        assert (ROOT / name).read_bytes() == git("show", "v0.1.0:" + name), name
    for name in ("docs/specifications/phase-1-specification.md", "docs/specifications/phase-1-acceptance-checklist.md"):
        pattern = r"^\| (P1-(?:FR|NFR|DEL|AC)-\d+) \|"
        current = re.findall(pattern, (ROOT / name).read_text(encoding="utf-8"), re.M)
        original = re.findall(pattern, git("show", "v0.1.0:" + name).decode("utf-8"), re.M)
        assert current == original and len(current) == 44
    for name in manifest["passing_command_records"]:
        record = read(name)
        assert record["exit_code"] == 0 and not record["source_identity"]["changed_during_command"], name
    for name, expected_count in manifest["passing_browser_records"].items():
        stats = read(name)["stats"]
        assert stats["expected"] == expected_count and all(stats[key] == 0 for key in ("unexpected", "skipped", "flaky")), name
    assert read("docs/verification/v0.1.1/active-counters-preserved.json")["aggregate_dump_digest_unchanged"] is True
    assert read("docs/verification/v0.1.1/preservation-and-health.json")["active_demo_counter_reset"] is False
    assert manifest["external_dependencies_unresolved"] == ["EXT-01", "EXT-02"]
    print(json.dumps({"candidate": "v0.1.1", "delta_files_verified": len(rows), "stable_requirement_acceptance_pairs": 44,
        "baseline_commit_and_tag_unchanged": True, "active_demo_reset": False,
        "staged_files": 0, "new_tag_created": False, "phase2_started": False,
        "status": "Candidate consistency passed; owner review required before commit/tag; no professor acceptance."}))


if __name__ == "__main__":
    main()

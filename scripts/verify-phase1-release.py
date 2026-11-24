"""Fail closed on inconsistent local technical delivery; no Git/network/data writes."""
from collections import Counter
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/releases/phase-1-release-manifest.json"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.scripts = 0
        self.external = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "img":
            self.images.append(hashlib.sha256(attrs["src"].encode()).hexdigest())
        if tag == "script":
            self.scripts += 1
        if tag in {"img", "link", "script", "iframe"}:
            for key in ("src", "href"):
                if attrs.get(key) and not attrs[key].startswith(("data:", "#")):
                    self.external.append(tag)


def main():
    assert MANIFEST.is_file(), "Final local release manifest is not yet assembled"
    manifest = read("docs/releases/phase-1-release-manifest.json")
    assert manifest["technical_scope_complete"] is True
    assert manifest["unqualified_phase_completion"] is False and manifest["professor_acceptance"] is False
    assert manifest["phase2_started"] is False and manifest["git_or_deployment_actions"] == []
    assert {x["id"]: x["status"] for x in manifest["external_dependencies"]} == {"EXT-01": "unresolved", "EXT-02": "unresolved"}
    names = [entry["path"] for entry in manifest["files"]]
    assert len(names) == len(set(names)) and "docs/releases/phase-1-release-manifest.json" not in names
    for item in manifest["files"]:
        path = (ROOT / item["path"]).resolve()
        assert path.is_relative_to(ROOT) and not ({".local", ".git"} & set(path.relative_to(ROOT).parts))
        assert path.is_file() and digest(path) == item["sha256"], "Delivery artifact changed: " + item["path"]
    checksum = (ROOT / "docs/releases/phase-1-release-manifest.sha256").read_text(encoding="utf-8").split()[0]
    assert checksum == digest(MANIFEST), "Detached manifest checksum differs"
    acceptance = read("docs/releases/phase-1-acceptance.json")
    baseline = read("docs/verification/p1-015/final-acceptance-mapping-preservation.json")["approved_mappings"]
    actual_pairs = [[row["acceptance_id"], row["requirement_id"]] for row in acceptance["scenarios"]]
    assert actual_pairs == baseline and len(actual_pairs) == 44
    text = (ROOT / "docs/specifications/phase-1-acceptance-checklist.md").read_text(encoding="utf-8")
    assert [list(pair) for pair in re.findall(r"^\| (P1-AC-\d{2}) \| (P1-(?:FR|NFR|DEL)-\d{2}) \|", text, re.M)] == baseline
    counts = Counter(row["status"] for row in acceptance["scenarios"])
    assert counts == {"passed-technical": 42, "technically-verified-academic-qualification": 2}
    catalog = set()
    for name in acceptance["case_catalogs"]:
        for case in ET.parse(ROOT / name).iter("testcase"):
            assert not any(case.find(tag) is not None for tag in ("failure", "error", "skipped"))
            catalog.add(case.get("classname") + "::" + case.get("name"))
    for row in acceptance["scenarios"]:
        assert row["reviewed_clauses"] and row["evidence_refs"]
        assert set(row["backend_case_ids"]) <= catalog
        assert all((ROOT / ref).is_file() for ref in row["evidence_refs"])
    assert len(manifest["delivery_obligations"]) == 8
    for item in manifest["delivery_obligations"]:
        assert item["technical_status"] == "verified" and item["evidence_refs"]
        assert all((ROOT / ref).is_file() for ref in item["evidence_refs"])
    for name in manifest["required_passing_command_records"]:
        assert read(name)["exit_code"] == 0, "Required command failed: " + name
    for name in manifest["required_passing_browser_records"]:
        stats = read(name)["stats"]
        assert stats["expected"] > 0 and stats["unexpected"] == stats["skipped"] == stats["flaky"] == 0
    human = read("docs/verification/cp1-01/cumulative/human-review.json")
    assert human["status"] == "passed-human-review" and human["reviewer"] == "Project owner (user)"
    for item in human["artifacts"]:
        assert digest(ROOT / item["approved_immutable_copy"]) == item["sha256"]
    original = (ROOT / human["artifacts"][0]["approved_immutable_copy"]).read_text(encoding="utf-8")
    final = (ROOT / "docs/reports/phase-1-professor-report.html").read_text(encoding="utf-8")
    a, b = Assets(), Assets()
    a.feed(original)
    b.feed(final)
    assert a.images == b.images and len(b.images) == 18, "Approved screenshots/diagrams changed"
    assert re.findall(r"<style>(.*?)</style>", original, re.S) == re.findall(r"<style>(.*?)</style>", final, re.S), "Approved report styling changed"
    assert b.scripts == 0 and b.external == []
    inputs = read("docs/reports/phase-1-report-inputs.json")
    assert inputs["report_sha256"] == digest(ROOT / "docs/reports/phase-1-professor-report.html")
    assert all(digest(ROOT / item["path"]) == item["sha256"] for item in inputs["files"])
    print(json.dumps({"technical_scenarios_passed": 42, "technical_scenarios_academically_qualified": 2,
        "stable_pairs": 44, "delivery_obligations_verified": 8, "hashed_delivery_files": len(names),
        "human018approval_preserved": True, "approved_report_style_and_18assets_unchanged": True,
        "external_dependencies_unresolved": ["EXT-01", "EXT-02"],
        "unqualified_academic_or_professor_acceptance": False, "phase2_started": False}))


if __name__ == "__main__":
    main()

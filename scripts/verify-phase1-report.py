"""Validate standalone report structure, embedded assets and actual input provenance."""
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/reports/phase-1-professor-report.html"
SECTIONS = {"scope", "requirements", "interfaces", "architecture", "database", "security",
            "verification", "screenshots", "demonstration", "limitations", "provenance", "font-license"}


class ReportParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root = {}
        self.ids = set()
        self.images = []
        self.external_assets = []
        self.scripts = 0
        self.text = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "html":
            self.root = attrs
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "img":
            self.images.append(attrs)
        if tag == "script":
            self.scripts += 1
        if tag in {"img", "script", "iframe", "link", "source", "video", "audio"}:
            for name in ("src", "href", "srcset", "poster"):
                if attrs.get(name) and not attrs[name].startswith(("data:", "#")):
                    self.external_assets.append({"tag": tag, "attribute": name})

    def handle_data(self, data):
        self.text.append(data)


def main():
    assert REPORT.is_file(), "Standalone professor report is missing"
    source = REPORT.read_text(encoding="utf-8")
    document = ReportParser()
    document.feed(source)
    assert document.root.get("lang") == "fa" and document.root.get("dir") == "rtl"
    assert SECTIONS <= document.ids, "Missing required report sections"
    assert not document.external_assets and document.scripts == 0, "Report depends on external/active assets"
    assert len(document.images) >= 10 and all(img.get("alt") and img.get("src", "").startswith("data:image/") for img in document.images)
    assert "data:font/woff2;base64," in source and "@media print" in source
    text = " ".join(document.text)
    assert "Path.Replace('\\','/')" in text and "Path.Replace('','/')" not in text, "Rendered PowerShell path normalization was corrupted"
    prepare = "node scripts/prepare-database-tests.mjs"
    database_test = "docker compose -f infra/compose.test.yaml"
    assert prepare in text and text.index(prepare) < text.index(database_test), "Standalone PostgreSQL test instructions omit isolated target preparation"
    for token in ("EXT-01", "EXT-02", "D18", "Q27", "PostgreSQL", "Next.js", "Django"):
        assert token in text, "Missing essential technical/qualification content"
    for number in range(1, 45):
        assert f"P1-AC-{number:02}" in text, "Missing stable acceptance trace"
    manifest = json.loads((ROOT / "docs/reports/phase-1-report-inputs.json").read_text(encoding="utf-8"))
    for item in manifest["files"]:
        path = (ROOT / item["path"]).resolve()
        assert path.is_relative_to(ROOT) and ".local" not in path.relative_to(ROOT).parts
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"], "Report input changed: " + item["path"]
    assert manifest["report_sha256"] == hashlib.sha256(REPORT.read_bytes()).hexdigest()
    print(json.dumps({"required_sections": len(SECTIONS), "embedded_images_diagrams": len(document.images),
        "acceptance_traces": 44, "external_required_assets": len(document.external_assets),
        "scripts": document.scripts, "verified_input_files": len(manifest["files"]),
        "status": "Structural/input checks passed; actual offline browser/print/manual review remain separate"}))


if __name__ == "__main__":
    main()

"""Finite private-synthetic-value scan and PDF geometry/render checks; no values output."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--directory", choices=["final-offline-report"], required=True)
args = parser.parse_args()
pdf = OUT / args.directory / "phase-1-professor-report-print.pdf"
html = ROOT / "docs/reports/phase-1-professor-report.html"
record = pdf.parent / "artifact-inspection.json"
assert not record.exists(), "Preserve the preceding inspection record"
document = pymupdf.open(pdf)
pages = sorted({n for n in [1, 2, 5, 10, 15, 20, 25, 30, 35, 40, len(document)] if n <= len(document)})
render = pdf.parent / "print-review"
render.mkdir(exist_ok=True)
for number in pages:
    document[number-1].get_pixmap(matrix=pymupdf.Matrix(1.3, 1.3)).save(render / f"page-{number}.png")
outside = []
for number, page in enumerate(document, 1):
    for left, top, right, bottom, *_ in page.get_text("blocks"):
        if left < -1 or top < -1 or right > page.rect.width + 1 or bottom > page.rect.height + 1:
            outside.append(number)
sensitive_keys = {"credential", "operator_credential", "reset_operator_credential", "password",
                  "replacement_password", "grant", "totp_secret", "recovery_codes"}
values = set()


def collect(item, sensitive=False):
    if isinstance(item, dict):
        for key, value in item.items():
            collect(value, sensitive or key in sensitive_keys)
    elif isinstance(item, list):
        for value in item:
            collect(value, sensitive)
    elif sensitive and isinstance(item, str) and len(item) >= 12:
        values.add(item)


# Only this isolated synthetic profile's generated JSON. Do not read old
# environments, arbitrary real credentials or raw signing/security-key files.
fixtures = list((ROOT / ".local/phone-demo").rglob("*.json"))
for fixture in fixtures:
    collect(json.loads(fixture.read_text(encoding="utf-8")))
assert values, "No private synthetic-value check occurred"
texts = {"report-html": html.read_text(encoding="utf-8"), "pdf-extracted-text": "\n".join(page.get_text() for page in document)}
for path in OUT.rglob("*"):
    if path.is_file() and path.suffix in {".json", ".md", ".xml"}:
        texts[path.relative_to(OUT).as_posix()] = path.read_text(encoding="utf-8", errors="replace")
matches = [name for name, text in texts.items() if any(value in text for value in values)]
result = {"utc": datetime.now(timezone.utc).isoformat(),
          "report_sha256": hashlib.sha256(html.read_bytes()).hexdigest(), "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
          "pages": len(document), "rendered_pages_1_based": pages,
          "page_sizes_pt": sorted({(round(p.rect.width, 2), round(p.rect.height, 2)) for p in document}),
          "pages_without_text": [n+1 for n, page in enumerate(document) if not page.get_text().strip()],
          "text_blocks_outside_page": sorted(set(outside)), "synthetic_json_files_read": len(fixtures),
          "known_private_synthetic_values": len(values), "text_artifacts_scanned": len(texts), "matching_artifacts": matches,
          "limits": "Finite known synthetic values; not OCR, exhaustive secret detection, human review or academic acceptance. Historical transient OTP diagnostic incident remains documented; the code was invalidated/redacted."}
record.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result))
assert not matches and not outside and not result["pages_without_text"]

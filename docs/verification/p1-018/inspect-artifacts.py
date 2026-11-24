"""Read-only report/PDF verification; never print private fixture values."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
HTML = ROOT / "docs/reports/phase-1-professor-report.html"
PDF = OUT / "offline-browser-prerequisite-fix/phase-1-professor-report-print.pdf"
document = pymupdf.open(PDF)
sample_pages = [1, 2, 6, 13, 21, 37, 38, 39, 40, len(document)]
render_directory = PDF.parent / "print-review"
render_directory.mkdir(exist_ok=True)
for number in sample_pages:
    document[number - 1].get_pixmap(matrix=pymupdf.Matrix(1, 1)).save(
        render_directory / f"page-{number}.png")

out_of_page = []
for number, page in enumerate(document, 1):
    for block in page.get_text("blocks"):
        if block[0] < -1 or block[1] < -1 or block[2] > page.rect.width + 1 or block[3] > page.rect.height + 1:
            out_of_page.append(number)

# Only newly generated, synthetic professor-demo JSON files are read. No
# production credentials, database data, secret file contents or values are output.
sensitive_keys = {"credential", "operator_credential", "reset_operator_credential",
                  "password", "replacement_password", "grant", "totp_secret", "recovery_codes"}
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


fixture_files = list((ROOT / ".local/professor-demo").rglob("*.json"))
for file in fixture_files:
    collect(json.loads(file.read_text(encoding="utf-8")))
assert values, "No known synthetic values were checked; do not claim a privacy scan"
pdf_text = "\n".join(page.get_text() for page in document)
texts = {"professor_report_html": HTML.read_text(encoding="utf-8"), "printed_pdf_extracted_text": pdf_text}
matches = [name for name, text in texts.items() if any(value in text for value in values)]
result = {
    "observed_utc": datetime.now(timezone.utc).isoformat(),
    "report_sha256": hashlib.sha256(HTML.read_bytes()).hexdigest(),
    "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
    "pages": len(document), "rendered_pages_1_based": sample_pages,
    "page_sizes_pt": sorted(set((round(p.rect.width, 2), round(p.rect.height, 2)) for p in document)),
    "pages_without_text": [i + 1 for i, page in enumerate(document) if not page.get_text().strip()],
    "text_blocks_outside_page": sorted(set(out_of_page)),
    "synthetic_json_files_read": len(fixture_files), "known_synthetic_values": len(values),
    "text_artifacts_scanned": len(texts), "matching_artifacts": matches,
    "limits": "Finite known synthetic values only; PDF text extraction and AI visual inspection are not OCR/exhaustive secret detection or human review",
}
(OUT / "final-artifact-inspection.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result))
assert not matches and not out_of_page and not result["pages_without_text"]

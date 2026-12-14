"""Inspect/render the report PDF using an already available PyMuPDF tool.

No package installation: --module-path can select an existing isolated tool cache.
This verifies artifacts only and never grants owner/acceptance approval.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--module-path', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.module_path:
        sys.path.insert(0, str(args.module_path.resolve(strict=True)))
    import fitz
    root = Path(__file__).resolve().parents[1]
    output = args.output.resolve()
    if not output.is_relative_to(root / 'docs/reports/p2-026-revision'):
        raise ValueError('Use a new report revision evidence directory')
    output.mkdir(parents=True, exist_ok=False)
    pdf = root / 'docs/reports/phase-2-professor-report-print.pdf'
    doc = fitz.open(pdf)
    all_text = ''.join(page.get_text() for page in doc)
    ids = set(re.findall(r'P2-AC-\d{3}', all_text))
    assert ids == {f'P2-AC-{i:03d}' for i in range(1, 99)}
    requirement_ids = set(re.findall(r'P2-(?:FR|NFR|DEL)-\d{3}', all_text))
    assert len(requirement_ids) == 98
    schema = json.loads((root/'docs/verification/p2-024/current-schema-catalog.json').read_text())
    tables = {c['table'] for c in schema['columns']}
    assert len(tables) == 32 and all(table in all_text for table in tables)
    observations = []
    tiles = []
    for number, page in enumerate(doc, 1):
        assert abs(page.rect.width-595) < 2 and abs(page.rect.height-842) < 2
        blocks = page.get_text('dict')['blocks']
        text_blocks = [b for b in blocks if b['type'] == 0]
        assert text_blocks
        fonts = []
        for font in page.get_fonts(full=True):
            xref, ext, kind, name = font[:4]
            embedded = bool(doc.extract_font(xref)[3])
            # Chromium can use valid Type3 glyph programs rather than a font file.
            valid = embedded or (kind == 'Type3' and '/CharProcs' in doc.xref_object(xref) and '/ToUnicode' in doc.xref_object(xref))
            assert valid, (number, name, kind)
            fonts.append({'name': name, 'type': kind, 'embedded_or_type3': valid})
        pix = page.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False)
        pix.save(output/f'page-{number:02d}.png')
        # Bounding boxes include diagram text, screenshots, and commands, not the footer.
        bounds = [b['bbox'] for b in blocks if b['bbox'][1] < page.rect.height-45]
        bottom = max(b[3] for b in bounds)
        observations.append({'page': number, 'text_words': len(page.get_text('words')),
                             'body_bottom_points': round(bottom, 1), 'fonts': fonts})
        thumb = page.get_pixmap(matrix=fitz.Matrix(.32, .32), alpha=False)
        tiles.append((number, thumb))
    from PIL import Image, ImageDraw
    for start in range(0, len(tiles), 9):
        sheet = Image.new('RGB', (630, 900), '#dce4df')
        draw = ImageDraw.Draw(sheet)
        for index, (number, pix) in enumerate(tiles[start:start+9]):
            x = index % 3 * 210 + 10
            y = index // 3 * 300 + 22
            sheet.paste(Image.frombytes('RGB', (pix.width, pix.height), pix.samples), (x, y))
            draw.text((x, y-17), f'Page {number}', fill='black')
        sheet.save(output/f'contact-{start//9+1}.png')
    manifest_path = root / 'docs/reports/phase-2-artifact-manifest.json'
    previous = json.loads((root/'docs/reports/archive/p2-026-reviewed-20261204/phase-2-artifact-manifest.json').read_text())
    files = ['docs/reports/phase-2-professor-report.html', 'docs/reports/phase-2-professor-report-print.pdf',
             'docs/reports/phase-2-report-inputs.json', 'scripts/build-phase2-report.py',
             'scripts/phase2_report_diagrams.py', 'scripts/verify-phase2-report.mjs', 'scripts/verify-phase2-report-pdf.py']
    artifacts = [{'path': path, 'bytes': (root/path).stat().st_size,
                  'sha256': hashlib.sha256((root/path).read_bytes()).hexdigest()} for path in files]
    result = {'verified_utc': datetime.now(timezone.utc).isoformat(), 'pages': len(doc), 'all_a4': True,
              'all_98_acceptance_ids': True, 'all_page_fonts_verified': True,
              'all_98_requirement_ids': True, 'complete_32_table_inventory': True,
              'all_pages_rendered': True, 'automated_visual_approval': False, 'owner_approval': False,
              'pdf_sha256': hashlib.sha256(pdf.read_bytes()).hexdigest(), 'observations': observations}
    (output/'pdf-verification.json').write_text(json.dumps(result, indent=2)+'\n',newline='\n')
    manifest = {**{k:v for k,v in previous.items() if k not in ('artifacts','pdf_pages','baseline_commit')},
                'source_commit': json.loads((root/'docs/reports/phase-2-report-inputs.json').read_text())['baseline_commit'],
                'revision': 'P2-026 presentation correction; final owner judgment pending',
                'prior_review_history': 'docs/reports/archive/p2-026-reviewed-20261204/review-history.json',
                'prior_reviewed_artifacts': previous['artifacts'][:3],
                'pdf_pages': len(doc), 'artifacts': artifacts,
                'pdf_verification': str((output/'pdf-verification.json').relative_to(root)).replace('\\','/')}
    manifest_path.write_text(json.dumps(manifest, indent=2)+'\n',newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'observations'}))


if __name__ == '__main__':
    main()

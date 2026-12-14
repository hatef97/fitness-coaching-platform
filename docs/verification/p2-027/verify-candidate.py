"""Read-only candidate reconciliation; writes a new/current public check receipt.

Does not regenerate the approved report, run product suites or operate Docker/Git.
Git commands below only inspect refs and the worktree.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8').strip()


def main():
    approval = read('docs/verification/p2-026/owner-approval.json')
    assert approval['owner_approved'] and not approval['professor_acceptance']
    for artifact in approval['artifacts']:
        assert (ROOT / artifact['path']).stat().st_size == artifact['bytes']
        assert digest(artifact['path']) == artifact['sha256']
        frozen = ROOT / approval['immutable_snapshot'] / Path(artifact['path']).name
        assert frozen.read_bytes() == (ROOT / artifact['path']).read_bytes()
    manifest = read('docs/reports/phase-2-artifact-manifest.json')
    inputs = read('docs/reports/phase-2-report-inputs.json')
    assert len(inputs['files']) == 42
    for artifact in manifest['artifacts'] + inputs['files']:
        assert digest(artifact['path']) == artifact['sha256'], artifact['path']

    # Preserve the exact earlier ledger, not merely its number of green rows.
    old = read('docs/verification/p2-024/acceptance-case-index.json')
    ledger = read('docs/verification/p2-027/acceptance-case-index.json')
    rows = ledger['rows']
    assert len(rows) == 98 and rows[:95] == old['rows'][:95]
    assert {row['acceptance'] for row in rows} == {f'P2-AC-{n:03d}' for n in range(1, 99)}
    assert len({row['requirement'] for row in rows}) == 98
    for before, after in zip(old['rows'], rows):
        for key in ('acceptance', 'requirement', 'contract_scenarios', 'categories', 'provenance', 'final_owner'):
            assert before[key] == after[key], (after['acceptance'], key)
    assert sum(row['status'].startswith('Passed') for row in rows) == 97
    assert rows[97]['status'].startswith('Pending P2-028')
    refs = {source for row in rows for source in row['supporting_sources']}
    # The verification receipt is this run's output, not a claimed prior input.
    for source in refs - {'docs/verification/p2-027/verification.json'}:
        assert (ROOT / source.split('#')[0]).is_file(), source

    coverage = (ROOT / '.scratch/phase-2/coverage.md').read_text(encoding='utf-8')
    contract = (ROOT / 'docs/specifications/phase-2-acceptance-checklist.md').read_text(encoding='utf-8')
    for row in rows:
        assert row['acceptance'] in contract and row['requirement'] in contract
        assert row['acceptance'] in coverage and row['requirement'] in coverage
    trace = read('docs/verification/p2-027/traceability.json')
    assert digest(trace['source']) == trace['source_sha256']
    assert {story['story'] for story in trace['stories']} == set(range(1, 73))
    assert {q['decision'] for q in trace['decisions']} == {f'Q{n:02d}' for n in range(1, 18)}
    assert trace['stories'][-1]['status'].startswith('Partial')
    for decision in trace['decisions']:
        assert decision['acceptance_refs']
        for ac in decision['acceptance_refs']:
            assert decision['mapped_statuses'][ac] == rows[int(ac[-3:])-1]['status']

    # These manifests overlap; later024 identities deliberately supersede023.
    source_files = {}
    for phase in ('p2-023', 'p2-024'):
        source_files.update(read(f'docs/verification/{phase}/final-source-manifest.json')['files'])
    product = {name: value for name, value in source_files.items()
               if name.startswith(('backend/', 'frontend/', 'infra/', 'tests/', 'scripts/'))}
    for name, expected in product.items():
        assert digest(name) == expected, f'Product/test/tool source differs: {name}'
    unexpected = git('diff', '--name-only', 'dd9a96cf9e1458e7e60932f5e8bc2c72f71c1c1b', '--',
                     'backend', 'frontend', 'infra', 'tests', 'scripts/prepare*')
    assert not unexpected, unexpected

    case_nodes = set()
    historical_counts = {}
    for filename, expected in [('cumulative-backend-apps.xml', 899), ('cumulative-host.xml', 158)]:
        xml = ET.fromstring((ROOT / 'docs/verification/p2-023' / filename).read_bytes())
        cases = list(xml.iter('testcase'))
        assert len(cases) == expected
        assert not any(case.find(tag) is not None for case in cases for tag in ('failure', 'error', 'skipped'))
        case_nodes.update(case.attrib.get('classname', '')+'::'+case.attrib['name'] for case in cases)
        historical_counts[filename] = expected
    mapped_cases = {case['node'] for row in rows for case in row.get('executed_backend_cases', [])}
    assert mapped_cases <= case_nodes, sorted(mapped_cases-case_nodes)[:5]
    for filename, expected in [('corrected-phase2-browser.report.json', 20),
                               ('final-phase1-browser.report.json', 23),
                               ('../p2-024/primary-cumulative-phone-journey-green.report.json', 1)]:
        stats = read('docs/verification/p2-023/'+filename)['stats']
        assert stats['expected'] == expected and not stats['unexpected'] and not stats['skipped']
        historical_counts[filename] = expected

    schema = read('docs/verification/p2-024/current-schema-catalog.json')
    tables = {column['table'] for column in schema['columns']}
    assert len(tables) == 32 and len(schema['columns']) == 305
    install = read('docs/verification/p2-024/clean-pinned-storage-install-20261203T224640325636Z.json')
    assert install['fresh_volume_install_and_standard_sdk_checks_passed']
    assert install['owned_frontend_health_verified'] and not install['existing_volumes_deleted']
    assert not install['fresh_registry_pull_verified'] and not install['signature_or_attestation_verified']
    for name, expected in install['driver_sha256'].items():
        assert digest('docs/verification/p2-004/silo-compatibility/'+name) == expected

    tickets = {}
    for path in sorted((ROOT / '.scratch/phase-2/issues').glob('P2-*.md')):
        text = path.read_text(encoding='utf-8')
        status = re.search(r'^\*\*Implementation status:\*\* (.+)$', text, re.M).group(1)
        predecessors = re.search(r'^\*\*Blocked by:\*\* (.+)$', text, re.M).group(1)
        tickets[path.name[:6]] = {'status': status, 'predecessors': re.findall(r'P2-\d{3}', predecessors)}
    assert len(tickets) == 28 and tickets['P2-026']['status'] == 'complete'
    edges = [(dep, key) for key, value in tickets.items() for dep in value['predecessors']]
    assert len(edges) == 31
    visited = set()
    while len(visited) < len(tickets):
        eligible = {key for key, value in tickets.items() if set(value['predecessors']) <= visited} - visited
        assert eligible, 'Cyclic or missing ticket dependency'
        visited |= eligible
    assert git('rev-parse', 'v0.1.3^{}') == 'ae1e38f4ba46230f8f7dccc39582d675681db106'
    result = {
        'date_utc': datetime.now(timezone.utc).isoformat(), 'result': 'Passed reconciliation checks',
        'verifier_sha256': digest(str(Path(__file__).relative_to(ROOT))),
        'branch': git('branch', '--show-current'), 'head': git('rev-parse', 'HEAD'),
        'owner_approved_artifacts_verified': 3, 'report_tool_artifact_hashes_verified': len(manifest['artifacts']),
        'approved_inputs_unchanged': 42, 'original95ledger_rows_unchanged': True,
        'unique_requirement_acceptance_pairs': 98, 'passed': 97, 'pending': ['P2-AC-098'],
        'stories': 72, 'story72_release_portion_pending': True, 'decisions': 17,
        'tickets': 28, 'dependency_edges': 31, 'acyclic': True, 'actual_ticket_states': tickets,
        'source_matched_product_test_tool_files': len(product), 'mapped_executed_cases_present_in_actual_xml': len(mapped_cases),
        'historical_result_counts_verified_not_rerun_or_summed': historical_counts,
        'schema_catalog_tables': 32, 'schema_catalog_columns': 305,
        'corrected_clean_pinned_install_and_three_driver_hashes_verified': True,
        'runtime_available_now': False, 'product_suite_rerun': False,
        'phase_complete': False, 'professor_acceptance': False, 'git_release_authorized': False,
        'stable_tag_object': git('rev-parse', 'v0.1.3'),
        'all_tag_refs': git('show-ref', '--tags').splitlines(),
        'verifier_performs_git_runtime_or_report_mutations': False,
        'receipt_self_contained_checks_do_not_replace_behavioral_execution': True,
    }
    (HERE / 'verification.json').write_text(json.dumps(result, indent=2)+'\n', newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('actual_ticket_states', 'all_tag_refs', 'historical_result_counts_verified_not_rerun_or_summed')}))


if __name__ == '__main__':
    main()

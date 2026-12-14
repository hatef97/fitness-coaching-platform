"""Restore an authorized source-only bundle into a new isolated directory.

No original data, refs or services are changed. The only Git mutations occur
inside the new recovery repository. Never overwrites a recovery or receipt.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]


def git(where, *args):
    result = subprocess.run(['git', '-C', str(where), *args], capture_output=True, check=True)
    return result.stdout.decode('utf-8').strip()


def tree(where, ref):
    raw = subprocess.check_output(['git', '-C', str(where), 'ls-tree', '-r', '-z', ref])
    entries = {}
    for item in raw.split(b'\0'):
        if not item:
            continue
        header, name = item.split(b'\t', 1)
        mode, kind, oid = header.decode().split()
        assert kind == 'blob' and mode in ('100644', '100755'), 'Unexpected non-file source entry'
        relative = Path(name.decode('utf-8'))
        assert not relative.is_absolute() and '..' not in relative.parts
        entries[relative.as_posix()] = oid
    return entries


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--head', required=True)
    parser.add_argument('--release', required=True)
    parser.add_argument('--tag-object', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    target = args.target.resolve()
    bundle = args.bundle.resolve(strict=True)
    output = args.output.resolve()
    assert target.is_relative_to(ROOT / '.local/releases/v0.2.0')
    assert not target.exists() and not output.exists(), 'New recovery and receipt required'
    assert output.is_relative_to(ROOT), 'Receipt must stay within the workspace'
    verification = git(ROOT, 'bundle', 'verify', str(bundle))
    heads = git(ROOT, 'bundle', 'list-heads', str(bundle)).splitlines()
    expected = {f'{args.head} refs/heads/phase-2', f'{args.tag_object} refs/tags/v0.2.0'}
    assert set(heads) == expected, heads
    started = datetime.now(timezone.utc).isoformat()
    git(ROOT, 'clone', '--no-hardlinks', '--branch', 'phase-2', str(bundle), str(target))
    git(target, 'remote', 'remove', 'origin')
    assert git(target, 'rev-parse', 'HEAD') == args.head
    assert git(target, 'rev-parse', 'v0.2.0^{}') == args.release
    assert git(target, 'rev-parse', 'v0.2.0') == args.tag_object
    assert git(target, 'cat-file', '-t', 'v0.2.0') == 'tag'
    assert not git(target, 'remote')
    assert not git(target, 'status', '--porcelain')
    fsck = git(target, 'fsck', '--full')
    source_entries = tree(ROOT, args.head)
    assert tree(target, 'HEAD') == source_entries
    assert tree(target, 'v0.2.0') == tree(ROOT, args.release)
    checked_bytes = 0
    for name, oid in source_entries.items():
        data = (target / name).read_bytes()
        raw_blob = b'blob '+str(len(data)).encode()+b'\0'+data
        assert hashlib.sha1(raw_blob).hexdigest() == oid, name
        checked_bytes += len(data)
    approval = json.loads((ROOT / 'docs/verification/p2-026/owner-approval.json').read_text(encoding='utf-8'))
    for artifact in approval['artifacts']:
        data = (target / artifact['path']).read_bytes()
        tagged = subprocess.check_output(['git', '-C', str(target), 'show', 'v0.2.0:'+artifact['path']])
        assert len(data) == artifact['bytes'] and hashlib.sha256(data).hexdigest() == artifact['sha256']
        assert data == tagged
    result = {'started_utc': started, 'finished_utc': datetime.now(timezone.utc).isoformat(),
              'result': 'Passed actual isolated source-bundle restoration',
              'bundle': str(bundle), 'bundle_bytes': bundle.stat().st_size,
              'bundle_sha256': hashlib.sha256(bundle.read_bytes()).hexdigest(),
              'exported_refs': heads, 'release_commit': args.release,
              'annotated_tag_object': args.tag_object, 'restored_branch_HEAD': args.head,
              'recovery_directory': str(target), 'verified_checkout_files': len(source_entries),
              'verified_checkout_bytes': checked_bytes, 'all_checkout_blob_identities_match': True,
              'entire_release_tree_matches': True, 'approved_three_artifacts_match': True,
              'git_fsck_full_exit': 0, 'git_fsck_stdout': fsck,
              'restored_working_tree_clean': True, 'restored_repository_has_remote': False,
              'source_bundle_not_private_data_backup': True, 'no_runtime_execution': True,
              'no_merge_push_deployment_or_phase3': True, 'bundle_verify_stdout': verification}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2)+'\n', newline='\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()

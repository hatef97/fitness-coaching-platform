"""Approved unit policy seam; actual backup/restore IO has separate verification."""
from datetime import datetime,timezone
import secrets
import pytest

from apps.assessments.backups import BackupUnavailable,checkpoint_expiry


def utc(value):return datetime.fromisoformat(value).replace(tzinfo=timezone.utc)


def test_backup_six_days_after_effective_deletion_expires_at_the_original_seventh_day():
    assert checkpoint_expiry(created_at=utc('2026-12-03T12:00:00'),deletions=[
        {'effective_deletion_at':utc('2026-11-27T12:00:00'),'db_excluded':True,'objects_excluded':False}])==utc('2026-12-04T12:00:00')


def test_only_verified_exclusion_from_both_db_and_object_copies_can_avoid_an_old_deletion_deadline():
    assert checkpoint_expiry(created_at=utc('2026-12-03T12:00:00'),deletions=[
        {'effective_deletion_at':utc('2026-11-01T12:00:00'),'db_excluded':True,'objects_excluded':True}])==utc('2026-12-10T12:00:00')


@pytest.mark.parametrize('created',['2026-12-04T12:00:00','2026-12-04T12:00:01'])
def test_expired_included_deletion_cannot_be_published_as_a_recoverable_backup(created):
    with pytest.raises(BackupUnavailable):
        checkpoint_expiry(created_at=utc(created),deletions=[
            {'effective_deletion_at':utc('2026-11-27T12:00:00'),'db_excluded':False,'objects_excluded':False}])


def test_unknown_deletion_time_or_unverified_coverage_fails_closed():
    with pytest.raises(BackupUnavailable):
        checkpoint_expiry(created_at=utc('2026-12-03T12:00:00'),deletions=[
            {'effective_deletion_at':None,'db_excluded':True,'objects_excluded':False}])
    with pytest.raises(BackupUnavailable):
        checkpoint_expiry(created_at=utc('2026-12-03T12:00:00'),deletions=[
            {'effective_deletion_at':None,'db_excluded':True,'objects_excluded':True}])


def test_authenticated_checkpoint_roundtrip_copy_preserves_expiry_and_rejects_tampering_or_wrong_context():
    from uuid import uuid4
    from apps.assessments.backups import CheckpointCipher
    key=secrets.token_bytes(32);cipher=CheckpointCipher(key)
    source='fcp-p2-test';checkpoint_id=str(uuid4());object_key=f'{source}/{uuid4()}/{uuid4()}'
    archive=cipher.seal(checkpoint_id=checkpoint_id,environment=source,created_at=utc('2026-12-03T12:00:00'),
        db_dump=b'Synthetic database codec fixture',objects={object_key:b'Synthetic already-encrypted object codec fixture'},
        deletions=[{'effective_deletion_at':utc('2026-11-27T12:00:00'),'db_excluded':True,'objects_excluded':False}])
    assert b'Synthetic database codec fixture' not in archive
    copied=bytes(bytearray(archive))
    opened=cipher.open(copied,environment=source,now=utc('2026-12-03T13:00:00'))
    assert opened['db_dump']==b'Synthetic database codec fixture'
    assert opened['objects'][object_key]==b'Synthetic already-encrypted object codec fixture'
    assert opened['metadata']['checkpoint_id']==checkpoint_id
    assert datetime.fromisoformat(opened['metadata']['expires_at'])==utc('2026-12-04T12:00:00')
    with pytest.raises(BackupUnavailable):cipher.open(copied,environment=source,now=utc('2026-12-04T12:00:00'))
    with pytest.raises(BackupUnavailable):cipher.open(copied,environment='another-source',now=utc('2026-12-03T13:00:00'))
    with pytest.raises(BackupUnavailable):CheckpointCipher(secrets.token_bytes(32)).open(copied,environment=source,now=utc('2026-12-03T13:00:00'))
    with pytest.raises(BackupUnavailable):cipher.open(copied,environment=source,now=utc('2026-12-03T11:59:59'))
    changed=bytearray(copied);changed[-20]^=1
    with pytest.raises(BackupUnavailable):cipher.open(bytes(changed),environment=source,now=utc('2026-12-03T13:00:00'))


def test_age_out_can_authenticate_expired_metadata_without_returning_private_payload():
    from uuid import uuid4
    from apps.assessments.backups import CheckpointCipher
    cipher=CheckpointCipher(secrets.token_bytes(32))
    archive=cipher.seal(checkpoint_id=str(uuid4()),environment='fcp-p2-test',created_at=utc('2026-12-03T12:00:00'),
        db_dump=b'Synthetic private database codec fixture',objects={},deletions=[])
    metadata=cipher.inspect(archive,environment='fcp-p2-test')
    assert datetime.fromisoformat(metadata['expires_at'])==utc('2026-12-10T12:00:00')
    assert 'db_dump' not in metadata and b'Synthetic private database codec fixture' not in str(metadata).encode()
    with pytest.raises(BackupUnavailable):cipher.open(archive,environment='fcp-p2-test',now=utc('2026-12-10T12:00:00'))


def test_restricted_backup_directory_verifies_publication_and_actual_exact_expiry_without_touching_unrelated_files(tmp_path):
    from uuid import uuid4
    from apps.assessments.backups import CheckpointCipher
    from apps.assessments.backup_files import BackupDirectory
    key=secrets.token_bytes(32);clock=[utc('2026-12-03T13:00:00')]
    root=tmp_path/'managed-backups'
    store=BackupDirectory(root,key=key,environment='fcp-p2-test',clock=lambda:clock[0])
    store.initialize()
    artifact=CheckpointCipher(key).seal(checkpoint_id=str(uuid4()),environment='fcp-p2-test',created_at=utc('2026-12-03T12:00:00'),
        db_dump=b'Synthetic database codec fixture',objects={},deletions=[])
    path=store.publish(artifact);assert path.exists() and path.read_bytes()==artifact
    unrelated=root/'phase1-recovery.bundle';unrelated.write_bytes(b'Synthetic unrelated source artifact')
    report=root/'professor-report.html';report.write_text('Synthetic unrelated academic artifact',encoding='utf-8')
    clock[0]=utc('2026-12-10T11:59:59')
    assert store.age_out()['removed_count']==0 and path.exists()
    clock[0]=utc('2026-12-10T12:00:00')
    assert store.age_out()['removed_count']==1 and not path.exists()
    assert unrelated.read_bytes()==b'Synthetic unrelated source artifact' and report.exists()
    assert store.age_out()['removed_count']==0


def test_backup_directory_refuses_unmarked_existing_directories_wrong_keys_and_overwrite(tmp_path):
    from uuid import uuid4
    from apps.assessments.backup_files import BackupDirectory
    from apps.assessments.backups import CheckpointCipher
    key=secrets.token_bytes(32);now=utc('2026-12-03T13:00:00')
    existing=tmp_path/'unrelated';existing.mkdir();(existing/'preserve').write_bytes(b'Synthetic unrelated data')
    with pytest.raises(BackupUnavailable):BackupDirectory(existing,key=key,environment='fcp-p2-test').initialize()
    assert (existing/'preserve').exists()
    root=tmp_path/'managed';store=BackupDirectory(root,key=key,environment='fcp-p2-test',clock=lambda:now);store.initialize()
    with pytest.raises(BackupUnavailable):BackupDirectory(root,key=secrets.token_bytes(32),environment='fcp-p2-test').age_out()
    with pytest.raises(BackupUnavailable):BackupDirectory(root,key=key,environment='wrong-environment').age_out()
    artifact=CheckpointCipher(key).seal(checkpoint_id=str(uuid4()),environment='fcp-p2-test',created_at=now,
        db_dump=b'Synthetic database fixture',objects={},deletions=[])
    path=store.publish(artifact)
    with pytest.raises(BackupUnavailable):store.publish(artifact)
    assert path.read_bytes()==artifact


def test_partial_managed_backup_is_removed_and_effective_deletion_deadline_cannot_be_reset_by_copy(tmp_path):
    from uuid import uuid4
    from apps.assessments.backup_files import BackupDirectory
    from apps.assessments.backups import CheckpointCipher
    key=secrets.token_bytes(32);clock=[utc('2026-12-03T13:00:00')]
    store=BackupDirectory(tmp_path/'managed',key=key,environment='fcp-p2-test',clock=lambda:clock[0]);store.initialize()
    broken=store.path/f'checkpoint-{uuid4()}.fcpbackup';broken.write_bytes(b'Interrupted synthetic ciphertext')
    assert store.age_out()['removed_count']==1 and not broken.exists()
    artifact=CheckpointCipher(key).seal(checkpoint_id=str(uuid4()),environment='fcp-p2-test',created_at=utc('2026-12-03T12:00:00'),
        db_dump=b'Synthetic database fixture',objects={},deletions=[
            {'effective_deletion_at':utc('2026-11-27T12:00:00'),'db_excluded':True,'objects_excluded':False}])
    path=store.publish(artifact)
    clock[0]=utc('2026-12-04T12:00:00')
    assert store.age_out()['removed_count']==1 and not path.exists()
    with pytest.raises(BackupUnavailable):store.publish(bytes(artifact))


def test_published_archive_uses_earliest_included_deletion_ignores_proved_exclusion_and_refuses_exact_expiry(tmp_path):
    from uuid import uuid4
    from datetime import timedelta
    from apps.assessments.backup_files import BackupDirectory
    from apps.assessments.backups import CheckpointCipher
    key=secrets.token_bytes(32);clock=[utc('2026-12-03T12:00:00')]
    store=BackupDirectory(tmp_path/'managed',key=key,environment='fcp-p2-test',clock=lambda:clock[0]);store.initialize()
    artifact=CheckpointCipher(key).seal(checkpoint_id=str(uuid4()),environment='fcp-p2-test',created_at=clock[0],
        db_dump=b'Synthetic codec database fixture; actual PG dump verified separately',objects={},deletions=[
            {'effective_deletion_at':utc('2026-11-28T12:00:00'),'db_excluded':False,'objects_excluded':True},
            {'effective_deletion_at':utc('2026-11-01T12:00:00'),'db_excluded':True,'objects_excluded':True},
            {'effective_deletion_at':utc('2026-11-27T12:00:00'),'db_excluded':True,'objects_excluded':False}])
    path=store.publish(artifact)
    assert datetime.fromisoformat(store.cipher.inspect(path.read_bytes(),environment='fcp-p2-test')['expires_at'])==utc('2026-12-04T12:00:00')
    clock[0]=utc('2026-12-04T11:59:59')
    assert store.age_out()['removed_count']==0 and path.exists()
    clock[0]=utc('2026-12-04T12:00:00')
    assert store.age_out()['removed_count']==1 and not path.exists()
    with pytest.raises(BackupUnavailable):store.publish(artifact)
    clock[0]+=timedelta(microseconds=1)
    with pytest.raises(BackupUnavailable):store.publish(artifact)

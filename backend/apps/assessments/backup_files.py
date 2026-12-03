"""Restricted local backup directory; age-out works without Docker or Django DB."""
from contextlib import contextmanager
from datetime import datetime,timedelta,timezone
import os
from pathlib import Path
import re
import subprocess
from uuid import UUID,uuid4

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from django.views.decorators.debug import sensitive_variables

from .backups import BackupUnavailable,CheckpointCipher,canonical_json


MARKER='.hamghadam-backups'
PURPOSE=b'hamghadam-backup-directory-v1'
ARCHIVE=re.compile(r'checkpoint-([a-f0-9-]{36})\.fcpbackup\Z')


def restrict_directory(path):
    """New operator directory only; never alter existing project/data ACLs."""
    if os.name!='nt':
        path.chmod(0o700)
        return
    script="""$ErrorActionPreference='Stop'
$acl = Get-Acl -LiteralPath $env:FCP_BACKUP_ACL_DIRECTORY
$acl.SetAccessRuleProtection($true,$false)
$sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User
foreach ($rule in @($acl.Access)) { $acl.RemoveAccessRuleSpecific($rule) }
foreach ($principal in @($sid,[System.Security.Principal.SecurityIdentifier]::new('S-1-5-18'),[System.Security.Principal.SecurityIdentifier]::new('S-1-5-32-544'))) {
  $rule = [System.Security.AccessControl.FileSystemAccessRule]::new($principal,'FullControl','ContainerInherit,ObjectInherit','None','Allow')
  $acl.AddAccessRule($rule)
}
[System.IO.Directory]::SetAccessControl($env:FCP_BACKUP_ACL_DIRECTORY,$acl)
"""
    env={**os.environ,'FCP_BACKUP_ACL_DIRECTORY':str(path)}
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',script],env=env,capture_output=True)
    if result.returncode:raise BackupUnavailable()


def verify_windows_acl(path):
    script="""$ErrorActionPreference='Stop'
$acl = Get-Acl -LiteralPath $env:FCP_BACKUP_ACL_DIRECTORY
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$allowed = @($sid,'S-1-5-18','S-1-5-32-544')
if (-not $acl.AreAccessRulesProtected) { exit 1 }
foreach ($rule in $acl.Access) {
  $identity = $rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
  if ($identity -notin $allowed -or $rule.IsInherited -or $rule.AccessControlType -ne 'Allow') { exit 1 }
}
if ($acl.Access.Count -ne 3) { exit 1 }
"""
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',script],
        env={**os.environ,'FCP_BACKUP_ACL_DIRECTORY':str(path)},capture_output=True)
    if result.returncode:raise BackupUnavailable()


@contextmanager
def exclusive_file_lock(path):
    """Local OS lock, released on process death; no lease or fencing service."""
    path=Path(path)
    if path.is_symlink():raise BackupUnavailable()
    try:descriptor=os.open(path,os.O_RDWR|os.O_CREAT,0o600)
    except OSError:raise BackupUnavailable() from None
    with os.fdopen(descriptor,'r+b') as stream:
        if os.name=='nt':
            import msvcrt
            try:
                if not stream.read(1):stream.write(b'0');stream.flush()
                stream.seek(0);msvcrt.locking(stream.fileno(),msvcrt.LK_NBLCK,1)
            except OSError:raise BackupUnavailable() from None
        else:
            import fcntl
            try:fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except OSError:raise BackupUnavailable() from None
        try:yield
        finally:
            if os.name=='nt':
                stream.seek(0);msvcrt.locking(stream.fileno(),msvcrt.LK_UNLCK,1)
            else:fcntl.flock(stream,fcntl.LOCK_UN)


class BackupDirectory:
    @sensitive_variables()
    def __init__(self,path,*,key,environment,clock=None):
        self.path=Path(path).absolute()
        self.key=key
        self.cipher=CheckpointCipher(key)
        if not isinstance(environment,str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',environment):raise BackupUnavailable()
        self.environment=environment
        self.clock=clock or (lambda:datetime.now(timezone.utc))

    def _safe_path(self):
        if any(part.is_symlink() or (hasattr(part,'is_junction') and part.is_junction()) for part in (self.path,*self.path.parents)):
            raise BackupUnavailable()

    @sensitive_variables()
    def initialize(self):
        try:
            self._safe_path()
            if self.path.exists():
                self._verify_directory()
                return
            self.path.mkdir(mode=0o700,parents=False)
            restrict_directory(self.path)
            nonce=os.urandom(12)
            value=canonical_json({'purpose':'phase2-backups','environment':self.environment,'directory_id':str(uuid4())})
            self._write_new(self.path/MARKER,nonce+AESGCM(self.key).encrypt(nonce,value,PURPOSE))
            self._verify_directory()
        except (OSError,ValueError):raise BackupUnavailable() from None

    def _verify_directory(self):
        import json
        try:
            self._safe_path()
            marker=self.path/MARKER
            if marker.is_symlink() or not marker.is_file():raise ValueError()
            if os.name!='nt' and self.path.stat().st_mode&0o077:raise ValueError()
            if os.name=='nt':verify_windows_acl(self.path)
            value=marker.read_bytes()
            claims=json.loads(AESGCM(self.key).decrypt(value[:12],value[12:],PURPOSE))
            if set(claims)!={'purpose','environment','directory_id'} or claims['purpose']!='phase2-backups' or claims['environment']!=self.environment:raise ValueError()
            UUID(claims['directory_id'])
        except (OSError,ValueError,TypeError,KeyError,InvalidTag):raise BackupUnavailable() from None

    @staticmethod
    def _write_new(path,data):
        descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(descriptor,'wb') as stream:
            stream.write(data);stream.flush();os.fsync(stream.fileno())

    @contextmanager
    def _locked(self):
        self._verify_directory()
        with exclusive_file_lock(self.path/'.maintenance-lock'):yield

    @sensitive_variables()
    def publish(self,data):
        try:
            with self._locked():
                metadata=self.cipher.open(data,environment=self.environment,now=self.clock())['metadata']
                path=self.path/f"checkpoint-{metadata['checkpoint_id']}.fcpbackup"
                created=False
                try:
                    self._write_new(path,data);created=True
                    verified=self.cipher.open(path.read_bytes(),environment=self.environment,now=self.clock())['metadata']
                    if verified!=metadata:raise BackupUnavailable()
                    return path
                except Exception:
                    if created:path.unlink(missing_ok=True)
                    raise
        except (OSError,ValueError):raise BackupUnavailable() from None

    @sensitive_variables()
    def open_checkpoint(self,checkpoint_id):
        try:
            if str(UUID(checkpoint_id))!=checkpoint_id:raise BackupUnavailable()
            with self._locked():
                path=self.path/f'checkpoint-{checkpoint_id}.fcpbackup'
                if path.is_symlink() or not path.is_file():raise BackupUnavailable()
                result=self.cipher.open(path.read_bytes(),environment=self.environment,now=self.clock())
                if result['metadata']['checkpoint_id']!=checkpoint_id:raise BackupUnavailable()
                return result
        except (OSError,ValueError,TypeError):raise BackupUnavailable() from None

    def age_out(self,*,early_seconds=0):
        try:
            if type(early_seconds) is not int or not 0<=early_seconds<=120:raise BackupUnavailable()
            with self._locked():
                removed=0
                for path in self.path.iterdir():
                    match=ARCHIVE.fullmatch(path.name)
                    if not match:continue
                    if str(UUID(match[1]))!=match[1] or path.is_symlink() or not path.is_file():raise BackupUnavailable()
                    try:
                        meta=self.cipher.inspect(path.read_bytes(),environment=self.environment)
                        expired=self.clock()+timedelta(seconds=early_seconds)>=datetime.fromisoformat(meta['expires_at'])
                        if meta['checkpoint_id']!=match[1]:raise BackupUnavailable()
                    except BackupUnavailable:
                        # A partial/corrupt managed archive has no provable safe
                        # retention deadline and cannot remain recoverable.
                        expired=True
                    if expired:
                        path.unlink()
                        if path.exists():raise BackupUnavailable()
                        removed+=1
                return {'removed_count':removed}
        except (OSError,ValueError):raise BackupUnavailable() from None

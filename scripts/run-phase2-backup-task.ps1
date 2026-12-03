param(
  [Parameter(Mandatory=$true)][ValidateSet('backup','age-out')][string]$Operation,
  [Parameter(Mandatory=$true)][string]$State,
  [Parameter(Mandatory=$true)][string]$Directory
)
$ErrorActionPreference='Stop'
$FcpRepository = Split-Path -Parent $PSScriptRoot
$FcpPython = Join-Path $FcpRepository 'backend/.venv/Scripts/python.exe'
$FcpCommand = Join-Path $PSScriptRoot 'phase2-backups.py'
$FcpArguments = @($FcpCommand,$Operation,'--state',$State,'--directory',$Directory)
if ($Operation -eq 'age-out') { $FcpArguments += @('--expiry-lookahead-seconds','120') }
# Parent Task Scheduler action uses PowerShell -WindowStyle Hidden. No private
# raw subprocess output is emitted by the Python operator; its summary is safe.
& $FcpPython @FcpArguments
exit $LASTEXITCODE

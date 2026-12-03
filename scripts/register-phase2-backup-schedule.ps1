param(
  [Parameter(Mandatory=$true)][string]$State,
  [Parameter(Mandatory=$true)][string]$Directory,
  [switch]$VerificationOnly
)
$ErrorActionPreference='Stop'
$FcpState = (Resolve-Path -LiteralPath $State).Path
$FcpDirectory = (Resolve-Path -LiteralPath $Directory).Path
$FcpRunner = Join-Path $PSScriptRoot 'run-phase2-backup-task.ps1'
foreach ($path in @($FcpState,$FcpDirectory,$FcpRunner)) {
  if ($path.Contains('"')) { throw 'Invalid task path' }
}
$FcpHash = [System.Security.Cryptography.SHA256]::Create()
try { $FcpIdentity = -join ($FcpHash.ComputeHash([Text.Encoding]::UTF8.GetBytes($FcpDirectory)) | ForEach-Object { $_.ToString('x2') }) }
finally { $FcpHash.Dispose() }
$FcpPrincipal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$FcpSettings = New-ScheduledTaskSettingsSet -Hidden -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$FcpOperations = if ($VerificationOnly) { @('age-out') } else { @('age-out','backup') }
foreach ($operation in $FcpOperations) {
  $FcpName = 'Hamghadam-P2-' + $FcpIdentity.Substring(0,12) + '-' + $operation
  if (Get-ScheduledTask -TaskName $FcpName -ErrorAction SilentlyContinue) { throw 'Existing task preserved; inspect it before changing its schedule' }
  $FcpAction = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -NonInteractive -WindowStyle Hidden -File "' + $FcpRunner + '" -Operation ' + $operation + ' -State "' + $FcpState + '" -Directory "' + $FcpDirectory + '"')
  if ($operation -eq 'backup') { $FcpTrigger = New-ScheduledTaskTrigger -Daily -At '03:00' }
  else { $FcpTrigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddSeconds(10) -RepetitionInterval (New-TimeSpan -Minutes 1) }
  Register-ScheduledTask -TaskName $FcpName -Description 'Hamghadam isolated synthetic checkpoint maintenance; no public deployment.' -Action $FcpAction -Trigger $FcpTrigger -Settings $FcpSettings -Principal $FcpPrincipal | Out-Null
  [PSCustomObject]@{ TaskName=$FcpName; Operation=$operation; Directory=$FcpDirectory }
}

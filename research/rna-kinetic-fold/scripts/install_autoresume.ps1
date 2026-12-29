# Installs (or updates) the read-only auto-resume copy outside the repository and (re)registers the hourly task.
# Run deliberately (interactive session); the unattended session is told never to touch the installed copy.
$ErrorActionPreference = "Stop"
$dest = "<home>\rnakf_autoresume"
New-Item -ItemType Directory -Force $dest | Out-Null
$target = Join-Path $dest "autoresume.ps1"
if (Test-Path $target) { Set-ItemProperty $target -Name IsReadOnly -Value $false }
Copy-Item (Join-Path $PSScriptRoot "autoresume.ps1") $target -Force
Set-ItemProperty $target -Name IsReadOnly -Value $true
(Get-FileHash $target -Algorithm SHA256).Hash | Out-File (Join-Path $dest "autoresume.ps1.sha256") -Encoding ascii
schtasks /Create /F /SC HOURLY /TN "rnakf-autoresume" /TR "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$target`"" | Out-Null
Write-Output "installed $target (read-only); task rnakf-autoresume -> $target"

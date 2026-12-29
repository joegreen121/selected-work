# Set paperget up on a fresh Windows machine.
#   powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "paperget setup" -ForegroundColor Cyan

# 1. Python
$py = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $py) { throw "python is not on PATH. Install Python 3.9 or newer first." }
$ver = (& python -c "import sys; print('%d.%d' % sys.version_info[:2])")
Write-Host "  python $ver at $($py.Source)"

# 2. Dependencies. The pins in requirements.txt matter on 3.9 - see the file.
Write-Host "  installing dependencies..."
& python -m pip install --quiet -r (Join-Path $here "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

# 3. A real Chrome. paperget drives the installed browser rather than
#    downloading Playwright's Chromium, so the fingerprint is genuinely Chrome's.
$chrome = @(
  "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
  "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($chrome) {
  Write-Host "  chrome found: $chrome"
} else {
  Write-Host "  no Chrome found." -ForegroundColor Yellow
  Write-Host "  Either install Chrome, or set browser_channel to 'msedge' in config.json," -ForegroundColor Yellow
  Write-Host "  or run: python -m playwright install chromium   (and set it to 'chromium')" -ForegroundColor Yellow
}

# 4. Config
$cfg = Join-Path $here "config.json"
if (-not (Test-Path $cfg)) {
  Copy-Item (Join-Path $here "config.example.json") $cfg
  Write-Host "  created config.json - set contact_email in it" -ForegroundColor Yellow
} else {
  Write-Host "  config.json already present, left alone"
}

# 5. Prove the input model works without touching the network.
Write-Host "  checking the human input model..."
$env:PYTHONPATH = "$here;$env:PYTHONPATH"
& python -m paperget --selftest
if ($LASTEXITCODE -ne 0) { throw "selftest failed" }

Write-Host ""
Write-Host "Ready. Try:" -ForegroundColor Green
Write-Host "  $here\paperget.cmd --dry-run 10.1016/j.heliyon.2024.e38638"
Write-Host "  $here\paperget.cmd PMC4887179"
Write-Host "  $here\paperget.cmd --demo        # watch the pointer motion"

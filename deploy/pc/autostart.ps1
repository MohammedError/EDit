# Run at Windows sign-in by the scheduled task registered with deploy\pc\academy.cmd autostart.
#
# 1. Starts Docker Desktop if it is not running and waits for the engine. Every academy container has
#    `restart: unless-stopped`, so they come back on their own once the engine is up.
# 2. Refreshes the academy's address (deploy\academy\academy.ps1 address): with a named tunnel it is always the same;
#    with the temporary quick tunnel it is new after a restart, and the email links and access file follow it.
# Log: build\logs\autostart.log (git-ignored). Nothing here opens a port or changes Docker's data.

$ErrorActionPreference = 'Continue'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$Log = Join-Path $Root 'build\logs\autostart.log'
New-Item -ItemType Directory -Force (Split-Path $Log) | Out-Null
function Write-Log([string]$Text) { "$(Get-Date -Format s) $Text" | Add-Content -Path $Log -Encoding utf8 }

function Test-Engine { & docker info *> $null; return $LASTEXITCODE -eq 0 }

Write-Log 'sign-in: starting'
if (-not (Test-Engine)) {
    $exe = Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe'
    if (-not (Test-Path $exe)) { Write-Log "Docker Desktop not found at $exe"; exit 1 }
    Start-Process $exe
    Write-Log 'started Docker Desktop; waiting for the engine'
    for ($i = 0; $i -lt 72 -and -not (Test-Engine); $i++) { Start-Sleep -Seconds 5 }
}
if (-not (Test-Engine)) { Write-Log 'the Docker engine did not start within 6 minutes'; exit 1 }
Write-Log 'Docker engine ready'

# Child output goes through Write-Log line by line: `*>>` would append UTF-16 to this UTF-8 log in Windows
# PowerShell 5.1, and docker compose reports progress on stderr, which is not an error.
# Docker brings the academy back by itself (restart policies). Give it a moment, then refresh the address.
Start-Sleep -Seconds 45
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Root 'deploy\academy\academy.ps1') address 2>&1 |
    ForEach-Object { Write-Log "academy: $_" }
Write-Log 'sign-in: done'

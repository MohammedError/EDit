# Back up the PostgreSQL database from the running Docker stack to backups\ (git-ignored).
#   powershell -File scripts\backup-db.ps1
# The dump holds employee records: keep it on this machine or in approved storage, never in the repository.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root "backups"
New-Item -ItemType Directory -Force $dir | Out-Null
$file = Join-Path $dir ("academy-{0}.dump" -f (Get-Date -Format "yyyyMMdd-HHmmss"))
Push-Location $root
try {
    docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/academy.dump'
    if ($LASTEXITCODE -ne 0) { throw "pg_dump failed" }
    docker compose cp db:/tmp/academy.dump $file
    if ($LASTEXITCODE -ne 0) { throw "copying the dump failed" }
    docker compose exec -T db rm -f /tmp/academy.dump
} finally {
    Pop-Location
}
$size = (Get-Item $file).Length
if ($size -lt 1024) { throw "Backup looks empty ($size bytes): $file" }
Write-Output "Backup written: $file ($([math]::Round($size / 1KB)) KiB)"

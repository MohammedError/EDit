# Restore a dump made by backup-db.ps1 into the running Docker stack. This REPLACES the current data.
#   powershell -File scripts\restore-db.ps1 -File backups\academy-YYYYMMDD-HHMMSS.dump
# Take a fresh backup first; the script asks for confirmation unless -Force is given.
param(
    [Parameter(Mandatory = $true)][string]$File,
    [switch]$Force
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$path = Resolve-Path $File
if (-not $Force) {
    $answer = Read-Host "Replace the current database with $path ? Type YES to continue"
    if ($answer -ne "YES") { Write-Output "Cancelled."; exit 1 }
}
Push-Location $root
try {
    docker compose cp $path db:/tmp/restore.dump
    docker compose stop web worker beat
    docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner /tmp/restore.dump'
    docker compose exec -T db rm -f /tmp/restore.dump
    docker compose start web worker beat
} finally {
    Pop-Location
}
Write-Output "Restored from $path"

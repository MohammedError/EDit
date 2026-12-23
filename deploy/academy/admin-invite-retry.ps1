# Sends the Administrator's activation invitation once, when the mail server accepts it. Used by the one-time task
# "EVES ARTS Academy admin invitation" after Gmail refused sending for a while (550 5.4.5) on 2026-12-23.
# It stops for good after the first accepted send (marker file), so the invitation never goes out twice.
param([Parameter(Mandatory = $true)][string]$Email)
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$marker = Join-Path $root "build\logs\admin-invite-sent.txt"
$log = Join-Path $root "build\logs\admin-invite.log"
New-Item -ItemType Directory -Force (Split-Path $log) | Out-Null
if (Test-Path $marker) { exit 0 }
$compose = @("compose", "--env-file", (Join-Path $root ".env.academy"), "-f", (Join-Path $PSScriptRoot "compose.yml"))
$out = & docker @compose exec -T worker python manage.py invite_administrator --email $Email 2>&1 | Where-Object { $_ -notmatch "INFO|imported automatically" }
$text = ($out -join " ") -replace "[\w.+-]+@[\w.-]+", "<address>"
"$(Get-Date -Format s) exit $LASTEXITCODE $text" | Add-Content -Path $log -Encoding utf8
if ($LASTEXITCODE -eq 0) {
    Set-Content -Path $marker -Value "invitation accepted for delivery at $(Get-Date -Format s)" -Encoding utf8
    Unregister-ScheduledTask -TaskName "EVES ARTS Academy admin invitation" -Confirm:$false -ErrorAction SilentlyContinue
}

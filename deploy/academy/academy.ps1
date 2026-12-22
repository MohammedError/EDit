# Run EVE'S ARTS Academy on this computer.
#   powershell -ExecutionPolicy Bypass -File deploy\academy\academy.ps1 <command>
#
#   init              create .env.academy once (secrets generated here; Gmail settings copied from .env.public)
#   admin             create the one Administrator (once); sign-in details go to build\admin-access.txt only
#   up [-SkipBuild]   build the image and start everything; prints the link and writes build\preview-access.txt
#   address           after a restart: read the tunnel's new link, update the email links and the access file
#   status            what runs, its health and its memory
#   backup            a database backup now, in backups\academy
#   restore <file>    replace the database with a backup (the current one is backed up first)
#   down              stop and remove the containers; the database and the backups stay
#   logs [service]    the last lines of the logs
#
# Nothing here prints a password. Only the containers of the compose project "academy" are touched.
param(
    [Parameter(Position = 0)][ValidateSet("init", "admin", "up", "address", "status", "backup", "restore", "down", "logs")][string]$Command = "status",
    [Parameter(Position = 1)][string]$Target = "",
    [switch]$SkipBuild
)
$ErrorActionPreference = "Stop"
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$envFile = Join-Path $root ".env.academy"
$accessFile = Join-Path $root "build\preview-access.txt"
$adminFile = Join-Path $root "build\admin-access.txt"
$base = @("compose", "--env-file", $envFile, "-f", (Join-Path $PSScriptRoot "compose.yml"))
function Get-Named { $v = Read-Env $envFile; [bool]($v["CLOUDFLARE_TUNNEL_TOKEN"] -and $v["ACADEMY_HOSTNAME"]) }
$names = @("manager", "author", "employee1", "employee2", "employee3")

function New-Secret([int]$length = 16) {
    $alphabet = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789"
    $bytes = New-Object byte[] $length
    [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    -join ($bytes | ForEach-Object { $alphabet[$_ % $alphabet.Length] })
}
function Read-Env([string]$path) {
    $found = [ordered]@{}
    if (Test-Path $path) { Get-Content $path -Encoding UTF8 | ForEach-Object { if ($_ -match "^([A-Z0-9_]+)=(.*)$") { $found[$Matches[1]] = $Matches[2] } } }
    $found
}
function Write-Env([hashtable]$values, [string[]]$header) {
    $lines = @($header) + ($values.Keys | ForEach-Object { "$_=$($values[$_])" })
    [IO.File]::WriteAllLines($envFile, $lines, (New-Object Text.UTF8Encoding $false))
}
function Invoke-Compose { & docker @compose @args; if ($LASTEXITCODE) { throw "docker compose $($args -join ' ') failed" } }
function Alias([string]$inbox, [string]$name) {
    if ($inbox -notmatch "@") { return "$name@preview.example" }
    $local, $domain = $inbox.Split("@", 2)
    "$local+$name@$domain"
}

function Initialize {
    if (Test-Path $envFile) { Write-Output ".env.academy exists; nothing changed."; return }
    $public = Read-Env (Join-Path $root ".env.public")
    $db = New-Secret 24
    $values = [ordered]@{
        "ACADEMY_PREVIEW" = "false"; "DJANGO_DEBUG" = "false"; "DJANGO_SECRET_KEY" = (New-Secret 64); "DJANGO_HSTS_SECONDS" = "0"
        # Any quick-tunnel address is accepted, so the site keeps answering after Docker restarts and the address changes.
        "DJANGO_ALLOWED_HOSTS" = ".trycloudflare.com,localhost"; "DJANGO_CSRF_TRUSTED_ORIGINS" = "https://*.trycloudflare.com"
        "CLIENT_IP_HEADER" = "CF-Connecting-IP"
        "ACADEMY_DB_PASSWORD" = $db; "DATABASE_URL" = "postgres://academy:$db@db:5432/academy"; "REDIS_URL" = "redis://redis:6379/0"
        "EMAIL_TEST_MODE" = "true"; "DEFAULT_FROM_EMAIL" = "EVE'S ARTS Academy <academy@preview.example>"
    }
    $gmail = @("EMAIL_BACKEND", "EMAIL_HOST", "EMAIL_PORT", "EMAIL_USE_TLS", "EMAIL_HOST_USER", "EMAIL_HOST_PASSWORD", "EMAIL_RELAY_IMAP_HOST", "EMAIL_RELAY_IMAP_PORT")
    if ($public["EMAIL_HOST_PASSWORD"] -and $public["EMAIL_HOST_USER"]) {
        foreach ($key in $gmail) { $values[$key] = $public[$key] }
        $inbox = $public["EMAIL_HOST_USER"].ToLowerInvariant()
        $values["EMAIL_TEST_MODE"] = "false"
        $values["DEFAULT_FROM_EMAIL"] = "EVE'S ARTS Academy <$inbox>"
        $values["PREVIEW_INBOX"] = $inbox
        # Real email, but only to the owner's own inbox and its "+" aliases (the sample accounts). Anyone else is
        # refused before Gmail is contacted, whatever happens in the app.
        $values["EMAIL_PILOT_RECIPIENTS"] = (@($inbox) + ($names | ForEach-Object { Alias $inbox $_ })) -join ","
        $values["EMAIL_ALLOW_ALL_RECIPIENTS"] = "false"
        # The Gmail account is shared with the published site (400 a day there); this keeps the two well under Gmail's limit.
        $values["OUTBOX_DAILY_LIMIT"] = "60"; $values["EMAIL_DAILY_LIMIT"] = "60"
        Write-Output "Gmail settings copied from .env.public; email goes only to the relay's own inbox and its aliases."
    } else {
        Write-Output "No Gmail settings in .env.public: email stays in test mode (nothing leaves this computer)."
    }
    Write-Env $values @("# EVE'S ARTS Academy on this computer. Generated by deploy\academy\academy.ps1 init. Never commit.")
    Write-Output "Created .env.academy"
}

function Get-TunnelHost {
    for ($i = 0; $i -lt 60; $i++) {
        $since = & docker inspect -f "{{.State.StartedAt}}" academy-tunnel-1 2>$null
        if ($since) {
            $log = (& cmd /c "docker logs --since $since academy-tunnel-1 2>&1") -join "`n"
            $found = [regex]::Matches($log, "https://((?!api\.)[a-z0-9]+(?:-[a-z0-9]+)+\.trycloudflare\.com)")
            if ($found.Count) { return $found[$found.Count - 1].Groups[1].Value }
        }
        Start-Sleep -Seconds 2
    }
    throw "The tunnel did not report an address"
}

function Set-Address {
    $values = Read-Env $envFile
    $site = if (Get-Named) { "https://$($values['ACADEMY_HOSTNAME'])" } else { "https://$(Get-TunnelHost)" }
    if ($values["SITE_URL"] -ne $site) {
        $values["SITE_URL"] = $site
        $values["AWARENESS_FRONTEND_URL"] = "$site/accounts/login/"
        $values["API_ALLOWED_ORIGINS"] = $site
        Write-Env $values @("# EVE'S ARTS Academy on this computer. Generated by deploy\academy\academy.ps1 init. Never commit.")
        # Email links use SITE_URL: the services that read it start again with the new one (no rebuild, no data touched).
        Invoke-Compose up -d --no-deps web worker
    }
    Write-Access $site
    Write-Output "Link: $site"
}

function Write-Access([string]$site) {
    $v = Read-Env $envFile
    $inbox = $v["PREVIEW_INBOX"]
    $stable = Get-Named
    $text = @(
        "EVE'S ARTS Academy", "", "Address   $site",
        $(if ($stable) { "          (stable: a named Cloudflare Tunnel)" } else { "          (temporary quick tunnel: it changes when Docker restarts; academy.ps1 address shows the new one)" }), "",
        "Administrator: the sign-in details are in build\admin-access.txt (created once by academy.ps1 admin).",
        "Employees create their own account at $site/sign-up/ when their work email is on the employee list.", "",
        $(if ($inbox) { "Email is real (Gmail) and, until you allow employees, goes only to $inbox and its + aliases." } else { "Email is in test mode: nothing is sent." }))
    New-Item -ItemType Directory -Force (Split-Path $accessFile) | Out-Null
    [IO.File]::WriteAllLines($accessFile, $text, (New-Object Text.UTF8Encoding $true))
}

function New-Administrator {
    $v = Read-Env $envFile
    $inbox = $v["PREVIEW_INBOX"]
    $email = if ($Target) { $Target } elseif ($inbox) { Alias $inbox "admin" } else { throw "Give the Administrator's email: academy.ps1 admin someone@example.com" }
    Invoke-Compose exec -T web python manage.py create_administrator --email $email --name "Administrator" --file /tmp/admin-access.txt
    New-Item -ItemType Directory -Force (Split-Path $adminFile) | Out-Null
    $container = (& docker @compose ps -q web)
    & docker cp "${container}:/tmp/admin-access.txt" $adminFile | Out-Null
    Invoke-Compose exec -T web rm -f /tmp/admin-access.txt
    Write-Output "Administrator: $email (password in build\admin-access.txt, nowhere else)"
}

function Save-Backup([string]$label = "manual") {
    $folder = Join-Path $root "backups\academy"
    New-Item -ItemType Directory -Force $folder | Out-Null
    $name = "academy-$label-$(Get-Date -Format 'yyyyMMdd-HHmmss').dump"
    Invoke-Compose exec -T backup sh -c "pg_dump -Fc -f /backups/$name.part && mv /backups/$name.part /backups/$name"
    $file = Join-Path $folder $name
    Write-Host "Backup: backups\academy\$name ($([math]::Round((Get-Item $file).Length / 1KB)) KB)"
    $file
}

# The tunnel mode follows .env.academy: named (stable) when it has a token and a hostname, quick otherwise.
$compose = $base + @("--profile", $(if ((Test-Path $envFile) -and (Get-Named)) { "named" } else { "quick" }))

switch ($Command) {
    "init" { Initialize }
    "admin" { New-Administrator }
    "up" {
        Initialize
        New-Item -ItemType Directory -Force (Join-Path $root "backups\academy") | Out-Null
        if (-not $SkipBuild) { Invoke-Compose build migrate }
        Invoke-Compose up -d --remove-orphans --wait db redis
        Invoke-Compose up -d --wait web worker caddy backup   # migrate runs first, as web waits for it to finish
        Invoke-Compose up -d $(if (Get-Named) { "tunnel-named" } else { "tunnel" })
        Set-Address
    }
    "address" { Set-Address }
    "status" {
        Invoke-Compose ps --format "table {{.Service}}\t{{.Status}}"
        & docker stats --no-stream --format "table {{.Name}}\t{{.MemUsage}}\t{{.CPUPerc}}" (& docker @compose ps -q)
    }
    "backup" { Save-Backup | Out-Null }
    "restore" {
        if (-not $Target -or -not (Test-Path $Target)) { throw "Give the backup file: academy.ps1 restore backups\academy\<file>.dump" }
        Save-Backup "before-restore" | Out-Null
        $leaf = Split-Path $Target -Leaf
        $inside = Join-Path $root "backups\academy\$leaf"
        if (-not (Test-Path $inside)) { Copy-Item $Target $inside }
        Invoke-Compose stop web worker
        Invoke-Compose exec -T backup pg_restore --clean --if-exists --no-owner -d academy "/backups/$leaf"
        if ($LASTEXITCODE) { Write-Output "pg_restore reported warnings (usually harmless 'does not exist' notes)." }
        Invoke-Compose up -d --wait web worker
        Write-Output "Restored $leaf"
    }
    "down" { Invoke-Compose down --remove-orphans }
    "logs" { if ($Target) { Invoke-Compose logs --tail 80 $Target } else { Invoke-Compose logs --tail 30 } }
}

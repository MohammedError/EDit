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
#   down              stop and remove the containers; the database and the backups stay (the watcher then waits)
#   logs [service]    the last lines of the logs
#   deploy <tag>      release the code in this folder: backup, tag the running image academy-app:<tag> for rollback,
#                     build, show the migration plan, migrate, then recreate web and worker only. The watcher stands
#                     aside for the whole release (build\academy.deploying).
#   watch             keep the academy reachable after a restart: starts Docker Desktop, starts only services that are
#                     not running (never migrate, never recreate), keeps email links on an address that answers, and
#                     republishes the entry page when a tunnel address changes (runs at sign-in)
#   monitor           the same checks as watch, read only: availability log, nothing started, written or published
#   autostart [off]   run "watch" at every Windows sign-in (scheduled task "EVES ARTS Academy"), or stop doing so
#   -Once             watch or monitor: one round, then stop      -DryRun   watch: say what would be done, do nothing
#
# Nothing here prints a password. Only the containers of the compose project "academy" are touched.
param(
    [Parameter(Position = 0)][ValidateSet("init", "admin", "up", "address", "status", "backup", "restore", "down", "logs", "deploy", "watch", "monitor", "autostart")][string]$Command = "status",
    [Parameter(Position = 1)][string]$Target = "",
    [switch]$SkipBuild,
    [switch]$Once,
    [switch]$DryRun
)
$ErrorActionPreference = "Stop"
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$envFile = Join-Path $root ".env.academy"
$accessFile = Join-Path $root "build\preview-access.txt"
$adminFile = Join-Path $root "build\admin-access.txt"
$pausedFile = Join-Path $root "build\academy.paused"
# Present while a release or a restore runs: the watcher then starts, writes and publishes nothing
$lockFile = Join-Path $root "build\academy.deploying"
$watchLog = Join-Path $root "build\logs\academy-watch.log"
$entryFile = Join-Path $root "build\logs\entry-published.txt"
$entryPage = "https://mohammederror.github.io/EDit/academy/"
$siteFile = Join-Path $root "build\run\site_url"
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
# Docker writes its progress to stderr. When this script's output is redirected, Windows PowerShell 5.1 turns each such
# line into an error, and with "Stop" the first one would end the script halfway (as it did on 25 December 2026, during
# a build). So native commands run with "Continue" and success is judged by the exit code alone.
function Invoke-Native([scriptblock]$run) {
    $saved = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try { & $run } finally { $ErrorActionPreference = $saved }
}
function Invoke-Compose {
    $rest = $args  # inside the script block $args would be the block's own, empty
    Invoke-Native { & docker @compose @rest }
    if ($LASTEXITCODE) { throw "docker compose $($rest -join ' ') failed" }
}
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
        # The Academy sends only individual account and certificate messages. This cap stays well under Gmail's daily limit.
        $values["OUTBOX_DAILY_LIMIT"] = "300"
        Write-Output "Gmail settings copied from .env.public."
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

function Set-Address([string]$chosen = "") {
    $values = Read-Env $envFile
    $site = if ($chosen) { $chosen } elseif ($values["STABLE_SITE_URL"]) { $values["STABLE_SITE_URL"] } elseif (Get-Named) { "https://$($values['ACADEMY_HOSTNAME'])" } else { "https://$(Get-TunnelHost)" }
    if (Get-Named) {
        # The stable hostname must be accepted by Django; quick-tunnel names stay allowed for the change-over.
        $hostName = $values["ACADEMY_HOSTNAME"]
        if ((",$($values['DJANGO_ALLOWED_HOSTS'])," -notlike "*,$hostName,*")) {
            $values["DJANGO_ALLOWED_HOSTS"] = "$hostName,$($values['DJANGO_ALLOWED_HOSTS'])"
            $values["DJANGO_CSRF_TRUSTED_ORIGINS"] = "https://$hostName,$($values['DJANGO_CSRF_TRUSTED_ORIGINS'])"
            $values["SITE_URL"] = ""
        }
    }
    # The running services read the address from this file at the moment they write a link: no restart.
    New-Item -ItemType Directory -Force (Split-Path $siteFile) | Out-Null
    [IO.File]::WriteAllText($siteFile, $site)
    $restart = $false
    if ($values["SITE_URL_FILE"] -ne "/run/academy/site_url" -or $values["STABLE_ENTRY_URL"] -ne $entryPage -or $values["AWARENESS_FRONTEND_URL"] -ne "/accounts/login/") {
        $values["SITE_URL_FILE"] = "/run/academy/site_url"; $values["STABLE_ENTRY_URL"] = $entryPage; $restart = $true
    }
    if ($values["SITE_URL"] -ne $site -or $restart) {
        $values["SITE_URL"] = $site
        # Relative on purpose: the home page sends visitors to sign in on whatever address they came through.
        $values["AWARENESS_FRONTEND_URL"] = "/accounts/login/"
        Write-Env $values @("# EVE'S ARTS Academy on this computer. Generated by deploy\academy\academy.ps1 init. Never commit.")
        # Only a change of settings needs the services to start again; a new address alone does not.
        if ($restart) { Invoke-Compose up -d --no-deps web worker }
    }
    Write-Access $site
    Write-Output "Link: $site"
}

function Write-Access([string]$site) {
    $v = Read-Env $envFile
    $inbox = $v["PREVIEW_INBOX"]
    $stable = Get-Named
    $text = @(
        "EVE'S ARTS Academy", "",
        $(if ($v["STABLE_SITE_URL"]) { "Address   $($v['STABLE_SITE_URL'])" } elseif ($stable) { "Address   $site" } else { "Address   $entryPage" }),
        $(if ($v["STABLE_SITE_URL"]) { "          (permanent: Cloudflare Worker + Workers VPC + tunnel-vpc; fallback $entryPage)" } elseif ($stable) { "          (stable: a named Cloudflare Tunnel)" } else { "          (stable entry page: it opens the academy at its current tunnel address, now $site)" }), "",
        "Administrator: the sign-in details are in build\admin-access.txt (created once by academy.ps1 admin).",
        "Employees create their own account from the sign-up page with an email address they own.", "",
        $(if ($inbox) { "Email is real (Gmail): account messages, the welcome and certificate notices, each to its one person." } else { "Email is in test mode: nothing is sent." }))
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

function Write-WatchLog([string]$text) {
    if ($DryRun) { Write-Output "[dry run] $text"; return }
    New-Item -ItemType Directory -Force (Split-Path $watchLog) | Out-Null
    "$(Get-Date -Format s) $text" | Add-Content -Path $watchLog -Encoding utf8
}
function Test-Held { (Test-Path $pausedFile) -or (Test-Path $lockFile) }
function Set-Lock([string]$why) {
    New-Item -ItemType Directory -Force (Split-Path $lockFile) | Out-Null
    Set-Content -Path $lockFile -Value "$why at $(Get-Date -Format s): the watcher stands aside until this file is gone"
}
function Test-Engine { & docker info *> $null; $LASTEXITCODE -eq 0 }
function Start-Engine {
    if (Test-Engine) { return $true }
    if ($DryRun) { Write-WatchLog "would start Docker Desktop"; return $false }
    if (-not (Get-Process "Docker Desktop" -ErrorAction SilentlyContinue)) {
        $exe = Join-Path $env:ProgramFiles "Docker\Docker\Docker Desktop.exe"
        if (-not (Test-Path $exe)) { Write-WatchLog "Docker Desktop is not installed at $exe"; return $false }
        Start-Process $exe
        Write-WatchLog "started Docker Desktop"
    }
    for ($i = 0; $i -lt 72 -and -not (Test-Engine); $i++) { Start-Sleep -Seconds 5 }
    Test-Engine
}
function Test-Site([string]$site) {
    try { (Invoke-WebRequest -UseBasicParsing -TimeoutSec 20 -Uri "$site/healthz").StatusCode -eq 200 } catch { $false }
}
function Find-TunnelHost([string]$container = "academy-tunnel-1") {
    $since = & docker inspect -f "{{.State.StartedAt}}" $container 2>$null
    if (-not $since) { return $null }
    $log = (& cmd /c "docker logs --since $since $container 2>&1") -join "`n"
    $found = [regex]::Matches($log, "https://((?!api\.)[a-z0-9]+(?:-[a-z0-9]+)+\.trycloudflare\.com)")
    if ($found.Count) { $found[$found.Count - 1].Groups[1].Value } else { $null }
}
function Publish-Entry([string[]]$sites) {
    $list = ($sites -join " ")
    $done = if (Test-Path $entryFile) { (Get-Content $entryFile -Raw).Trim() } else { "" }
    if ($done -eq $list) { return }
    if ($DryRun) { Write-WatchLog "would publish the entry page with $list"; return }
    $python = (Get-Command python -ErrorAction SilentlyContinue).Source
    if (-not $python) { Write-WatchLog "python is not installed: the entry page was not updated"; return }
    # If GitHub cannot be reached the page keeps its previous list, and this runs again a minute later.
    $output = & $python (Join-Path $root "scripts\publish_entry.py") @sites --push 2>&1
    if ($LASTEXITCODE -eq 0) {
        [IO.File]::WriteAllText($entryFile, $list)
        Write-WatchLog "entry page now lists $list ($($output -join ' '))"
    } else { Write-WatchLog "entry page update failed, will retry: $($output -join ' ')" }
}
function Write-Availability([string]$line) {
    if ($DryRun) { Write-Output "[dry run] availability $line"; return }
    $file = Join-Path $root "build\logs\availability.csv"
    if (-not (Test-Path $file)) { "time,tunnel_a,tunnel_b,email_links,entry_page" | Set-Content -Path $file -Encoding utf8 }
    $line | Add-Content -Path $file -Encoding utf8
}
# The addresses the academy can be reached at: the permanent one first, then the tunnels as their logs report them.
# The list follows the addresses, not their health: the entry page asks each one before it opens it, so a list that
# changed only when a check missed would publish a commit for nothing.
function Get-Addresses($values) {
    $list = @()
    if ($values["STABLE_SITE_URL"]) { $list += $values["STABLE_SITE_URL"] }
    if (Get-Named) { $list += "https://$($values['ACADEMY_HOSTNAME'])" }
    else { $list += @(@("academy-tunnel-1", "academy-tunnel-b-1") | ForEach-Object { Find-TunnelHost $_ } | Where-Object { $_ } | ForEach-Object { "https://$_" }) }
    @($list | Select-Object -Unique)
}
# Email links read build\run\site_url at the moment they are written (apps/core/site.py), so moving them is one small
# file. The watcher never rewrites .env.academy and never restarts a service for this.
function Set-SiteFile([string]$site) {
    if ($DryRun) { Write-WatchLog "would move email links to $site"; return }
    New-Item -ItemType Directory -Force (Split-Path $siteFile) | Out-Null
    [IO.File]::WriteAllText($siteFile, $site)
}
function Watch-Academy([switch]$MonitorOnly) {
    $script:misses = 0
    $script:held = $false
    $script:wasMissing = @()  # services missing in the previous round: only what stays missing is started
    if ($MonitorOnly) { Write-WatchLog "monitor started (read only)" } else { Write-WatchLog "watch started" }
    while ($true) {
        try {
            $values = Read-Env $envFile
            $acting = -not $MonitorOnly
            if ($acting -and (Test-Held)) {
                if (-not $script:held) { Write-WatchLog "standing aside: $((@($pausedFile, $lockFile) | Where-Object { Test-Path $_ } | ForEach-Object { Split-Path $_ -Leaf }) -join ' ')" }
                $script:held = $true
                $acting = $false
            } elseif ($script:held) { Write-WatchLog "back after standing aside"; $script:held = $false }
            if ($acting) {
                if (-not (Start-Engine)) { Write-WatchLog "the Docker engine is not running"; if ($Once) { break }; Start-Sleep -Seconds 60; continue }
                $wanted = @("db", "redis", "web", "worker", "caddy", "backup") + $(if (Get-Named) { @("tunnel-named") } else { @("tunnel", "tunnel-b") })
                if ($values["VPC_TUNNEL_TOKEN"]) { $wanted += "tunnel-vpc" }
                $running = @(& docker @compose ps --status running --services 2>$null)
                $missingNow = @($wanted | Where-Object { $running -notcontains $_ })
                # A container being recreated by a release is briefly absent, and docker answers slowly while it builds:
                # start only what was missing a round ago too, and look at the lock again just before acting
                # (25 December 2026: a round that began just before a release started web during it).
                $missing = @($missingNow | Where-Object { $script:wasMissing -contains $_ })
                $script:wasMissing = $missingNow
                if ($missing.Count -and (Test-Held)) { Write-WatchLog "standing aside: a release or restore began"; $missing = @() }
                if ($missing.Count) {
                    # Only what is not running, as it was: no migration (web's dependency), no recreated container
                    # (so an image built for a release never goes live from here), no build.
                    if ($DryRun) { Write-WatchLog "would start: $($missing -join ' ')" }
                    else {
                        Write-WatchLog "starting: $($missing -join ' ')"
                        & docker @compose up -d --no-build --no-deps --no-recreate @missing 2>&1 | Out-Null
                        Start-Sleep -Seconds 20
                    }
                }
            }
            $candidates = Get-Addresses $values
            $current = if (Test-Path $siteFile) { (Get-Content $siteFile -Raw).Trim() } else { $values["SITE_URL"] }
            $healthy = @($candidates | Where-Object { Test-Site $_ })
            if ($healthy -contains $current) { $script:misses = 0 } else { $script:misses += 1 }
            if ($acting -and (Test-Held)) { $acting = $false }  # a release may have begun during the checks above
            if ($acting) {
                $stable = $values["STABLE_SITE_URL"]
                if ($stable -and ($healthy -contains $stable) -and $current -ne $stable) {
                    # Back on (or onto) the permanent address as soon as it answers.
                    Write-WatchLog "email links move from $current to $stable"
                    Set-SiteFile $stable
                    $current = $stable
                } elseif ($healthy.Count -and ($healthy -notcontains $current) -and $script:misses -ge 3) {
                    # Three missed checks in a row (a restarting tunnel is back within a minute) and another answers.
                    $next = $healthy[0]
                    Write-WatchLog "email links move from $current to $next"
                    Set-SiteFile $next
                    $current = $next
                }
                if ($candidates.Count) { Publish-Entry $candidates }
            }
            $entryOk = try { (Invoke-WebRequest -UseBasicParsing -TimeoutSec 15 -Uri "$($entryPage)address.json?t=$([DateTime]::UtcNow.Ticks)").StatusCode -eq 200 } catch { $false }
            $a = if ($candidates.Count -ge 1) { [int]($healthy -contains $candidates[0]) } else { 0 }
            $b = if ($candidates.Count -ge 2) { [int]($healthy -contains $candidates[1]) } else { "" }
            Write-Availability ("{0},{1},{2},{3},{4}" -f (Get-Date -Format s), $a, $b, [int]($healthy -contains $current), [int]$entryOk)
        } catch { Write-WatchLog "watch error: $($_.Exception.Message)" }
        if ($Once) { break }
        Start-Sleep -Seconds 60
    }
}
function Register-Autostart {
    $taskName = "EVES ARTS Academy"
    if ($Target -eq "off") {
        Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
        Write-Output "Removed the scheduled task '$taskName'"
        return
    }
    $script = Join-Path $PSScriptRoot "academy.ps1"
    $action = New-ScheduledTaskAction -Execute "powershell.exe" -WorkingDirectory $root `
        -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$script`" watch"
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
        -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Force `
        -Description "EVES ARTS Academy: start Docker Desktop and the academy after sign-in, follow the tunnel address and keep the entry page $entryPage current" | Out-Null
    # The earlier public instance was removed with all of Docker on 2026-12-21; its sign-in task has nothing left to start.
    if (Get-ScheduledTask -TaskName "Pause public instance" -ErrorAction SilentlyContinue) {
        Unregister-ScheduledTask -TaskName "Pause public instance" -Confirm:$false
        Write-Output "Removed the old task 'Pause public instance' (its stack no longer exists)"
    }
    Write-Output "Registered '$taskName': runs at every sign-in (log: build\logs\academy-watch.log). Remove: academy.ps1 autostart off"
}

# The tunnel mode follows .env.academy: named (stable) when it has a token and a hostname, quick otherwise.
$compose = $base + @("--profile", $(if ((Test-Path $envFile) -and (Get-Named)) { "named" } else { "quick" }))
# The Workers VPC tunnel (stable workers.dev address) runs beside the others whenever its token is set.
if ((Test-Path $envFile) -and (Read-Env $envFile)["VPC_TUNNEL_TOKEN"]) { $compose += @("--profile", "vpc") }

switch ($Command) {
    "init" { Initialize }
    "admin" { New-Administrator }
    "up" {
        Remove-Item $pausedFile -ErrorAction SilentlyContinue
        Initialize
        New-Item -ItemType Directory -Force (Join-Path $root "backups\academy") | Out-Null
        if (-not $SkipBuild) { Invoke-Compose build migrate }
        Invoke-Compose up -d --remove-orphans --wait db redis
        Invoke-Compose up -d --wait web worker caddy backup   # migrate runs first, as web waits for it to finish
        if (Get-Named) { Invoke-Compose up -d tunnel-named } else { Invoke-Compose up -d tunnel tunnel-b }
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
        Set-Lock "academy.ps1 restore"  # the watcher must not start web or worker while the database is replaced
        try {
            Save-Backup "before-restore" | Out-Null
            $leaf = Split-Path $Target -Leaf
            $inside = Join-Path $root "backups\academy\$leaf"
            if (-not (Test-Path $inside)) { Copy-Item $Target $inside }
            Invoke-Compose stop web worker
            Invoke-Compose exec -T backup pg_restore --clean --if-exists --no-owner -d academy "/backups/$leaf"
            if ($LASTEXITCODE) { Write-Output "pg_restore reported warnings (usually harmless 'does not exist' notes)." }
            Invoke-Compose up -d --wait web worker
            Write-Output "Restored $leaf"
        } finally { Remove-Item $lockFile -ErrorAction SilentlyContinue }
    }
    "deploy" {
        if ($Target -notmatch "^[a-z0-9][a-z0-9.-]{2,60}$") { throw "Give a rollback tag for the image running now: academy.ps1 deploy before-<change>" }
        # The rollback point is the image web runs now, not whatever academy-app:current points to (a build that ran
        # without being released would have moved that). An existing tag is never moved to another image.
        $running = (Invoke-Native { & docker inspect -f "{{.Image}}" academy-web-1 }) | Select-Object -Last 1
        if ($LASTEXITCODE -or "$running" -notmatch "^sha256:") { throw "could not read the image web is running" }
        $tagged = (Invoke-Native { & docker image inspect -f "{{.Id}}" "academy-app:$Target" 2>$null }) | Select-Object -Last 1
        if ("$tagged" -match "^sha256:" -and "$tagged" -ne "$running") { throw "academy-app:$Target already names another image; choose a new rollback tag" }
        Set-Lock "academy.ps1 deploy $Target"
        try {
            Save-Backup "deploy" | Out-Null
            Invoke-Native { & docker tag "$running" "academy-app:$Target" }
            if ($LASTEXITCODE) { throw "could not tag the running image" }
            Write-Output "Rollback image: academy-app:$Target ($("$running".Substring(7, 12)))"
            Invoke-Compose build migrate
            Write-Output "Migration plan:"
            Invoke-Compose run --rm --no-deps migrate python manage.py migrate --plan
            Invoke-Compose run --rm --no-deps migrate
            Invoke-Compose up -d --no-deps --wait web worker
            Write-Output "Deployed. Roll back: docker tag academy-app:$Target academy-app:current, then docker compose ... up -d --no-deps web worker (a schema change also needs the backup restored)."
        } finally { Remove-Item $lockFile -ErrorAction SilentlyContinue }
    }
    "down" {
        New-Item -ItemType Directory -Force (Split-Path $pausedFile) | Out-Null
        Set-Content -Path $pausedFile -Value "academy.ps1 down at $(Get-Date -Format s): the watcher leaves the academy stopped until academy.ps1 up"
        Invoke-Compose down --remove-orphans
    }
    "watch" { $ErrorActionPreference = "Continue"; Watch-Academy }
    "monitor" { $ErrorActionPreference = "Continue"; Watch-Academy -MonitorOnly }
    "autostart" { Register-Autostart }
    "logs" { if ($Target) { Invoke-Compose logs --tail 80 $Target } else { Invoke-Compose logs --tail 30 } }
}

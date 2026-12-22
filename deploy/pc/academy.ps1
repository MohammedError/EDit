# Pause (and the earlier EVE'S ARTS academy stack) on this Windows PC (Docker Desktop + Cloudflare Tunnel).
# Run it through academy.cmd (no execution-policy change needed), from any folder:
#
#   deploy\pc\academy.cmd init               create .env.production with generated secrets (once)
#   deploy\pc\academy.cmd up                 build, migrate and start; the tunnel starts once its token is set
#   deploy\pc\academy.cmd status             services, published ports, tunnel, email mode, last verified backup
#   deploy\pc\academy.cmd logs [service]     follow logs (api, web, worker, beat, cloudflared, backup, ...)
#   deploy\pc\academy.cmd backup             take a verified backup now (dump + restore test)
#   deploy\pc\academy.cmd backups            list backups
#   deploy\pc\academy.cmd restore <file> -Yes   replace the database with a backup (a safety backup is taken first)
#   deploy\pc\academy.cmd admin              create an administrator (interactive)
#   deploy\pc\academy.cmd check              Django deployment checks on the API and the admin
#   deploy\pc\academy.cmd stop               stop everything (data is kept)
#   deploy\pc\academy.cmd compose <args>     any docker compose command with the right files and env
#   deploy\pc\academy.cmd tunnel-sync -Public   publish the quick tunnel's current address as api.json on Pages
#                                            (-Watch keeps checking every minute and republishes when it changes)
#   deploy\pc\academy.cmd email-relay -Public   real email through an authenticated relay (for example a Gmail
#                                            account with an app password): asks for the account and the app
#                                            password (hidden), restarts the stack and proves delivery (email-verify)
#   deploy\pc\academy.cmd email-verify -Public  send a code through the relay to its own mailbox and read it back
#   deploy\pc\academy.cmd autostart -Public     after every Windows sign-in: start Docker Desktop and keep api.json in
#                                            step with the quick tunnel (a per-user scheduled task; "autostart off")
#
# -Public runs the independent public instance: .env.public, deploy/public/compose.override.yml, a free Cloudflare
# Quick Tunnel in front of the API-only instance, and email through the self-hosted Postal (deploy/postal).
# -Rehearsal uses .env.rehearsal and deploy/rehearsal/compose.override.yml: the same stack with fictitious data,
# a temporary Cloudflare Quick Tunnel and Mailpit. Production data is never touched (separate volumes).
# Data volumes are created here and are "external", so `docker compose down -v` cannot delete them.

[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet('init', 'up', 'stop', 'status', 'logs', 'backup', 'backups', 'restore', 'admin', 'check',
        'tunnel-url', 'tunnel-sync', 'compose', 'email-relay', 'email-verify', 'autostart')]
    [string]$Command = 'status',
    [Parameter(Position = 1, ValueFromRemainingArguments = $true)]
    [string[]]$Rest = @(),
    [string]$EnvFile = '',
    [switch]$Rehearsal,
    [switch]$Public,
    [switch]$Watch,
    [switch]$Yes
)

$ErrorActionPreference = 'Continue'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if ($Rehearsal -and $Public) { Write-Host 'Use either -Rehearsal or -Public, not both.'; exit 2 }
if (-not $EnvFile) { $EnvFile = if ($Rehearsal) { '.env.rehearsal' } elseif ($Public) { '.env.public' } else { '.env.production' } }
$Quick = $Rehearsal -or $Public

function Write-Info([string]$Text) { Write-Host $Text }
function Write-Ok([string]$Text) { Write-Host "  OK    $Text" -ForegroundColor Green }
function Write-Warn([string]$Text) { Write-Host "  WARN  $Text" -ForegroundColor Yellow }
function Write-Bad([string]$Text) { Write-Host "  FAIL  $Text" -ForegroundColor Red }

function Read-EnvFile([string]$Path) {
    $values = @{}
    if (-not (Test-Path $Path)) { return $values }
    foreach ($line in [System.IO.File]::ReadAllLines((Join-Path $Root $Path), [System.Text.Encoding]::UTF8)) {
        if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$') {
            $value = $Matches[2].Trim()
            if ($value.Length -ge 2 -and (($value[0] -eq '"' -and $value[-1] -eq '"') -or ($value[0] -eq "'" -and $value[-1] -eq "'"))) {
                $value = $value.Substring(1, $value.Length - 2)
            }
            $values[$Matches[1]] = $value
        }
    }
    return $values
}

function New-Secret([int]$Bytes = 48) {
    $buffer = New-Object byte[] $Bytes
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($buffer)
    $rng.Dispose()
    return [Convert]::ToBase64String($buffer).TrimEnd('=').Replace('+', '-').Replace('/', '_')
}

function Set-EnvValue([string]$Text, [string]$Key, [string]$Value) {
    $pattern = '(?m)^' + [regex]::Escape($Key) + '=.*$'
    $line = "$Key=$Value"
    if ([regex]::IsMatch($Text, $pattern)) { return [regex]::Replace($Text, $pattern, $line.Replace('$', '$$')) }
    return $Text.TrimEnd("`n") + "`n$line`n"
}

function Invoke-Docker([string[]]$Arguments) {
    & docker @Arguments | Out-Host
    return $LASTEXITCODE
}

Push-Location $Root
try {
    if ($Command -eq 'init') {
        $target = Join-Path $Root $EnvFile
        if (Test-Path $target) { Write-Bad "$EnvFile already exists; nothing changed."; exit 1 }
        $text = [System.IO.File]::ReadAllText((Join-Path $Root '.env.production.example'), [System.Text.Encoding]::UTF8)
        $text = $text.Replace("`r`n", "`n")
        $dbPassword = New-Secret 24
        $text = Set-EnvValue $text 'DJANGO_SECRET_KEY' (New-Secret 48)
        $text = Set-EnvValue $text 'POSTGRES_PASSWORD' $dbPassword
        $text = Set-EnvValue $text 'DATABASE_URL' "postgres://academy:$dbPassword@db:5432/academy"
        $text = Set-EnvValue $text 'ANYMAIL_WEBHOOK_SECRET' ("webhook:" + (New-Secret 24))
        if ($Rehearsal) {
            $overrides = [ordered]@{
                'ACADEMY_INSTANCE' = 'rehearsal'; 'APP_ENV_FILE' = '.env.rehearsal'; 'ADMIN_PORT' = '8444'
                'DJANGO_CSRF_TRUSTED_ORIGINS' = 'https://localhost:8444'; 'SITE_URL' = 'https://localhost:8444'
                'API_PUBLIC_HOST' = '.trycloudflare.com'; 'CLOUDFLARE_TUNNEL_TOKEN' = ''
                'AWARENESS_FRONTEND_URL' = 'https://localhost:9443/'
                'CERTIFICATE_VERIFY_BASE_URL' = 'https://localhost:9443/verify/'
                'API_ALLOWED_ORIGINS' = 'https://localhost:9443'
                'EMAIL_TEST_MODE' = 'true'; 'EMAIL_TEST_BACKEND' = 'django.core.mail.backends.smtp.EmailBackend'
                'EMAIL_TEST_HOST' = 'mailpit'; 'EMAIL_TEST_PORT' = '1025'
                'DEFAULT_FROM_EMAIL' = "EVE'S ARTS Awareness <awareness@example.test>"
                'BACKUP_DIR_HOST' = './backups/rehearsal'; 'BACKUP_COPY_DIR' = ''
            }
            foreach ($key in $overrides.Keys) { $text = Set-EnvValue $text $key $overrides[$key] }
        }
        if ($Public) {
            $postalEnv = 'deploy/postal/config/app.env'
            if (-not (Test-Path (Join-Path $Root $postalEnv))) {
                Write-Bad "$postalEnv not found. Set up Postal first: deploy\postal\postal.cmd init, then provision."
                exit 1
            }
            $pages = 'https://mohammederror.github.io'
            $overrides = [ordered]@{
                'ACADEMY_INSTANCE' = 'public'; 'APP_ENV_FILE' = '.env.public'; 'ADMIN_PORT' = '8445'
                'DJANGO_CSRF_TRUSTED_ORIGINS' = 'https://localhost:8445'; 'SITE_URL' = 'https://localhost:8445'
                'API_PUBLIC_HOST' = '.trycloudflare.com'; 'CLOUDFLARE_TUNNEL_TOKEN' = ''
                'COMPANY_NAME' = 'Pause'
                'AWARENESS_FRONTEND_URL' = "$pages/EDit/preview/"
                'CERTIFICATE_VERIFY_BASE_URL' = "$pages/EDit/preview/verify/"
                'API_ALLOWED_ORIGINS' = $pages
                'AWARENESS_OPEN_REGISTRATION' = 'true'
                'EMAIL_PILOT_RECIPIENTS' = ''
                'BACKUP_DIR_HOST' = './backups/public'; 'BACKUP_COPY_DIR' = ''
            }
            foreach ($key in $overrides.Keys) { $text = Set-EnvValue $text $key $overrides[$key] }
            # Postal's SMTP credential, webhook key and sender, written by `postal.cmd provision`.
            $postal = Read-EnvFile $postalEnv
            foreach ($key in $postal.Keys) { $text = Set-EnvValue $text $key $postal[$key] }
        }
        [System.IO.File]::WriteAllText($target, $text, (New-Object System.Text.UTF8Encoding $false))
        Write-Ok "Created $EnvFile with new random secrets (git-ignored; keep it only on this PC)."
        if ($Public) {
            Write-Info "Next: deploy\pc\academy.cmd up -Public, then deploy\pc\academy.cmd tunnel-sync -Public"
        } elseif (-not $Rehearsal) {
            Write-Info "Next: fill in API_PUBLIC_HOST, CLOUDFLARE_TUNNEL_TOKEN, the report contacts and, when ready,"
            Write-Info "the Microsoft 365 values. Then run: deploy\pc\academy.cmd up"
        }
        exit 0
    }

    if (-not (Test-Path (Join-Path $Root $EnvFile))) {
        Write-Bad "$EnvFile not found. Create it first: deploy\pc\academy.cmd init$(if ($Rehearsal) { ' -Rehearsal' } elseif ($Public) { ' -Public' })"
        exit 1
    }
    $envValues = Read-EnvFile $EnvFile
    $instance = if ($envValues['ACADEMY_INSTANCE']) { $envValues['ACADEMY_INSTANCE'] } else { 'prod' }
    if ($Rehearsal -and $instance -eq 'prod') { Write-Bad "A rehearsal env file must set ACADEMY_INSTANCE (not prod)."; exit 1 }
    if ($Public -and $instance -ne 'public') { Write-Bad "A public env file must set ACADEMY_INSTANCE=public."; exit 1 }
    if (-not $Quick -and $instance -ne 'prod') { Write-Warn "ACADEMY_INSTANCE=$instance (not prod)." }
    $project = "eves-arts-academy-$instance"
    $tunnelOn = (-not $Quick) -and [bool]$envValues['CLOUDFLARE_TUNNEL_TOKEN']
    $adminPort = if ($envValues['ADMIN_PORT']) { $envValues['ADMIN_PORT'] } else { '8443' }
    $backupDir = if ($envValues['BACKUP_DIR_HOST']) { $envValues['BACKUP_DIR_HOST'] } else { './backups' }
    $env:APP_ENV_FILE = $EnvFile

    $compose = @('compose', '-p', $project, '--env-file', $EnvFile, '-f', 'docker-compose.prod.yml')
    if ($Rehearsal) { $compose += @('-f', 'deploy/rehearsal/compose.override.yml') }
    if ($Public) { $compose += @('-f', 'deploy/public/compose.override.yml') }
    if ($tunnelOn) { $compose += @('--profile', 'tunnel') }

    function Get-EmailMode {
        if ($envValues['EMAIL_TEST_MODE'] -ne 'false') { return 'test mode: nothing is delivered (sandbox only)' }
        if ($envValues['EMAIL_RELAY_IMAP_HOST'] -and $envValues['EMAIL_HOST'] -and $envValues['EMAIL_HOST'] -ne 'postal-smtp') {
            return "LIVE through the authenticated relay $($envValues['EMAIL_HOST']) (real email to every recipient; bounces read over IMAP)"
        }
        if ($envValues['POSTAL_RELAY_IS_SANDBOX'] -eq 'true') { return 'Postal, relaying to the local Mailpit sandbox: nobody outside this PC receives anything' }
        $pilot = @(($envValues['EMAIL_PILOT_RECIPIENTS'] -split ',') | Where-Object { $_.Trim() })
        if ($pilot.Count -gt 0) { return "PILOT: real email only to $($pilot.Count) allowed address(es)/domain(s)" }
        if ($envValues['EMAIL_ALLOW_ALL_RECIPIENTS'] -eq 'true') { return 'LIVE: real email to every recipient' }
        return 'real sending is BLOCKED (no pilot addresses and EMAIL_ALLOW_ALL_RECIPIENTS is not true)'
    }

    function Get-QuickTunnelUrl {
        $logs = & docker @compose logs --no-color quick-tunnel 2>$null
        $found = $logs | Select-String -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' -AllMatches |
            ForEach-Object { $_.Matches } | Select-Object -Last 1
        if ($found) { return $found.Value }
        return $null
    }

    function Test-Health([string]$Url) {
        try {
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 15
            return $response.StatusCode
        } catch { return $null }
    }

    switch ($Command) {
        'up' {
            foreach ($name in @('db', 'redis', 'caddy')) {
                & docker volume create "academy-$instance-$name" | Out-Null
            }
            # Only an instance whose email goes through the (retired) Postal sandbox needs its network.
            if ($Public -and $envValues['EMAIL_HOST'] -eq 'postal-smtp' -and -not (& docker network ls --filter name=^pause-mail$ --format '{{.Name}}')) {
                Write-Bad 'The pause-mail network does not exist: start Postal first (deploy\postal\postal.cmd up).'
                exit 1
            }
            if (-not $Quick -and -not $tunnelOn) {
                & docker @compose rm --stop --force cloudflared 2>$null | Out-Null
            }
            Write-Info "Starting $project (email: $(Get-EmailMode))"
            $code = Invoke-Docker ($compose + @('up', '-d', '--build', '--remove-orphans'))
            if ($code -ne 0) { Write-Bad "docker compose up failed ($code)"; exit $code }
            Write-Info ""
            Write-Info "Admin console (this PC only): https://localhost:$adminPort/manage/"
            if ($Public) {
                Write-Info "Publish the API address for the site: deploy\pc\academy.cmd tunnel-sync -Public"
            } elseif ($Rehearsal) {
                Write-Info "Quick tunnel URL: deploy\pc\academy.cmd tunnel-url -Rehearsal (may take a few seconds)"
            } elseif (-not $tunnelOn) {
                Write-Warn "No CLOUDFLARE_TUNNEL_TOKEN yet: the API is not reachable from the internet."
            }
            Write-Info "Check health with: deploy\pc\academy.cmd status$(if ($Rehearsal) { ' -Rehearsal' } elseif ($Public) { ' -Public' })"
        }
        'stop' {
            exit (Invoke-Docker ($compose + @('stop')))
        }
        'logs' {
            exit (Invoke-Docker ($compose + @('logs', '-f', '--tail', '200') + $Rest))
        }
        'compose' {
            exit (Invoke-Docker ($compose + $Rest))
        }
        'tunnel-url' {
            if (-not $Quick) { Write-Info "Production uses the named tunnel: https://$($envValues['API_PUBLIC_HOST'])"; exit 0 }
            $url = Get-QuickTunnelUrl
            if ($url) { Write-Output $url; exit 0 }
            Write-Bad 'No quick tunnel URL in the logs yet.'; exit 1
        }
        'tunnel-sync' {
            if (-not $Public) { Write-Bad 'tunnel-sync is for the public instance: add -Public.'; exit 2 }
            $published = ''
            try {
                $live = Invoke-WebRequest -UseBasicParsing -TimeoutSec 15 -Uri ("https://mohammederror.github.io/EDit/preview/api.json?v=" + [DateTime]::UtcNow.Ticks)
                $published = (($live.Content | ConvertFrom-Json).api_base -replace '/api/v1$', '')
            } catch { $published = '' }
            do {
                $url = $null
                for ($i = 0; $i -lt 18 -and -not $url; $i++) {
                    $candidate = Get-QuickTunnelUrl
                    if ($candidate -and (Test-Health "$candidate/healthz") -eq 200) { $url = $candidate }
                    else { Start-Sleep -Seconds 5 }
                }
                if (-not $url) {
                    Write-Bad 'The quick tunnel has no healthy address yet (is the stack up? academy.cmd status -Public).'
                    if (-not $Watch) { exit 1 }
                } elseif ($url -ne $published) {
                    Write-Info "Publishing $url/api/v1 as preview/api.json on GitHub Pages"
                    & python (Join-Path $Root 'scripts\publish_pages.py') --api-json "$url/api/v1" --target preview --push
                    if ($LASTEXITCODE -ne 0) { Write-Bad "Publishing api.json failed ($LASTEXITCODE)"; if (-not $Watch) { exit $LASTEXITCODE } }
                    else { $published = $url; Write-Ok "The site now uses $url (Pages takes a minute or two to update)" }
                }
                if ($Watch) { Start-Sleep -Seconds 60 }
            } while ($Watch)
        }
        'email-relay' {
            if (-not $Public) { Write-Bad 'email-relay is for the public instance: add -Public.'; exit 2 }
            Write-Info 'Real email for Pause through an authenticated SMTP relay.'
            Write-Info 'Free option: a Gmail account with 2-Step Verification and an app password'
            Write-Info '(https://myaccount.google.com/apppasswords). Recipients see this account as the sender,'
            Write-Info 'so a dedicated account created only for this (a new Gmail address of your choice) is best.'
            Write-Info 'The password is typed here only, stored in .env.public on this PC (git-ignored), never shown.'
            $address = (Read-Host 'Sending account (email address)').Trim()
            if ($address -notmatch '^[^@\s]+@[^@\s]+\.[^@\s]+$') { Write-Bad 'That is not an email address.'; exit 2 }
            $domain = $address.Split('@')[1].ToLowerInvariant()
            $known = @{
                'gmail.com' = @('smtp.gmail.com', 'imap.gmail.com'); 'googlemail.com' = @('smtp.gmail.com', 'imap.gmail.com')
                'zohomail.com' = @('smtp.zoho.com', 'imap.zoho.com'); 'zoho.com' = @('smtp.zoho.com', 'imap.zoho.com')
                'gmx.com' = @('mail.gmx.com', 'imap.gmx.com'); 'yahoo.com' = @('smtp.mail.yahoo.com', 'imap.mail.yahoo.com')
            }
            if ($known.ContainsKey($domain)) { $smtpHost, $imapHost = $known[$domain] }
            else {
                $smtpHost = (Read-Host 'SMTP server (port 587, STARTTLS)').Trim()
                $imapHost = (Read-Host 'IMAP server (port 993, for bounces and the delivery check)').Trim()
            }
            $secure = Read-Host 'App password (input hidden)' -AsSecureString
            $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
            try { $plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
            $plain = $plain -replace '\s', ''   # Google shows app passwords in groups of four
            if (-not $plain) { Write-Bad 'No password entered; nothing changed.'; exit 2 }
            $path = Join-Path $Root $EnvFile
            $backup = "$path.before-relay-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
            Copy-Item $path $backup
            $text = [System.IO.File]::ReadAllText($path, [System.Text.Encoding]::UTF8).Replace("`r`n", "`n")
            $values = [ordered]@{
                'EMAIL_TEST_MODE' = 'false'; 'EMAIL_BACKEND' = 'django.core.mail.backends.smtp.EmailBackend'
                'EMAIL_HOST' = $smtpHost; 'EMAIL_PORT' = '587'; 'EMAIL_USE_TLS' = 'true'
                'EMAIL_HOST_USER' = $address; 'EMAIL_HOST_PASSWORD' = $plain
                'DEFAULT_FROM_EMAIL' = "Pause <$address>"; 'EMAIL_RELAY_IMAP_HOST' = $imapHost; 'EMAIL_RELAY_IMAP_PORT' = '993'
                'POSTAL_RELAY_IS_SANDBOX' = 'false'; 'EMAIL_PILOT_RECIPIENTS' = ''; 'EMAIL_ALLOW_ALL_RECIPIENTS' = 'true'
                # Consumer Gmail allows about 500 recipients a day; stay below it so the account is never suspended.
                'OUTBOX_DAILY_LIMIT' = '400'
            }
            foreach ($key in $values.Keys) { $text = Set-EnvValue $text $key $values[$key] }
            [System.IO.File]::WriteAllText($path, $text, (New-Object System.Text.UTF8Encoding $false))
            $plain = $null; $text = $null
            Write-Ok "Saved the relay settings in $EnvFile (previous version: $(Split-Path $backup -Leaf))."
            Write-Info 'Restarting the app services with the new settings (the tunnel and its address stay as they are)...'
            $code = Invoke-Docker ($compose + @('up', '-d', 'api', 'web', 'worker', 'beat'))
            if ($code -ne 0) { Write-Bad "docker compose up failed ($code)"; exit $code }
            Write-Info 'Proving delivery: a code goes through the relay to its own mailbox and is read back over IMAP...'
            $code = Invoke-Docker ($compose + @('exec', '-T', 'worker', 'python', 'manage.py', 'verify_mail_relay'))
            if ($code -ne 0) {
                Write-Bad 'The relay check failed. Usual causes: a mistyped app password, 2-Step Verification off, or IMAP'
                Write-Bad 'disabled for the account. Run this command again to correct it; until then nothing is sent.'
                exit $code
            }
            Write-Ok 'Real email is on: codes and certificates now reach real inboxes.'
        }
        'email-verify' {
            exit (Invoke-Docker ($compose + @('exec', '-T', 'worker', 'python', 'manage.py', 'verify_mail_relay')))
        }
        'autostart' {
            if (-not $Public) { Write-Bad 'autostart is for the public instance: add -Public.'; exit 2 }
            $taskName = 'Pause public instance'
            if ($Rest.Count -gt 0 -and $Rest[0] -eq 'off') {
                Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
                Write-Ok "Removed the scheduled task '$taskName'."
                exit 0
            }
            $script = Join-Path $Root 'deploy\pc\autostart.ps1'
            $action = New-ScheduledTaskAction -Execute 'powershell.exe' `
                -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$script`"" -WorkingDirectory $Root
            $trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
            $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
                -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 5)
            Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings `
                -Description 'Pause: start Docker Desktop and keep preview/api.json in step with the quick tunnel.' -Force | Out-Null
            Write-Ok "Registered '$taskName' (runs at your sign-in; log: build\logs\autostart.log). Remove: academy.cmd autostart off -Public"
        }
        'status' {
            Write-Info "== $project ($EnvFile)"
            & docker @compose ps --all --format 'table {{.Service}}\t{{.State}}\t{{.Status}}\t{{.Ports}}'

            Write-Info ""
            Write-Info "== Exposure"
            $rows = & docker ps --filter "label=com.docker.compose.project=$project" --format '{{.Names}}|{{.Ports}}'
            $exposed = @()
            foreach ($row in $rows) {
                $parts = $row -split '\|', 2
                foreach ($port in ($parts[1] -split ',\s*')) {
                    if ($port -match '->' -and $port -notmatch '^127\.0\.0\.1:') { $exposed += "$($parts[0]) $port" }
                }
            }
            if ($exposed.Count -eq 0) { Write-Ok 'No port is published beyond 127.0.0.1 (database, Redis and the app are internal).' }
            else { foreach ($p in $exposed) { Write-Bad "Published to the network: $p" } }

            Write-Info ""
            Write-Info "== Public API (Cloudflare Tunnel)"
            if ($Quick) {
                $url = Get-QuickTunnelUrl
                if ($url) {
                    $status = Test-Health "$url/healthz"
                    if ($status -eq 200) { Write-Ok "$url/healthz -> 200 (quick tunnel)" } else { Write-Bad "$url/healthz -> $status" }
                } else { Write-Warn 'Quick tunnel URL not found in the logs yet.' }
            } elseif ($tunnelOn) {
                $tunnelLogs = & docker @compose logs --no-color --tail 300 cloudflared 2>$null
                $registered = @($tunnelLogs | Select-String 'Registered tunnel connection').Count
                if ($registered -gt 0) { Write-Ok "cloudflared registered $registered connection(s) to Cloudflare" } else { Write-Warn 'cloudflared has no registered connection in its recent logs' }
                $apiHost = $envValues['API_PUBLIC_HOST']
                if ($apiHost) {
                    $status = Test-Health "https://$apiHost/healthz"
                    if ($status -eq 200) { Write-Ok "https://$apiHost/healthz -> 200" } else { Write-Bad "https://$apiHost/healthz -> $status" }
                } else { Write-Warn 'API_PUBLIC_HOST is not set in the env file' }
            } else {
                Write-Warn 'Tunnel off (no CLOUDFLARE_TUNNEL_TOKEN): the API is not reachable from the internet.'
            }

            Write-Info ""
            Write-Info "== Email"
            Write-Info "  $(Get-EmailMode)"

            Write-Info ""
            Write-Info "== Backups ($backupDir)"
            $statusFile = Join-Path (Join-Path $Root $backupDir) 'last-backup.txt'
            if (Test-Path $statusFile) {
                $last = @{}
                foreach ($line in Get-Content $statusFile) { $kv = $line -split '=', 2; if ($kv.Count -eq 2) { $last[$kv[0]] = $kv[1] } }
                $age = (Get-Date).ToUniversalTime() - [datetime]::Parse($last['time']).ToUniversalTime()
                $ageText = '{0:N1} h ago' -f $age.TotalHours
                if ($last['status'] -eq 'ok' -and $age.TotalHours -lt 26) { Write-Ok "$($last['file']) ($($last['size'])), $ageText, restore test $($last['restore_test']), copy $($last['copy'])" }
                elseif ($last['status'] -eq 'ok') { Write-Warn "Last verified backup is $ageText ($($last['file']))" }
                else { Write-Bad "Last backup FAILED $ageText - $($last['reason'])" }
            } else { Write-Warn 'No backup yet (the first one runs within the hour after start; or run: academy.cmd backup).' }

            if (-not $Quick -or $Public) {
                Write-Info ""
                Write-Info "== This PC"
                $store = Join-Path $env:APPDATA 'Docker\settings-store.json'
                $task = if ($Public) { Get-ScheduledTask -TaskName 'Pause public instance' -ErrorAction SilentlyContinue }
                if ($task -and $task.State -ne 'Disabled') {
                    $running = if ($task.State -eq 'Running') { ', running now' } else { '' }
                    Write-Ok "At sign-in the 'Pause public instance' task starts Docker Desktop, Postal and the tunnel watcher$running (log: build\logs\autostart.log)"
                } elseif (Test-Path $store) {
                    $autoStart = (Get-Content $store -Raw | ConvertFrom-Json).AutoStart
                    if ($autoStart) { Write-Ok 'Docker Desktop starts when you sign in' }
                    else { Write-Warn 'Docker Desktop does not start at sign-in: after a reboot nothing runs until it is opened' }
                }
            }
        }
        'backup' {
            exit (Invoke-Docker ($compose + @('exec', '-T', 'backup', 'sh', '/usr/local/bin/backup.sh')))
        }
        'backups' {
            Get-ChildItem (Join-Path $Root $backupDir) -Filter 'academy-*' -File -ErrorAction SilentlyContinue |
                Sort-Object LastWriteTime -Descending |
                Format-Table Name, @{ n = 'Size (KB)'; e = { [math]::Round($_.Length / 1KB) } }, LastWriteTime -AutoSize
        }
        'restore' {
            if ($Rest.Count -lt 1) { Write-Bad 'usage: academy.cmd restore academy-YYYYMMDD-HHMMSS.dump -Yes'; exit 2 }
            $file = Split-Path $Rest[0] -Leaf
            if (-not (Test-Path (Join-Path (Join-Path $Root $backupDir) $file))) { Write-Bad "$file is not in $backupDir"; exit 2 }
            if (-not $Yes) {
                Write-Warn "This replaces the $instance database with $file (a safety backup is taken first). Re-run with -Yes."
                exit 2
            }
            Invoke-Docker ($compose + @('stop', 'api', 'web', 'worker', 'beat')) | Out-Null
            $code = Invoke-Docker ($compose + @('exec', '-T', 'backup', 'sh', '/usr/local/bin/restore.sh', "/backups/$file", '--yes'))
            Invoke-Docker ($compose + @('up', '-d')) | Out-Null
            if ($code -ne 0) { Write-Bad "Restore failed ($code); the app was started again on the unchanged database." }
            exit $code
        }
        'admin' {
            & docker @compose exec web python manage.py createsuperuser
            if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
            $email = Read-Host 'Email of the account you just created (gets the system_admin role)'
            if ($email) { exit (Invoke-Docker ($compose + @('exec', '-T', 'web', 'python', 'manage.py', 'assign_role', $email, 'system_admin'))) }
        }
        'check' {
            Write-Info '== API (internet-facing)'
            $a = Invoke-Docker ($compose + @('exec', '-T', 'api', 'python', 'manage.py', 'check', '--deploy', '--fail-level', 'WARNING'))
            Write-Info '== Admin (this PC only)'
            $w = Invoke-Docker ($compose + @('exec', '-T', 'web', 'python', 'manage.py', 'check', '--deploy', '--fail-level', 'WARNING'))
            if ($a -ne 0 -or $w -ne 0) { exit 1 }
        }
    }
} finally {
    Pop-Location
}

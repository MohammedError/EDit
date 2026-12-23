<#
  Pause - self-hosted Postal mail server (Postal 3.5.0) on this PC.

  Usage (from the repository root):
    deploy\postal\postal.cmd init        create the network, secrets and config; initialise Postal's database
    deploy\postal\postal.cmd provision   create the organisation, mail server, sending domain, SMTP credential and
                                         webhook; write deploy\postal\config\app.env for the Django stack
    deploy\postal\postal.cmd up          start Postal
    deploy\postal\postal.cmd status      container health and the relay mode
    deploy\postal\postal.cmd logs        follow Postal's logs
    deploy\postal\postal.cmd stop        stop Postal (data is kept; volumes are never removed by this script)
    deploy\postal\postal.cmd dkim        print the DNS records a real sending domain would need

  Delivery mode
    By default Postal relays every message to the local test mailbox (Mailpit): nothing leaves this PC, and the
    Django email log labels such messages "test mailbox". Real delivery to Gmail/Outlook needs a domain you control
    (SPF, DKIM, DMARC, return path) and a sending IP with matching reverse DNS (PTR). See docs/email.md.
#>
param(
  [Parameter(Position = 0)] [string] $Command = "status",
  [string] $MailDomain = "pause.test"
)
# Native commands report failure through $LASTEXITCODE, checked after each call (PowerShell 5.1 would otherwise
# turn harmless progress output on stderr into terminating errors).
$ErrorActionPreference = "Continue"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Config = Join-Path $Here "config"
$Compose = Join-Path $Here "docker-compose.yml"
$Image = "ghcr.io/postalserver/postal:3.5.0"

function Invoke-Postal { param([string[]] $Arguments) & docker compose -f $Compose @Arguments; if ($LASTEXITCODE -ne 0) { throw "docker compose $($Arguments -join ' ') failed" } }
function Write-Utf8NoBom { param([string] $Path, [string] $Text) [System.IO.File]::WriteAllText($Path, $Text, (New-Object System.Text.UTF8Encoding($false))) }
function New-Secret { param([string] $Ruby) $out = & docker run --rm --entrypoint ruby $Image -ropenssl -rsecurerandom -e $Ruby; if ($LASTEXITCODE -ne 0) { throw "could not generate a secret" }; return ($out -join "`n") }

function Initialize-Postal {
  $existing = & docker network ls --filter "name=^pause-mail$" --format "{{.Name}}"
  if (-not $existing) { & docker network create pause-mail | Out-Null; Write-Host "Created the private network pause-mail" }
  New-Item -ItemType Directory -Force $Config | Out-Null
  & docker pull $Image | Out-Host
  $envFile = Join-Path $Here ".env"
  if (-not (Test-Path $envFile)) {
    $dbPassword = New-Secret "puts SecureRandom.alphanumeric(40)"
    Write-Utf8NoBom $envFile "POSTAL_DB_PASSWORD=$dbPassword`n"
    Write-Host "Wrote deploy\postal\.env (database password; git-ignored)"
  }
  $dbPassword = ((Get-Content $envFile | Where-Object { $_ -like "POSTAL_DB_PASSWORD=*" }) -replace "^POSTAL_DB_PASSWORD=", "").Trim()
  $keyFile = Join-Path $Config "signing.key"
  if (-not (Test-Path $keyFile)) {
    Write-Utf8NoBom $keyFile ((New-Secret "puts OpenSSL::PKey::RSA.new(2048).to_pem") + "`n")
    Write-Host "Generated the signing key (DKIM and webhook signatures)"
  }
  $yml = Join-Path $Config "postal.yml"
  if (-not (Test-Path $yml)) {
    $secret = New-Secret "puts SecureRandom.hex(64)"
    $text = (Get-Content (Join-Path $Here "postal.yml.template") -Raw).Replace("__DB_PASSWORD__", $dbPassword).Replace("__SECRET_KEY__", $secret).Replace("__MAIL_DOMAIN__", $MailDomain)
    Write-Utf8NoBom $yml $text
    Write-Host "Wrote deploy\postal\config\postal.yml (relay mode: local test mailbox)"
  }
  Invoke-Postal @("up", "-d", "mariadb")
  Invoke-Postal @("run", "--rm", "runner", "postal", "initialize")
  Invoke-Postal @("up", "-d", "postal-web", "postal-smtp", "postal-worker")
  Write-Host "Postal is initialised. Next: deploy\postal\postal.cmd provision"
}

function Invoke-Provision {
  $adminFile = Join-Path $Config "admin.txt"
  if (-not (Test-Path $adminFile)) {
    $pw = New-Secret "puts SecureRandom.alphanumeric(24)"
    Write-Utf8NoBom $adminFile "Postal web UI (this PC only): http://postal.localhost:5000`nEmail: admin@$MailDomain`nPassword: $pw`n"
  }
  $adminPassword = ((Get-Content $adminFile | Where-Object { $_ -like "Password: *" }) -replace "^Password: ", "").Trim()
  $ruby = @'
u = User.find_by(email_address: ENV["ADMIN_EMAIL"]) || User.create!(first_name: "Pause", last_name: "Admin", email_address: ENV["ADMIN_EMAIL"], password: ENV["ADMIN_PASSWORD"], admin: true, email_verified_at: Time.now)
org = Organization.find_by(permalink: "pause") || Organization.create!(name: "Pause", permalink: "pause", owner: u, time_zone: "UTC")
org.organization_users.create!(user: u, admin: true, all_servers: true) unless org.organization_users.where(user: u).exists?
srv = org.servers.find_by(permalink: "transactional") || org.servers.create!(name: "Transactional", permalink: "transactional", mode: "Live")
dom = org.domains.find_by(name: ENV["MAIL_DOMAIN"]) || org.domains.create!(name: ENV["MAIL_DOMAIN"], verification_method: "DNS")
dom.mark_as_verified unless dom.verified?
cred = srv.credentials.find_by(name: "django") || srv.credentials.create!(type: "SMTP", name: "django")
hook = srv.webhooks.find_by(name: "django") || srv.webhooks.create!(name: "django", url: ENV["WEBHOOK_URL"], all_events: true, enabled: true, sign: true)
pub = OpenSSL::PKey::RSA.new(File.read("/config/signing.key")).public_key.to_der
puts "PAUSE_CREDENTIAL=#{cred.key}"
puts "PAUSE_PUBLIC_KEY=#{[pub].pack('m0')}"
'@
  # Passed as a file: Windows PowerShell 5.1 strips double quotes from arguments given to native programs.
  Write-Utf8NoBom (Join-Path $Config "provision.rb") $ruby
  $out = & docker compose -f $Compose run --rm -T `
    -e "ADMIN_EMAIL=admin@$MailDomain" -e "ADMIN_PASSWORD=$adminPassword" -e "MAIL_DOMAIN=$MailDomain" `
    -e "WEBHOOK_URL=http://django-web:8000/webhooks/postal/" `
    runner bundle exec rails runner /config/provision.rb
  if ($LASTEXITCODE -ne 0) { throw "provisioning failed" }
  $credential = (($out | Where-Object { $_ -like "PAUSE_CREDENTIAL=*" }) -replace "^PAUSE_CREDENTIAL=", "").Trim()
  $publicKey = (($out | Where-Object { $_ -like "PAUSE_PUBLIC_KEY=*" }) -replace "^PAUSE_PUBLIC_KEY=", "").Trim()
  if (-not $credential -or -not $publicKey) { throw "provisioning did not return a credential and key" }
  $relaySandbox = if ((Get-Content (Join-Path $Config "postal.yml") -Raw) -match "smtp://mailpit") { "true" } else { "false" }
  $lines = @(
    "# Written by deploy\postal\postal.cmd provision. Git-ignored: holds the SMTP credential.",
    "EMAIL_TEST_MODE=false",
    "EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend",
    "EMAIL_HOST=postal-smtp",
    "EMAIL_PORT=25",
    "EMAIL_HOST_USER=pause",
    "EMAIL_HOST_PASSWORD=$credential",
    "EMAIL_USE_TLS=false",
    "DEFAULT_FROM_EMAIL=Pause <no-reply@$MailDomain>",
    "POSTAL_WEBHOOK_PUBLIC_KEY=$publicKey",
    "POSTAL_RELAY_IS_SANDBOX=$relaySandbox",
    "DJANGO_EXTRA_ALLOWED_HOSTS=django-web"
  )
  if ($relaySandbox -eq "true") { $lines += "# Everything is relayed to the local test mailbox, so no address outside this PC can be reached."; $lines += "EMAIL_ALLOW_ALL_RECIPIENTS=true" }
  Write-Utf8NoBom (Join-Path $Config "app.env") (($lines -join "`n") + "`n")
  Write-Host "Provisioned Postal and wrote deploy\postal\config\app.env (relay to test mailbox: $relaySandbox)."
  Write-Host "Admin UI (this PC only): see deploy\postal\config\admin.txt"
}

switch ($Command) {
  "init" { Initialize-Postal }
  "provision" { Invoke-Provision }
  "up" { Invoke-Postal @("up", "-d", "postal-web", "postal-smtp", "postal-worker") }
  "status" {
    Invoke-Postal @("ps")
    $yml = Join-Path $Config "postal.yml"
    if (Test-Path $yml) {
      if ((Get-Content $yml -Raw) -match "smtp://mailpit") { Write-Host "Relay mode: local test mailbox (nothing leaves this PC)" } else { Write-Host "Relay mode: direct delivery (MX lookup)" }
    } else { Write-Host "Not initialised: run deploy\postal\postal.cmd init" }
  }
  "logs" { & docker compose -f $Compose logs -f --tail 100 }
  "stop" { Invoke-Postal @("stop") }
  "dkim" { Invoke-Postal @("run", "--rm", "runner", "postal", "default-dkim-record") }
  default { Write-Host "Unknown command '$Command'. See the header of deploy\postal\postal.ps1."; exit 2 }
}

# Before evesarts.com's nameservers move from GoDaddy to Cloudflare: ask both for every record the company depends on
# and compare the answers. Read-only (DNS questions only); it changes nothing anywhere.
#
#   powershell -ExecutionPolicy Bypass -File deploy\academy\check-dns-move.ps1 -Cloudflare <name>.ns.cloudflare.com
#
# Cloudflare shows its two nameservers when the domain is added. Run this after importing GoDaddy's zone file into
# Cloudflare and before changing anything at GoDaddy. Every line must say MATCH. After the switch, run it again with
# -After to check the public answers, and that academy.evesarts.com is served by the tunnel.
param(
    [Parameter(Mandatory = $true)][string]$Cloudflare,
    [string]$GoDaddy = "ns33.domaincontrol.com",
    [switch]$After
)
$ErrorActionPreference = "Stop"

# Every record found in the zone on 2026-12-22 (company email, its senders, the two Railway sites and their checks).
$records = @(
    @("evesarts.com", "MX"), @("evesarts.com", "TXT"),
    @("www.evesarts.com", "CNAME"), @("erp.evesarts.com", "CNAME"),
    @("_dmarc.evesarts.com", "TXT"), @("google._domainkey.evesarts.com", "TXT"),
    @("brevo1._domainkey.evesarts.com", "CNAME"), @("brevo2._domainkey.evesarts.com", "CNAME"),
    @("_railway-verify.www.evesarts.com", "TXT"), @("_railway-verify.erp.evesarts.com", "TXT")
)

function Get-Answer([string]$name, [string]$type, [string]$server) {
    try {
        $found = Resolve-DnsName -Name $name -Type $type -Server $server -DnsOnly -ErrorAction Stop | Where-Object { $_.Section -eq "Answer" -and $_.Type -eq $type }
    } catch { return @() }
    @($found | ForEach-Object {
        if ($_.NameExchange) { "$($_.Preference) $($_.NameExchange)".ToLower() }
        elseif ($_.NameHost) { $_.NameHost.ToLower().TrimEnd(".") }
        elseif ($_.Strings) { $_.Strings -join "" }
        else { "$_" }
    } | Sort-Object -Unique)
}

$bad = 0
foreach ($r in $records) {
    $name, $type = $r
    $reference = Get-Answer $name $type $GoDaddy
    $candidate = Get-Answer $name $type $(if ($After) { "1.1.1.1" } else { $Cloudflare })
    $state = if (-not $reference.Count) { "NOT AT GODADDY" } elseif (-not $candidate.Count) { "MISSING" }
             elseif (-not (Compare-Object $reference $candidate)) { "MATCH" } else { "DIFFERENT" }
    if ($state -ne "MATCH") { $bad++ }
    "{0,-14} {1,-34} {2,-5} {3} answer(s)" -f $state, $name, $type, $reference.Count
}
if ($After) {
    $ns = Get-Answer "evesarts.com" "NS" "1.1.1.1"
    "{0,-14} {1,-34} NS    {2}" -f $(if ($ns -match "cloudflare") { "MOVED" } else { "NOT YET" }), "evesarts.com", ($ns -join " ")
    try { $code = (Invoke-WebRequest -UseBasicParsing -TimeoutSec 20 -Uri "https://academy.evesarts.com/healthz").StatusCode } catch { $code = "no answer" }
    "{0,-14} {1,-34} HTTPS {2}" -f $(if ($code -eq 200) { "SERVED" } else { "NOT YET" }), "academy.evesarts.com", $code
}
if ($bad) { Write-Output "$bad record(s) need attention: do not change the nameservers yet."; exit 1 }
Write-Output "Every record matches."

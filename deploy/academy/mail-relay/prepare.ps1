# Writes build/mail-relay/Code.gs: the relay script with the shared key filled in, for pasting into the Apps Script
# editor once. The key is generated here the first time and kept in .env.academy as RELAY_KEY. Prints no secret.
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..\..')
$envFile = Join-Path $root '.env.academy'
$lines = Get-Content $envFile
$key = ($lines | Where-Object { $_ -match '^RELAY_KEY=' }) -replace '^RELAY_KEY=', ''
if (-not $key) {
    $bytes = New-Object byte[] 32
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $key = ([Convert]::ToBase64String($bytes)).TrimEnd('=').Replace('+', '-').Replace('/', '_')
    Add-Content -Path $envFile -Value "RELAY_KEY=$key" -Encoding ascii
}
$source = Get-Content (Join-Path $PSScriptRoot 'Code.gs') -Raw
$out = Join-Path $root 'build\mail-relay'
New-Item -ItemType Directory -Force $out | Out-Null
$source.Replace("var RELAY_KEY_IN_CODE = '';", "var RELAY_KEY_IN_CODE = '$key';") | Set-Content (Join-Path $out 'Code.gs') -Encoding utf8
Write-Output "Prepared build\mail-relay\Code.gs (key length $($key.Length))"

# The preview became the academy's own environment on 2026-12-21: deploy\academy\academy.ps1.
# This name still works and passes its command on ("up", "status", "down"), so old notes and habits keep working.
param([ValidateSet("up", "status", "down")][string]$Action = "status", [switch]$SkipBuild)
$target = Join-Path (Split-Path $PSScriptRoot -Parent) "academy\academy.ps1"
if ($SkipBuild) { & $target $Action -SkipBuild } else { & $target $Action }
exit $LASTEXITCODE

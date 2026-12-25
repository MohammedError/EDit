"""Safety rules of the operations script (deploy/academy/academy.ps1) that a later edit must not undo.

The watcher runs unattended at every Windows sign-in, beside the live academy. Investigation on 25 December 2026 found
that it could run migrations, recreate services with a freshly built image, restart services during a restore, rewrite
the secrets file and publish a commit whenever a check missed. These tests read the script itself (PowerShell has no
test runner here) and fail if any of that comes back."""

import re
from pathlib import Path

import pytest

SCRIPT = (Path(__file__).resolve().parent.parent / "deploy" / "academy" / "academy.ps1").read_text(encoding="utf-8")


def function(name):
    found = re.search(rf"^function {name}\b.*?(?=^function |^# The tunnel mode follows)", SCRIPT, re.S | re.M)
    assert found, name
    return found.group(0)


def command(name):
    found = re.search(rf'^    "{name}" \{{.*?^    \}}', SCRIPT, re.S | re.M)
    assert found, name
    return found.group(0)


def test_the_watcher_starts_only_what_is_missing_and_never_migrates_or_recreates():
    watch = function("Watch-Academy")
    ups = re.findall(r"& docker @compose up [^\n]*", watch)
    assert ups == ["& docker @compose up -d --no-build --no-deps --no-recreate @missing 2>&1 | Out-Null"]
    assert "Invoke-Compose" not in watch and "--wait" not in watch
    assert not re.search(r"@compose (run|build|restart|exec|stop|down|create)\b", watch)
    assert not re.search(r"\bmigrate\b", watch)


def test_the_watcher_never_rewrites_settings_or_restarts_services_to_move_links():
    watch = function("Watch-Academy")
    assert "Set-Address" not in watch and "Write-Env" not in watch
    site = function("Set-SiteFile")
    assert "WriteAllText($siteFile" in site and "docker" not in site and "Write-Env" not in site


def test_the_watcher_stands_aside_during_a_release_a_restore_or_a_pause():
    assert "(Test-Path $pausedFile) -or (Test-Path $lockFile)" in function("Test-Held")
    watch = function("Watch-Academy")
    assert watch.index("Test-Held") < watch.index("Start-Engine") < watch.index("& docker @compose up")
    assert "$acting = $false" in watch
    # every action that changes something is behind $acting
    for action in ("Set-SiteFile $stable", "Set-SiteFile $next", "Publish-Entry $candidates"):
        assert watch.rindex("if ($acting)", 0, watch.index(action)) > watch.index("$candidates = Get-Addresses")


@pytest.mark.parametrize("name", ["deploy", "restore"])
def test_releases_and_restores_hold_the_lock_until_they_end(name):
    body = command(name)
    assert body.index("Set-Lock") < body.index("try {")
    assert re.search(r"finally \{ Remove-Item \$lockFile", body)


def test_a_release_backs_up_tags_plans_and_migrates_before_anything_goes_live():
    body = command("deploy")
    steps = ["Save-Backup", 'docker tag "$running" "academy-app:$Target"', "build migrate",
             "manage.py migrate --plan", "Invoke-Compose run --rm --no-deps migrate\n", "up -d --no-deps --wait web worker"]
    positions = [body.index(step) for step in steps]
    assert positions == sorted(positions)
    assert "2>&1" not in body  # in Windows PowerShell 5.1 redirecting docker's progress lines would stop the release


def test_the_entry_page_follows_addresses_not_momentary_health():
    watch = function("Watch-Academy")
    assert "Publish-Entry $candidates" in watch and "Publish-Entry $healthy" not in watch
    assert "Test-Site" not in function("Get-Addresses")


def test_a_dry_run_changes_nothing():
    assert re.search(r"if \(\$DryRun\) \{ Write-WatchLog \"would start Docker Desktop\"; return \$false \}", function("Start-Engine"))
    assert function("Start-Engine").index("$DryRun") < function("Start-Engine").index("Start-Process")
    for name, effect in (("Set-SiteFile", "WriteAllText"), ("Publish-Entry", "publish_entry.py"),
                         ("Write-Availability", "Add-Content"), ("Write-WatchLog", "Add-Content")):
        body = function(name)
        assert body.index("if ($DryRun)") < body.index(effect), name  # it returns before the first change
    watch = function("Watch-Academy")
    assert watch.index('if ($DryRun) { Write-WatchLog "would start:') < watch.index("& docker @compose up")


def test_monitoring_is_read_only():
    assert '"monitor" { $ErrorActionPreference = "Continue"; Watch-Academy -MonitorOnly }' in SCRIPT
    watch = function("Watch-Academy")
    assert "$acting = -not $MonitorOnly" in watch


# ---- Docker's progress lines (the release of 25 December 2026 stopped on one) ----------------------------------------

OLD_INVOKE_COMPOSE = ('function Invoke-Compose { & docker @compose @args; '
                      'if ($LASTEXITCODE) { throw "docker compose $($args -join \' \') failed" } }')


def _powershell():
    import shutil
    return shutil.which("powershell.exe") or shutil.which("powershell")


def _run_compose(tmp_path, definitions, exit_code):
    """Run Invoke-Compose as the deploy does, with the script's output redirected and "Stop" in force, against a fake
    docker that writes a progress line to stderr like `docker compose build` does."""
    import subprocess
    (tmp_path / "docker.cmd").write_text(f"@echo off\r\necho  Image academy-app:current Building 1>&2\r\necho ran %*\r\nexit /b {exit_code}\r\n")
    harness = tmp_path / "harness.ps1"
    harness.write_text('$ErrorActionPreference = "Stop"\n$compose = @("compose", "-f", "x.yml")\n' + definitions +
                       '\n& { Invoke-Compose build migrate; "after the build" } 2>&1 | ForEach-Object { "$_" }\n', encoding="utf-8")
    env = {**__import__("os").environ, "PATH": f"{tmp_path};" + __import__("os").environ["PATH"]}
    return subprocess.run([_powershell(), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(harness)],
                          capture_output=True, text=True, env=env, timeout=60)


@pytest.mark.skipif(not _powershell(), reason="Windows PowerShell is not available here")
def test_a_progress_line_on_stderr_no_longer_stops_a_release(tmp_path):
    definitions = function("Invoke-Native") + "\n" + function("Invoke-Compose")
    done = _run_compose(tmp_path, definitions, 0)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "ran compose -f x.yml build migrate" in done.stdout and "after the build" in done.stdout
    failed = _run_compose(tmp_path, definitions, 3)  # a real failure is still a failure
    assert failed.returncode != 0 and "docker compose build migrate failed" in failed.stdout + failed.stderr
    old = _run_compose(tmp_path, OLD_INVOKE_COMPOSE, 0)  # the definition that stopped the release
    assert old.returncode != 0 and "after the build" not in old.stdout


def test_a_release_tags_the_image_web_runs_and_never_moves_an_existing_tag():
    body = command("deploy")
    assert 'docker inspect -f "{{.Image}}" academy-web-1' in body
    assert 'docker tag "$running" "academy-app:$Target"' in body and "docker tag academy-app:current" not in body
    assert "already names another image" in body
    assert body.index("already names another image") < body.index("Set-Lock")  # refused before anything is done


def test_the_watcher_never_races_a_release_that_begins_during_its_round():
    """25 December 2026: a round that began just before a release saw web briefly absent while it was recreated (docker
    answered slowly during the build) and started it. Now a service is started only when it was missing a round ago too,
    and the lock is looked at again right before anything is done."""
    watch = function("Watch-Academy")
    up = watch.index("& docker @compose up")
    assert "$missing = @($missingNow | Where-Object { $script:wasMissing -contains $_ })" in watch
    recheck = watch.rindex("(Test-Held)", 0, up)
    assert watch.index("ps --status running") < recheck < up  # after docker has answered, just before starting
    assert watch.index("if ($acting -and (Test-Held)) { $acting = $false }") < watch.index("Set-SiteFile $stable")

@echo off
rem Runs academy.ps1 without changing the PC's PowerShell execution policy. See academy.ps1 for the commands.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0academy.ps1" %*
exit /b %ERRORLEVEL%

@echo off
rem Pause - Postal mail server helper. See deploy\postal\postal.ps1 for the commands.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0postal.ps1" %*

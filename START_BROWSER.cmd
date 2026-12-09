@echo off
cd /d "%~dp0"
powershell -NoProfile -Command "Get-Content -LiteralPath ./browser.ps1 -Raw | Invoke-Expression"
pause

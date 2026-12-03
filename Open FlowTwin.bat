@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1" -OpenBrowser
if not errorlevel 1 exit /b 0
echo FlowTwin could not start. Review the error above.
pause
exit /b 1


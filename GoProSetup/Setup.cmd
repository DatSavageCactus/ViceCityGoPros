@echo off
rem ViceCityGoPros setup for Windows: double-click it.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1" %*
echo.
pause

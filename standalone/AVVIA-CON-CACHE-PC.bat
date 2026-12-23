@echo off
cd /d "%~dp0"
"%~dp0Shared\python\python.exe" "%~dp0avvia.py" --cache
if errorlevel 1 pause

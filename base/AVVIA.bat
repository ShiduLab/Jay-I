@echo off
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (echo Installare Python 3.10+ sul PC ospitante. & pause & exit /b 1)
python "%~dp0avvia.py"
if errorlevel 1 pause

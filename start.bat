@echo off
setlocal
set PYTHONUTF8=1
cd /d "%~dp0"
if not exist dist\vs\loader.js goto setup
if not exist .venv\Scripts\python.exe goto setup
.venv\Scripts\python.exe launch.py
if errorlevel 1 pause
exit /b
:setup
echo Please run setup.bat first.
pause

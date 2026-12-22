@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
call scripts\python.bat
if errorlevel 1 goto failed
.venv\Scripts\python.exe launch.py --prepare
if not errorlevel 1 exit /b 0
:failed
echo GraphJudge could not start. See README.md for help.
pause
exit /b 1

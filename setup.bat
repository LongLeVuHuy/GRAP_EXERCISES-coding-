@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
call scripts\python.bat
if errorlevel 1 goto failed
.venv\Scripts\python.exe scripts\prepare.py --rebuild
if errorlevel 1 goto failed
echo GraphJudge ready. Double click start.bat
exit /b 0
:failed
echo See README.md for help.
pause
exit /b 1

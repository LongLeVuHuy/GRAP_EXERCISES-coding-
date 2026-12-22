@echo off
setlocal
set PYTHONUTF8=1
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
call npm.cmd ci --no-audit || goto error
call npm.cmd run build || goto error
docker info >nul 2>&1 || docker desktop start
docker build -t graphjudge:2 runner || goto error
echo GraphJudge ready. Double click start.bat
exit /b 0
:error
echo Check Python 3.12, Node.js, Docker Desktop Linux engine and internet.
pause
exit /b 1

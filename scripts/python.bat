@echo off
setlocal
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info[:2] != (3,12))" >nul 2>&1
  if not errorlevel 1 exit /b 0
)
call :locate
if not errorlevel 1 exit /b 0
where winget.exe >nul 2>&1 || goto manual
choice /C YN /M "Install Python 3.12 with Windows Package Manager"
if errorlevel 2 goto manual
winget install --exact --id Python.Python.3.12 --source winget --scope user
call :locate
if not errorlevel 1 exit /b 0
:manual
echo Install Python 3.12 from https://www.python.org/downloads/windows/ then run start.bat again.
exit /b 1
:locate
py -3.12 -V >nul 2>&1
if not errorlevel 1 (
  py -3.12 -m venv .venv
  if not errorlevel 1 exit /b 0
)
for %%P in ("%LocalAppData%\Programs\Python\Python312\python.exe" "%ProgramFiles%\Python312\python.exe") do (
  if exist "%%~P" (
    "%%~P" -m venv .venv
    if not errorlevel 1 exit /b 0
  )
)
exit /b 1

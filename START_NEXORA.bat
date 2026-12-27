@echo off
setlocal
cd /d "%~dp0"

if not exist ".env" (
  echo ERROR: .env is missing.
  echo Copy .env.example to .env and fill in your local credentials first.
  pause
  exit /b 1
)

set "PYTHON_EXE="
if exist ".venv\Scripts\python.exe" (
  set "PYTHON_EXE=.venv\Scripts\python.exe"
) else (
  where python >nul 2>nul
  if not errorlevel 1 (
    set "PYTHON_EXE=python"
  )
)

if "%PYTHON_EXE%"=="" (
  echo ERROR: Python not found in virtual environment or system PATH.
  echo Please install Python and run: python -m pip install -r requirements.txt
  pause
  exit /b 1
)

start "NEXORA Flask Server" /D "%~dp0" cmd /k "%PYTHON_EXE% run.py"
start "NEXORA Celery Worker" /D "%~dp0" cmd /k "%PYTHON_EXE% celery_worker.py"
start "NEXORA Celery Beat" /D "%~dp0" cmd /k "%PYTHON_EXE% -m celery -A celery_worker.celery beat --loglevel=INFO"

echo NEXORA server, worker, and scheduler windows were opened using %PYTHON_EXE%.
echo Make sure PostgreSQL and Redis/Memurai are running before using Gmail monitoring or task reminders.
endlocal

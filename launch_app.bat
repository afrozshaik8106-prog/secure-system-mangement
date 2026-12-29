@echo off
cd /d "%~dp0"
set DATABASE_URL=
start "" /B python secure_management.py
timeout /t 2 /nobreak >nul
where chrome >nul 2>&1
if %errorlevel%==0 (
  start "" chrome --app=http://localhost:8000/portal
) else (
  start "" msedge --app=http://localhost:8000/portal
)

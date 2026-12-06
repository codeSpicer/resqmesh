@echo off
REM One-command demo seeding (Windows).
REM   seed.bat                  add ~12 sample reports
REM   seed.bat --clear          wipe existing reports, then add samples
REM   seed.bat --clear --no-add wipe only
REM
REM Finds Python for you (the server venv if present, else 'py' / 'python') and
REM auto-detects the running server. Requires the server to be running (run.bat).
setlocal
cd /d "%~dp0"

set PY=python
if exist backend\.venv\Scripts\python.exe set PY=backend\.venv\Scripts\python.exe

"%PY%" scripts\seed_demo.py %*

@echo off
REM ResQMesh server launcher (Windows).
REM Creates a venv, installs deps, starts the API on 0.0.0.0:8000,
REM and prints the LAN IP so phones on the same network can connect.
setlocal enabledelayedexpansion
cd /d "%~dp0backend"

if not defined RESQMESH_PORT set RESQMESH_PORT=8000

if not exist .venv (
  echo ^>^> Creating virtual environment ^(.venv^)...
  py -3 -m venv .venv
)
call .venv\Scripts\activate

echo ^>^> Installing dependencies...
pip install -q --upgrade pip
pip install -q -r requirements.txt

if not exist .env (
  copy .env.example .env >nul
  echo ^>^> Created backend\.env with the demo API key 'demo-key'.
)
set API_KEY=demo-key
for /f "tokens=1,* delims==" %%A in ('findstr /b "RESQMESH_API_KEY=" .env') do set API_KEY=%%B

REM Find the LAN IPv4 address (first non-loopback).
set LAN_IP=
for /f "tokens=2 delims=:" %%I in ('ipconfig ^| findstr /c:"IPv4 Address"') do (
  set LAN_IP=%%I
  goto :gotip
)
:gotip
set LAN_IP=%LAN_IP: =%
if "%LAN_IP%"=="" set LAN_IP=^<your-laptop-ip^>

echo.
echo ===================================================================
echo  ResQMesh server starting on 0.0.0.0:%RESQMESH_PORT%
echo -------------------------------------------------------------------
echo  Phone app:   Server URL = http://%LAN_IP%:%RESQMESH_PORT%
echo  Dashboard:   point VITE_API_URL at http://%LAN_IP%:%RESQMESH_PORT%
echo  API key:     %API_KEY%
echo  Health:      http://%LAN_IP%:%RESQMESH_PORT%/api/health
echo -------------------------------------------------------------------
echo  If phones cannot connect, allow inbound TCP %RESQMESH_PORT% in Windows
echo  Firewall:
echo    netsh advfirewall firewall add rule name="ResQMesh" dir=in action=allow protocol=TCP localport=%RESQMESH_PORT%
echo ===================================================================
echo.

uvicorn app.main:app --host 0.0.0.0 --port %RESQMESH_PORT%

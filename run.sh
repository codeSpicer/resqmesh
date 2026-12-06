#!/usr/bin/env bash
# ResQMesh server launcher (macOS / Linux).
# Creates a venv, installs deps, and starts the API on 0.0.0.0:8000,
# printing the LAN IP so phones on the same network can connect.
set -euo pipefail

cd "$(dirname "$0")/backend"

PORT="${RESQMESH_PORT:-8000}"
PY="${PYTHON:-python3}"

if [ ! -d .venv ]; then
  echo ">> Creating virtual environment (.venv)..."
  "$PY" -m venv .venv
fi
# shellcheck disable=SC1091
. .venv/bin/activate

echo ">> Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo ">> Created backend/.env with the demo API key 'demo-key'."
fi
API_KEY="$(grep -E '^RESQMESH_API_KEY=' .env | cut -d= -f2- || echo demo-key)"

# Determine the primary LAN IP (works on macOS and Linux).
LAN_IP="$(ipconfig getifaddr en0 2>/dev/null || true)"
if [ -z "$LAN_IP" ]; then
  LAN_IP="$(hostname -I 2>/dev/null | awk '{print $1}')"
fi
if [ -z "$LAN_IP" ]; then
  LAN_IP="$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{print $7; exit}')"
fi
[ -z "$LAN_IP" ] && LAN_IP="<your-laptop-ip>"

echo ""
echo "==================================================================="
echo " ResQMesh server starting on 0.0.0.0:${PORT}"
echo "-------------------------------------------------------------------"
echo " Dashboard:   http://${LAN_IP}:${PORT}   (open from any device, or run the dashboard)"
echo " Phone app:   Server URL = http://${LAN_IP}:${PORT}"
echo " API key:     ${API_KEY}"
echo " Health:      http://${LAN_IP}:${PORT}/api/health"
echo "-------------------------------------------------------------------"
echo " If phones cannot connect, allow inbound TCP ${PORT} in your firewall:"
echo "   macOS:  System Settings > Network > Firewall > Options"
echo "   Linux:  sudo ufw allow ${PORT}/tcp"
echo "==================================================================="
echo ""

exec uvicorn app.main:app --host 0.0.0.0 --port "$PORT"

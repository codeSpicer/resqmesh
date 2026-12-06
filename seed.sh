#!/usr/bin/env bash
# One-command demo seeding (macOS / Linux).
#   ./seed.sh                  add ~12 sample reports
#   ./seed.sh --clear          wipe existing reports, then add samples
#   ./seed.sh --clear --no-add wipe only
#   ./seed.sh --url http://192.168.1.5:8000 --key demo-key
#
# Finds Python for you (the server venv if present, else system python3) and
# auto-detects the running server. Requires the server to be running (./run.sh).
set -euo pipefail
cd "$(dirname "$0")"

PY="python3"
if [ -x backend/.venv/bin/python ]; then
  PY="backend/.venv/bin/python"
fi

exec "$PY" scripts/seed_demo.py "$@"

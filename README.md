# ResQMesh — gateway demo

An academic prototype for **emergency report intake with transparent triage**.
Phones send a text report over HTTP to a laptop server, which assigns a priority
and pushes it live to a responder dashboard.

**Honest scope:** this is a **single-hop gateway demo**, not a Bluetooth mesh.
There is **no BLE, no peer-to-peer, and no real multi-hop relaying**. The only
"multi-hop" content is `simulation/mesh_sim.py`, which is clearly labelled
SIMULATION and does not relay anything. See [What's real](#whats-real-vs-simulated).

```
Phone (Flutter)  ──HTTP──▶  Laptop: FastAPI + SQLite  ──WebSocket──▶  Dashboard (React)
  compose / queue            triage + store             live feed
```

## What's real vs simulated

| Capability | Status |
|---|---|
| Phone → server messaging over HTTP | **Real** |
| Server keyword triage (CRITICAL/URGENT/ROUTINE) | **Real** (rule-based, advisory) |
| SQLite persistence, dedupe on message UUID | **Real** |
| Live dashboard over WebSocket (+ polling fallback) | **Real** |
| Offline queue on the phone, auto-retry | **Real** |
| Multi-hop route drawing for real messages | **Not present** (route is always `[sender, GATEWAY]`, 1 hop) |
| Bluetooth / BLE / Nearby | **Not implemented** |
| True multi-hop relaying between phones | **Not implemented** |
| `simulation/mesh_sim.py` | **Simulated** (conceptual graph demo) |

See `docs/architecture.md` for the current design and `docs/ble_protocol.md` for
the *future* BLE relay protocol.

## Prerequisites

- **Python 3.12+** (verified on 3.15)
- **Node.js 20+** and npm (for the dashboard)
- **Flutter (stable)** + Android SDK for the phone app (Android; iOS needs macOS/Xcode)

## Quick start

### 1. Start the server (one command)

```bash
# macOS / Linux
./run.sh

# Windows
run.bat
```

This creates `backend/.venv`, installs dependencies, and starts the API on
`0.0.0.0:8000`. It prints your **LAN IP**, the exact **server URL** for the phone,
the **API key**, and a **firewall note**. Example output:

```
 Phone app:   Server URL = http://192.168.1.5:8000
 API key:     demo-key
```

Leave this running. Health check: open `http://<LAN-IP>:8000/api/health`.

### 2. Run the dashboard

```bash
cd dashboard
npm install
npm run dev
```

Open the printed URL (e.g. `http://localhost:5173`). From another device on the
same network, open `http://<LAN-IP>:5173`. The dashboard defaults to the server
on the same host (`:8000`); override with `dashboard/.env`:

```
VITE_API_URL=http://192.168.1.5:8000
VITE_API_KEY=demo-key
```

(Or build a static copy with `npm run build` and serve `dist/`.)

### 3. Run the phone app

```bash
cd mobile
bash setup_android.sh     # one-time: flutter create . + INTERNET + cleartext HTTP
flutter pub get
flutter run
```

In the app: **Settings →** enter the **Server URL** from step 1, keep the API key
`demo-key`, tap **Test connection**, then **Save**. Compose a message and Send.

> The phone and laptop must be on the same network (use a hotspot you control —
> see `DEMO_GUIDE.md`). Plain HTTP is used, so the Android app enables
> `usesCleartextTraffic`.

### 4. Populate the dashboard (optional)

```bash
python scripts/seed_demo.py                       # ~12 realistic incidents
python scripts/seed_demo.py --clear               # clear then add
python scripts/seed_demo.py --clear --no-add      # clear only
python scripts/seed_demo.py --url http://<LAN-IP>:8000 --key demo-key
```

## Configuration

Server reads `backend/.env` (copy of `backend/.env.example`):

| Variable | Default | Meaning |
|---|---|---|
| `RESQMESH_API_KEY` | `demo-key` | Shared key; phone + dashboard must match |
| `RESQMESH_DB` | `backend/resqmesh.db` | SQLite file path |
| `RESQMESH_CORS_ORIGINS` | `*` | Allowed dashboard origins (wildcard, no credentials) |
| `RESQMESH_HOST` / `RESQMESH_PORT` | `0.0.0.0` / `8000` | Bind settings used by run scripts |

Dashboard reads `dashboard/.env`: `VITE_API_URL`, `VITE_API_KEY`.

Phone settings are entered in-app (stored via `shared_preferences`).

## API

All REST endpoints require header `X-API-Key: <key>`. WebSocket uses `?api_key=<key>`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Liveness (no key required) |
| POST | `/api/messages/receive` | Submit a report (body: `message_id` UUID, `message`, `sender_id`, optional `simulated`) |
| GET | `/api/messages` | List incidents (newest first) |
| GET | `/api/messages/{id}` | Get one by display id or message UUID |
| DELETE | `/api/messages` | Clear all (used by seed script) |
| GET | `/api/analytics` | Counts by priority, received/classified/simulated |
| WS | `/ws/live?api_key=...` | Live `incident_received` events |

Example:

```bash
curl -X POST http://localhost:8000/api/messages/receive \
  -H 'Content-Type: application/json' -H 'X-API-Key: demo-key' \
  -d '{"message_id":"11111111-1111-1111-1111-111111111111","message":"Two people are trapped","sender_id":"PHONE-A"}'
```

## Tests and simulation

```bash
cd backend && . .venv/bin/activate && pip install -r requirements-dev.txt
cd .. && python -m pytest tests -q          # backend + classifier tests
python simulation/mesh_sim.py               # SIMULATION (no install needed)
python ai/triage.py                          # interactive classifier CLI
```

## Troubleshooting

- **Phone can't reach the server:** wrong IP (IP changed — re-check `run.sh`
  output), firewall blocking port 8000, or **Wi-Fi client isolation** on venue
  networks. Use a phone hotspot with the laptop joined, or the laptop's hotspot.
- **Dashboard shows "Server unreachable":** server not running, or `VITE_API_URL`
  points at the wrong host.
- **401 / "Wrong API key":** the phone or dashboard key doesn't match
  `RESQMESH_API_KEY`.
- **Android cleartext error:** re-run `mobile/setup_android.sh` (adds
  `usesCleartextTraffic`), then rebuild.
- **`pip install` fails on pydantic:** use Python 3.12+ (pins are tested there).
- **`npm run build` omits dev types:** ensure `npm install` runs with dev
  dependencies enabled (not `NODE_ENV=production`), or run `npm install --include=dev`.

## Limitations

Academic prototype. Not life-critical, not a replacement for emergency services.
No encryption, only a shared demo API key, no rate limiting. Triage is advisory
and may miss or mislabel reports — a human must verify. See `DEMO_GUIDE.md` for
the demo plan and talking points.

# ResQMesh — integrated academic prototype

A starter monorepo for emergency report intake, transparent urgency triage, priority-aware incident presentation, a responder dashboard, and a graph-based mesh simulation.

## What is implemented in this ZIP
- **FastAPI + SQLite backend**: receive/list/get incidents, analytics, WebSocket notification, server receipt timestamps.
- **Responder dashboard**: responsive blush/lilac UI, API-connected incident counts, current incident, route display, recent reports, refresh and WebSocket refresh.
- **Flutter mobile starter**: emergency report form and transparent on-device keyword triage; currently posts to backend over HTTP.
- **Offline baseline classifier**: transparent rules with CRITICAL / URGENT / ROUTINE labels and conservative confidence values.
- **NetworkX simulation**: deterministic multi-hop path and priority queue example.
- **Tests and docs**.

## Important implementation boundary
This is a runnable academic MVP scaffold, **not yet a complete real-world Bluetooth mesh app**. The Flutter BLE dependency is included, but BLE discovery, dual-role GATT relay, durable local store-and-forward, ACK/retry protocol, authenticated peer identity, encryption key lifecycle, Android/iOS permissions and background operation are not implemented or physically tested. The mobile starter's Send button sends over internet to the API. The example route is a supplied demo path, not measured radio telemetry. Do not present it as offline BLE delivery. iOS background BLE is restricted; physical iPhone builds require macOS/Xcode. The project is not a substitute for emergency services and is not life-critical software.

## Requirements
- Python 3.11+ (3.12 recommended)
- Node.js LTS + npm
- Flutter SDK + Android Studio/Android SDK for Android app
- Windows can run backend, dashboard, simulation and Android build. iOS build/signing requires macOS and Xcode.

## Run backend (Windows PowerShell)
```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
API docs: http://localhost:8000/docs

## Run dashboard (new terminal)
```powershell
cd dashboard
npm install
npm run dev
```
Open the Vite URL printed in the terminal. Default API URL is `http://localhost:8000`; override with `VITE_API_URL` in `.env` if needed.

## Run Flutter app (new terminal)
```powershell
cd mobile
flutter pub get
flutter run
```
Android emulator uses `10.0.2.2` to reach host localhost. For a physical Android phone, run with `--dart-define=RESQMESH_API=http://YOUR_LAPTOP_LAN_IP:8000` and ensure both devices share a network and Windows Firewall permits port 8000. This requires internet/LAN access; it is not the BLE relay path.

## Test and simulate
```powershell
cd backend
pip install -r requirements.txt
python -m pytest ../tests -q
cd ..
python simulation/mesh_sim.py
python ai/triage.py
```

## Send a test incident without the mobile app
```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/messages/receive -ContentType 'application/json' -Body '{"message":"Two people are trapped after flood water entered the building","sender_id":"PHONE-A","route":["PHONE-A","PHONE-B","GATEWAY"],"location":"Demo area"}'
```

## Architecture
`mobile` → (future BLE GATT relay / currently HTTP demo) → `backend` → SQLite → WebSocket + REST → `dashboard`.
`ai` contains transparent offline triage. `simulation` demonstrates graph forwarding independently from real radio communication.

## Next engineering milestones for true phone-to-phone relay
1. Specify a versioned BLE GATT protocol (message UUID, payload chunks, CRC/hash, TTL, hop count, visited-node bloom/list, priority, expiry, ACK).
2. Implement Android central + peripheral roles in native Kotlin; FlutterBluePlus alone does not provide the complete dual-role relay.
3. Implement iOS CoreBluetooth peripheral/central behavior in Swift and test foreground operation on physical iPhones.
4. Add SQLite local outbox/inbox, durable ACK/retry, duplicate suppression, TTL, fairness, and encrypted payload/key provisioning.
5. Verify real route hops from peer transfer receipts; only mark delivered after backend ACK.
6. Run multi-device field tests, battery tests, packet-loss tests, security review and false-negative triage evaluation.

# ResQMesh — Demo Guide

Audience: four presenters. Goal: within ~15 minutes show phones sending reports
over HTTP to a laptop server, live triage on a dashboard, and offline queueing —
**honestly**, with no claims of Bluetooth or real multi-hop.

---

## 0. Roles

| Person | Role | What they do |
|---|---|---|
| A | **Server operator** | Runs `./run.sh`, notes the LAN IP + URL, keeps the laptop stable |
| B | **Dashboard** | Runs the dashboard on the projector, narrates the live feed |
| C | **Phone 1 — reporter** | Sends CRITICAL / URGENT / ROUTINE messages on cue |
| D | **Phone 2 — offline** | Demonstrates the offline queue → reconnect moment |

Rotate who answers evaluator questions, but **A** owns "how it actually works"
(network/protocol) and **B** owns "what the screen shows".

---

## 1. Setup checklist (do this T-30 min)

- [ ] `./run.sh` starts and prints a LAN IP + `http://<IP>:8000` (note it on paper).
- [ ] `http://<IP>:8000/api/health` returns `{"status":"online",...}` from another device.
- [ ] Dashboard running (`npm run dev`) and reachable from another device.
- [ ] Both phones: app installed, **Settings** set to the server URL, **Test connection = Connected**.
- [ ] One message sent from each phone actually appears on the dashboard.
- [ ] Offline flow rehearsed once (Wi-Fi off → Send → Queued → Wi-Fi on → Delivered).
- [ ] `python scripts/seed_demo.py` run so the dashboard isn't empty at the start.
- [ ] Screen recording of a successful run saved as a fallback (see §5).

### Pre-demo test (copy/paste)

```bash
# 1. server up?
curl -s http://<IP>:8000/api/health
# 2. can you post as the phone would?
curl -s -X POST http://<IP>:8000/api/messages/receive \
  -H 'Content-Type: application/json' -H 'X-API-Key: demo-key' \
  -d '{"message_id":"abcdefab-1111-2222-3333-444455556666","message":"precheck trapped","sender_id":"PRECHECK"}'
# 3. does it show up?
curl -s -H 'X-API-Key: demo-key' http://<IP>:8000/api/messages | head -c 300
```

---

## 2. Network plan (critical)

- **Use a hotspot you control**, not venue/college Wi-Fi. Guest Wi-Fi often has
  **client isolation**, which silently blocks phone → laptop.
- Best setup: **phone hotspot** (e.g. Phone C's hotspot) with the laptop and the
  other phone joined to it. Alternative: **laptop hotspot**, phones join it.
- If the laptop's IP changes (reconnect/hotspot restart), **the phone Settings URL
  must be updated** — re-check `run.sh` output. Allow port 8000 in the firewall.
- Put phones in the same hotspot and confirm the dashboard loads on a phone
  browser as a quick sanity check before you rely on the app.

---

## 3. Demo flow (script)

> Keep seeded rows visible first; then send live ones so the audience sees both.

**Step 1 — Intro (B, 30s).** "This is a gateway demo. Phones send reports over
HTTP to this laptop; the server triages them and pushes them live to this
dashboard. It's deliberately simple and honest: no Bluetooth, no fake mesh."

**Step 2 — Existing feed (B, 30s).** Point at the seeded CRITICAL/URGENT/ROUTINE
rows, counts, and matched keywords. "Priority comes from transparent keyword
rules; every row shows *why* it was classified."

**Step 3 — Live CRITICAL (C, 30s).** Phone C sends:
> `Two people are trapped on the second floor, water rising fast.`

Expect: row appears **instantly** via WebSocket, **CRITICAL**, keyword `trapped`.
B: "That arrived over HTTP and the dashboard updated without a refresh."

**Step 4 — URGENT + ROUTINE (C, 30s).** Send:
> `Smoke filling the stairwell, we are evacuating now.` → **URGENT** (`smoke`)
Then:
> `Supply drop point is set up, water and blankets available.` → **ROUTINE**

**Step 5 — Negation (C, 30s).** Send:
> `there is no fire spreading, we are safe`

Expect: **ROUTINE**, no keywords. B: "The triage understands basic negation — it
doesn't panic at the word 'fire' when it's negated."

**Step 6 — OFFLINE moment (D, 60s — the highlight).**
1. Turn Phone D's **Wi-Fi off**.
2. Send: `A child is stuck on the roof and cannot get down.`
3. Show the row is **Queued** with an error line ("Cannot reach the server…").
4. Say: "The message is saved on the phone with its ID and will retry."
5. Turn **Wi-Fi back on** (stay in the app or switch back to it).
6. Within ~10 seconds the row flips to **Delivered**, and it appears on the
   dashboard. B: "No duplicate — the server dedupes on the message's UUID, so
   retries are safe."

**Step 7 — Prove no fake hops (A, 30s).** Open a row's detail / show that the
route is always `[sender, GATEWAY]`, 1 hop, and priority is server-assigned.
"Earlier prototypes invented routes; now the server controls provenance."

**Step 8 — Simulation, clearly labelled (A, 30s).** Run:
```bash
python simulation/mesh_sim.py --post --url http://<IP>:8000 --key demo-key
```
Rows appear with a **SIMULATED** badge. A: "This illustrates the *intended* mesh
design on a fixed graph. It is a single HTTP post to the gateway — not real
relaying. The real BLE design is in docs/ble_protocol.md, future work."

---

## 4. Honest talking points

- **What's real:** HTTP messaging, keyword triage, SQLite persistence, dedupe,
  live dashboard over WebSocket, real phone offline queue with auto-retry.
- **What's simulated:** `simulation/mesh_sim.py` (fixed-graph, labelled SIMULATED).
- **What's not built:** Bluetooth/BLE, peer discovery, true multi-hop relaying,
  encryption, production auth/rate limiting.
- **How it would extend to a real mesh:** phones store a signed envelope in a
  durable outbox and exchange it over BLE GATT when in range; a gateway with
  connectivity posts to `/api/messages/receive`; server receipt is the only
  delivery confirmation. Requires native Android + iOS radio work and field
  testing (see `docs/ble_protocol.md`).

---

## 5. Backup plan

If the phone app fails on stage, in this order:

1. **Dashboard + seed:** already populated — keep narrating the seeded rows.
2. **curl fallback** (A types this live):
   ```bash
   curl -X POST http://<IP>:8000/api/messages/receive \
     -H 'Content-Type: application/json' -H 'X-API-Key: demo-key' \
     -d "{\"message_id\":\"$(python3 -c 'import uuid;print(uuid.uuid4())')\",\"message\":\"Two people are trapped, demo\",\"sender_id\":\"DEMO-LAPTOP\"}"
   ```
   It appears on the dashboard exactly like a phone message.
3. **Simulation `--post`** to add more rows quickly.
4. **Pre-recorded screen capture** of the full flow (including offline→delivered)
   play it and narrate.

Have a pre-seeded DB ready (`python scripts/seed_demo.py` before going on stage).

---

## 6. Likely evaluator questions — honest answers

**"Where's the Bluetooth / multi-hop?"**
> Not implemented in this prototype. We built the honest gateway path
> (phone → HTTP → server → dashboard) and kept the mesh design documented as
> future work. The simulator shows the intended forwarding behavior, clearly
> labelled simulated. Real BLE relay needs native radio work and field testing.

**"How do phones find the server?"**
> You enter the server URL in Settings (printed by `run.sh`). There's no
> discovery protocol yet — that's part of the mesh future work.

**"Is the triage real ML?"**
> No, it's transparent rule-based keyword matching with negation handling. That
> keeps it explainable and offline-capable. It's advisory; a human verifies.

**"What if the network drops?"**
> The phone queues the message locally with its ID and retries; the server
> dedupes on that ID so retries never duplicate. We demo exactly that.

**"Is this secure / production ready?"**
> No. It's an academic prototype with a shared demo API key, no TLS, no rate
> limiting. We're explicit about that.

---

## 7. Command cheat sheet

```bash
# Server (prints LAN IP, URL, API key)
./run.sh                      # macOS/Linux
run.bat                       # Windows

# Dashboard
cd dashboard && npm install && npm run dev
cd dashboard && npm run build                    # static build

# Seed / clear
python scripts/seed_demo.py
python scripts/seed_demo.py --clear
python scripts/seed_demo.py --clear --no-add

# Phone app (one-time setup, then run)
cd mobile && bash setup_android.sh && flutter pub get && flutter run

# Simulation (clearly labelled)
python simulation/mesh_sim.py
python simulation/mesh_sim.py --post --url http://<IP>:8000 --key demo-key

# Health / quick post
curl -s http://<IP>:8000/api/health
curl -s -H 'X-API-Key: demo-key' http://<IP>:8000/api/messages

# Tests
cd backend && . .venv/bin/activate && pip install -r requirements-dev.txt
cd .. && python -m pytest tests -q
```

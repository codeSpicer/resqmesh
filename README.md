# ResQMesh

ResQMesh is a small emergency-reporting demo made of three parts that talk to
each other over your local network:

1. **A server** that runs on your laptop and receives reports.
2. **A dashboard** (a web page) that shows reports live, colour-coded by urgency.
3. **A phone app** you install on an Android phone to send reports.

A report goes: **phone → laptop server → dashboard**, live, in about a second.

> **Plain truth about scope:** this is a "gateway" demo. Phones talk to the
> laptop over normal Wi-Fi/HTTP. There is **no Bluetooth and no real multi-hop
> mesh** in this build. The one thing called "mesh simulation" is a clearly
> labelled illustration, not real relaying. See
> [What's real vs simulated](#whats-real-vs-simulated) if you need details.

```
  Phone app  ──HTTP over Wi-Fi──▶  Laptop server  ──live push──▶  Dashboard (browser)
  (send text)                     (sorts by urgency)             (you watch it arrive)
```

---

## What you'll end up with

- One **terminal window** running the server.
- One **browser tab** showing the dashboard.
- **One or two phones** sending messages that pop up on the dashboard.

You run the server and dashboard on the **same laptop**. The phone is separate.

---

## How it works (in plain English)

Think of it like a **shared inbox for emergencies**:

1. **A phone sends a report.** Someone types "Two people are trapped" and taps
   Send. The phone wraps it in a small JSON message and sends it over Wi-Fi to
   the laptop (an ordinary web request, the same kind a website uses).

2. **The laptop receives it.** The server reads the text and runs a simple
   **triage rule** — it looks for key words like "trapped", "unconscious",
   "smoke", "flood". If it finds them, it labels the report
   **CRITICAL**, **URGENT**, or **ROUTINE**, and records *which words* made it
   decide. It saves the report in a tiny database (SQLite) on the laptop.

3. **The dashboard updates instantly.** The server pushes the new report to the
   open dashboard over a live connection (a WebSocket), so it appears without
   refreshing — colour-coded by priority.

4. **If the phone loses Wi-Fi,** the report is **saved on the phone** and marked
   *Queued*. The phone keeps retrying; when the server is reachable again the
   message is delivered. Each report has a unique ID, so retrying never creates a
   duplicate.

That's the whole system. There's no Bluetooth and no phone-to-phone relay — it's
phone → laptop → dashboard.

### A quick note on the words you'll see

| Word | What it means here |
|---|---|
| **Terminal** | The black/white text window where you type commands. On macOS press `Cmd+Space`, type "Terminal", open it. On Windows use "PowerShell" or "Command Prompt". |
| **Command** | A line of text you type in the terminal and press **Enter**. Copy the grey boxes in this guide exactly. |
| **Server / API** | The program on your laptop that receives reports (port 8000). |
| **Dashboard** | The web page showing reports live (port 5173 in dev). |
| **API key** | A shared password-ish token (`demo-key`); the phone and dashboard must send it so the server accepts them. |
| **Seed** | Filling the dashboard with **sample** reports so it isn't empty for a demo. |
| **Triage** | Guessing how urgent a report is, from keywords. |
| **LAN IP** | Your laptop's address on the local Wi-Fi, e.g. `192.168.1.5`. |

---

## New to terminals? Read this first (1 minute)

- **Open a terminal:** macOS → `Cmd+Space`, type **Terminal**, Enter. Windows →
  open **PowerShell**. Linux → open **Terminal**.
- **A command is one line.** Copy the whole grey box (or line) and paste it, then
  press **Enter**. Do not paste the `#` comments — those are notes.
- **Some commands "hang" on purpose.** Starting the server or dashboard keeps
  running and *never returns to a prompt* — that's normal and correct. It is
  **not frozen.** Leave it alone; to stop it later press `Ctrl+C`.
- **You need several terminals open at once** (one per thing that must keep
  running). Don't close them until you're done.
- **"cd" means "go into a folder."** If a command says `No such file or
  directory`, you're probably in the wrong folder — run the `cd` command this
  guide shows first.

> **Where is this project on your computer?** This guide uses the folder
> `/Users/akshat/repos/resqmesh` in examples. **Yours may be different.** Find
> the folder you downloaded/cloned, open a terminal **in it**, and use that path
> wherever you see a `cd ...` line. Tip: many editors have a "Terminal → New
> Terminal" that already opens in the project folder.

---

## Before you start

You need three tools on the laptop. Check what you have:

```bash
python3 --version    # need 3.12 or newer
node --version       # need 20 or newer (npm comes with it)
flutter --version    # only needed for the phone app (Part 3)
```

If any command says "command not found", install it below. Two things to know:

- **The project's own dependencies are installed automatically.** `./run.sh`
  sets up and installs the Python packages for the server, and `npm install`
  installs the dashboard packages. You do **not** install those by hand.
- **The tools themselves** (Python, Node, Flutter) must be installed once. That's
  what this section covers.

### Install Python 3.12+

- **macOS:** `brew install python@3.12` (or download from https://python.org)
- **Windows:** install from https://python.org (tick **"Add Python to PATH"**)
- **Linux (Debian/Ubuntu):** `sudo apt install python3 python3-venv`

Check: `python3 --version`

### Install Node.js 20+ (with npm)

- **macOS:** `brew install node`
- **Windows / macOS / Linux:** download the LTS installer from https://nodejs.org

Check: `node --version` and `npm --version`

### Install Flutter + Android tooling (only for the phone app)

- Install the Flutter SDK: https://docs.flutter.dev/get-started/install
  (macOS: `brew install --cask flutter`)
- Install **Android Studio** (it bundles the Android SDK and an emulator).
- Run `flutter doctor` and fix anything it marks with a red ✗ (accept the
  Android licenses when it asks).

Check: `flutter --version` and `flutter doctor`

> **No Flutter? That's OK.** You can still run **Parts 1 and 2** (server +
> dashboard) and send test messages with `curl`. Only Part 3 (the phone app)
> needs Flutter.

### One-time project setup

After the tools are installed, from the project folder:

```bash
cd /Users/akshat/repos/resqmesh

# Server dependencies — installed automatically the first time you run:
./run.sh                # (run.bat on Windows)

# Dashboard dependencies — run once:
cd dashboard && npm install && cd ..

# Phone app dependencies — only if using Flutter:
cd mobile && bash setup_android.sh && flutter pub get && cd ..
```

After this, you start things with `./run.sh` (server) and
`cd dashboard && npm run dev` (dashboard) — see the parts below.

> **Tip:** you'll need **2 or 3 terminal windows**. In VS Code open several with
> `Cmd+\`` (Windows/Linux: `` Ctrl+` ``). Each part below uses its own window,
> and you leave each one running.

---

## Part 1 — Start the server  (terminal window #1)

Make sure you're in the project folder first (adjust the path to where **you**
put it):

```bash
cd /Users/akshat/repos/resqmesh
```

Then start the server:

```bash
./run.sh
```

On Windows use `run.bat` instead.

> **"Permission denied"?** Run this once, then try `./run.sh` again:
> ```bash
> chmod +x run.sh seed.sh
> ```

**The first time** it creates a Python environment and installs packages, which
takes a minute. Then it prints a box like this:

```
 ResQMesh server starting on 0.0.0.0:8000
-------------------------------------------------------------------
 Dashboard:   http://192.168.1.5:8000
 Phone app:   Server URL = http://192.168.1.5:8000
 API key:     demo-key
 Health:      http://192.168.1.5:8000/api/health
-------------------------------------------------------------------
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**Write down two things from that box — you'll type them into the phone later:**

- the **Server URL**, e.g. `http://192.168.1.5:8000`
- the **API key**, which is `demo-key` by default

Note: `192.168.1.5` is just an example. **Your** number will be different —
use whatever `run.sh` printed.

**⚠️ Leave this window running and don't close it.** The server only works while
it's open. It will look "stuck" — that's correct. (To stop it later: `Ctrl+C`.)

### "I opened that URL and got a 404 / blank page — is it broken?"

No. That address is the **API**, not a website. It has no homepage, so opening
it in a browser shows `404 Not Found`. That is normal and expected. The server
is working — you can prove it with the health check:

```bash
curl http://localhost:8000/api/health
```

You should get back:

```json
{"status":"online","service":"ResQMesh API","mode":"gateway-demo","version":"2.0.0"}
```

The **dashboard** (the thing with buttons and colours) is Part 2.

---

## Part 2 — Open the dashboard  (terminal window #2)

In a **new terminal window**:

```bash
cd /Users/akshat/repos/resqmesh/dashboard
npm install     # first time only
npm run dev
```

It prints a local address like:

```
  ➜  Local:   http://localhost:5173/
```

Open that in your browser. You'll see the responder dashboard.

**You should see:** a pink/purple dashboard with counters (All / Critical /
Urgent / Routine), a green "Live (WebSocket)" pill, and an empty "Live incident
feed".

### Prove it works before touching a phone

The easiest way is the one-command seeder (no typing long JSON). In a **third
terminal window**:

```bash
cd /Users/akshat/repos/resqmesh
./seed.sh
```

On Windows use `seed.bat`. It finds the running server automatically and adds 12
sample reports. Within a second the dashboard fills with colour-coded rows — that
proves the server + dashboard are talking.

**What "seeding" means:** it just posts sample reports to your server exactly the
way a phone would. Nothing special — it saves you typing them by hand.

What you'll see:

```
Server found at http://localhost:8000
  + RQ-5D3AF68D  CRITICAL  Two people are trapped on the second floor...
  ...
Added 12 reports: 4 critical, 4 urgent, 4 routine.
```

Useful variations:

```bash
./seed.sh --clear              # wipe existing reports first, then add samples
./seed.sh --clear --no-add     # wipe only (empty dashboard)
./seed.sh --url http://192.168.1.5:8000 --key demo-key   # point at another server
```

<details>
<summary>Prefer to send a single test message by hand? (optional)</summary>

On **macOS / Linux**, copy this whole block into a terminal:

```bash
curl -X POST http://localhost:8000/api/messages/receive \
  -H 'Content-Type: application/json' -H 'X-API-Key: demo-key' \
  -d '{"message_id":"11111111-1111-1111-1111-111111111111","message":"Two people are trapped","sender_id":"TEST"}'
```

On **Windows PowerShell**, `curl` is an alias with different quoting — use
`curl.exe` and double quotes:

```powershell
curl.exe -X POST http://localhost:8000/api/messages/receive -H "Content-Type: application/json" -H "X-API-Key: demo-key" -d '{\"message_id\":\"11111111-1111-1111-1111-111111111111\",\"message\":\"Two people are trapped\",\"sender_id\":\"TEST\"}'
```

Either way, a **CRITICAL** row saying "Two people are trapped" should appear on
the dashboard within a second.

</details>

---

## Part 3 — Run the phone app  (terminal window #3)

> This part needs **Flutter** installed (see "Before you start") and an
> **Android phone** or an Android emulator. Skipping this is fine — the server and
> dashboard already work without it.

### Step 3a — Get the phone ready

On the **Android phone**:

1. Open **Settings → About phone** and tap **Build number** 7 times. This unlocks
   **Developer options**.
2. Go to **Settings → Developer options** and turn on **USB debugging**.
3. Plug the phone into the laptop with a USB cable. On the phone, tap **Allow**
   on the "Allow USB debugging?" popup.

Check the laptop can see it:

```bash
flutter devices
```

You should see your phone listed. (No phone? In Android Studio you can start an
**emulator** instead, then run the same commands below.)

### Step 3b — One-time app setup

```bash
cd /Users/akshat/repos/resqmesh/mobile
bash setup_android.sh     # creates the android/ project files (first time only)
flutter pub get           # downloads the app's packages
```

> **Windows:** skip `setup_android.sh`; instead run `flutter create .` then
> follow `mobile/README.md` to add the INTERNET + cleartext lines (or ask a
> teammate to do this step on a Mac once and commit `android/`).

### Step 3c — Run it on the phone

```bash
flutter run
```

The app opens on your phone. **Leave this terminal running** while you use the
app (press `Ctrl+C` to stop).

Now connect the app to your server:

1. Tap the **settings gear** (top right).
2. **Server URL:** type the URL from Part 1, e.g. `http://192.168.1.5:8000`
3. **API key:** `demo-key`
4. Tap **Test connection** → you should see **"Connected successfully."**
5. Tap **Save settings**.

### Send your first report

Type something like `Two people are trapped on the second floor` and tap
**Send emergency report**.

**You should see:** on the phone, the message turns **Delivered** with a
**CRITICAL** label. On the dashboard, the same message appears instantly.

### Try the offline trick (nice for demos)

1. Turn the phone's **Wi-Fi off**.
2. Send another message.
3. It shows **Queued** — it's saved on the phone and will retry.
4. Turn **Wi-Fi back on**.
5. Within ~10 seconds it flips to **Delivered** and appears on the dashboard.
   (No duplicate — the server recognises repeats.)

---

## The one rule that trips everyone up: everyone must be on the same network

The phone can only reach the laptop if they're on the **same Wi-Fi network**, and
that network must allow devices to talk to **each other**.

- **Home Wi-Fi:** usually works.
- **College / venue / guest Wi-Fi:** often **blocks** phone↔laptop traffic
  ("client isolation"). Symptom: **Test connection** fails even though the URL
  is right.
- **Most reliable fix:** turn on a **phone hotspot**, join the laptop to it, and
  put the other phone on it too. Then use the laptop's IP on that hotspot
  (re-check what `run.sh` prints after joining).

If the laptop's IP changes (new network, hotspot restart), the **Server URL in
the phone's Settings must be updated** to match.

---

## Part 4 — (optional) Development extras

```bash
# Run the automated tests
cd backend && . .venv/bin/activate && pip install -r requirements-dev.txt
cd .. && python -m pytest tests -q

# See how the triage thinks (type a phrase, get the priority back)
python ai/triage.py

# The mesh ILLUSTRATION (clearly simulated, not real relaying)
python simulation/mesh_sim.py
python simulation/mesh_sim.py --post    # sends SIMULATED rows to the dashboard
```

The simulation prints a banner saying it is **SIMULATION**, and its messages
appear on the dashboard with a **SIMULATED** badge. It is a teaching picture of
how a multi-hop mesh *could* work — it does not relay anything for real.

---

## You're done when… (success checklist)

Tick these off. If all are true, the whole system works:

- [ ] **Server** terminal shows `Uvicorn running on http://0.0.0.0:8000`.
- [ ] `http://localhost:8000/api/health` in a browser shows `{"status":"online", ...}`.
- [ ] **Dashboard** terminal shows a `http://localhost:5173` URL, and opening it
      shows the pink/purple dashboard with a green **Live (WebSocket)** pill.
- [ ] Running `./seed.sh` fills the dashboard with colour-coded rows.
- [ ] *(phone)* The app says **Connected successfully.** after **Test connection**.
- [ ] *(phone)* Sending a message makes it appear on the dashboard within ~1s.

If any box is unticked, jump to **Common problems and fixes** below.

---

## How to stop everything

When you're finished, press **`Ctrl+C`** in each terminal window that's running
something (server, dashboard, phone). Then you can close them. Stopping the
server doesn't delete your reports — they're saved in `backend/resqmesh.db`.
To wipe them, run `./seed.sh --clear --no-add`.

---

## Common problems and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| `permission denied: ./run.sh` | The script isn't marked executable | Run `chmod +x run.sh seed.sh`, then `./run.sh` again. |
| `command not found: python3` / `node` / `flutter` | That tool isn't installed (or not on PATH) | Install it from "Before you start". macOS: `brew install ...`. |
| `No such file or directory` when running a command | You're in the wrong folder | `cd` into the project folder first (Part 1). |
| A command "freezes" and never returns to `$` | It's the server/dashboard running — normal! | It's not frozen. Leave it open; `Ctrl+C` to stop. |
| `Address already in use` / `port 8000 is in use` | The server (or dashboard) is already running in another window | Close the old one, or reuse it. Nothing is broken. |
| Server URL in browser shows `404` | You opened the API, not the dashboard | Normal. Use the dashboard (Part 2) or `/api/health`. |
| Phone **Test connection** fails | Different Wi-Fi, wrong IP, firewall, or client isolation | Same network; re-check the IP in `run.sh`; allow port 8000; try a hotspot. |
| `flutter devices` shows nothing | USB debugging off, or cable/driver issue | Re-enable USB debugging, tap "Allow", try another cable/port. |
| **Instead of a dashboard I see an error page** | `npm run dev` not running, or you opened the wrong port | Use the `http://localhost:5173` it printed. |
| Dashboard says **"Server unreachable"** | Server not running | Make sure Part 1's terminal is still open. |
| Phone says **"Wrong API key (401)"** | API key typo | Set it to `demo-key` in Settings. |
| Android **cleartext / network** error | App not rebuilt after setup | Re-run `bash setup_android.sh`, then `flutter run` again. |
| `pip install` fails on `pydantic` | Python too old | Use Python 3.12+. |
| `npm run build` complains about missing types | Dev deps were skipped | `cd dashboard && npm install --include=dev`. |
| `./seed.sh` says "Could not find a running server" | Server isn't running | Start Part 1 first, then re-run `./seed.sh`. |

---

## What's real vs simulated

| Capability | Status |
|---|---|
| Phone → server messaging over HTTP | **Real** |
| Server keyword triage (CRITICAL / URGENT / ROUTINE) | **Real** (rule-based, advisory) |
| Saving reports, ignoring duplicate retries | **Real** |
| Live dashboard (WebSocket, falls back to polling) | **Real** |
| Offline queue on the phone with auto-retry | **Real** |
| Bluetooth / BLE / Nearby | **Not implemented** |
| True multi-hop relaying between phones | **Not implemented** |
| `simulation/mesh_sim.py` | **Simulated** illustration only |

Details: `docs/architecture.md` (current design) and `docs/ble_protocol.md`
(future BLE design). For a run-of-show for a presentation, see `DEMO_GUIDE.md`.

---

## Technical reference

### Configuration

**Server** reads `backend/.env` (create it by copying `backend/.env.example`;
`run.sh` does this for you):

| Variable | Default | Meaning |
|---|---|---|
| `RESQMESH_API_KEY` | `demo-key` | Shared key; phone + dashboard must match |
| `RESQMESH_DB` | `backend/resqmesh.db` | Where reports are stored (SQLite) |
| `RESQMESH_CORS_ORIGINS` | `*` | Allowed dashboard origins |
| `RESQMESH_HOST` / `RESQMESH_PORT` | `0.0.0.0` / `8000` | Address/port the server listens on |

**Dashboard** reads `dashboard/.env`: `VITE_API_URL` (defaults to the server on
the same host) and `VITE_API_KEY`.

**Phone** settings are entered in the app.

### API

All REST calls need the header `X-API-Key: <key>`. The WebSocket uses
`?api_key=<key>`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Health check (no key needed) |
| POST | `/api/messages/receive` | Submit a report |
| GET | `/api/messages` | List reports (newest first) |
| GET | `/api/messages/{id}` | Get one report |
| DELETE | `/api/messages` | Clear all (used by seed script) |
| GET | `/api/analytics` | Counts by priority |
| WS | `/ws/live?api_key=...` | Live updates for the dashboard |

### Project layout

```
backend/     FastAPI server (app/) + tests
dashboard/   React + Vite dashboard
mobile/      Flutter phone app (lib/)
scripts/     seed_demo.py
simulation/  mesh_sim.py (illustration only)
ai/          triage.py (classifier playground)
docs/        architecture + BLE protocol design
```

---

## Limitations

An academic prototype — **not** life-critical and not a replacement for
emergency services. No encryption, only a shared demo API key, no rate limiting.
Triage is advisory and can miss or mislabel reports; a human must verify.

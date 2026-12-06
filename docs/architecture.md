# Architecture and data flow

## What is actually built (gateway demo)

```
Phone (Flutter app)                Laptop server                  Browser
──────────────────                ─────────────                  ───────
 compose + offline outbox ──HTTP──▶ FastAPI ──▶ SQLite
        │  POST /api/messages/receive   │
        │  (X-API-Key, message_id)       ├─ classify() keyword triage
        │                                └─ WebSocket /ws/live ──push──▶ Dashboard
        ◀──── 200 {priority, keywords} —┘        (React + Vite)
```

- **Transport:** plain HTTP (HTTP/1.1) for phones → server, WebSocket for
  server → dashboard. No TLS in the demo.
- **Phones find the server** by URL entered in Settings — no discovery.
- **Server-set provenance:** every real message gets `route=[sender, GATEWAY]`
  and `hop_count=1`. The client cannot inflate hops.
- **Idempotency:** each message carries a client-generated UUID; the server
  dedupes on it, so retries from the offline queue never create duplicates.
- **States:** client outbox uses Queued → Sending → Delivered (server 200) with
  Failed only for permanent errors. Server rows are `received` → `classified`.

## What is NOT implemented

- **Bluetooth / BLE / Nearby:** none. No radio code exists.
- **Real multi-hop / peer relay / store-and-forward between phones:** none.
  `simulation/mesh_sim.py` is a conceptual graph demo, clearly labelled
  SIMULATION, and posts single messages to the gateway — it does not relay.
- **Encryption, auth beyond a shared demo API key, rate limiting:** out of scope
  for the academic demo.

## Target disconnected relay design (future work)

See `docs/ble_protocol.md`. In short: sender classifies locally, writes a signed
envelope to a durable outbox, and nearby ResQMesh phones exchange it over a BLE
GATT session (chunked, hashed, TTL/hop-count/visited-list, ACK). A gateway with
connectivity posts to `/api/messages/receive`; server receipt is the only state
that confirms delivery. This requires native Android (central+peripheral) and
iOS (CoreBluetooth) work and physical field testing — not part of this demo.

## Triage

Rule-based keyword matching with word boundaries, simple negation
("no fire", "not injured"), and suppression of metaphorical "flood/flooding"
near benign markers like "emails"/"inbox". Advisory only; a human verifies.

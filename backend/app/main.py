"""ResQMesh FastAPI server.

Scope of this prototype: phones send reports over plain HTTP to this laptop
server, which classifies them and pushes live updates to the dashboard over a
WebSocket. There is NO Bluetooth and NO real multi-hop relaying. The ``route``
shown for a real report is always [sender, GATEWAY] and ``hop_count`` is 1.
Only the simulation script inserts rows with ``simulated=True``.
"""
from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .classifier import classify
from .config import CORS_ORIGINS
from .db import Base, Session, engine
from .models import Incident
from .schemas import Incoming, serialize
from .security import check_ws_key, require_api_key

logger = logging.getLogger("resqmesh")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s level=%(levelname)s logger=%(name)s %(message)s",
)

Base.metadata.create_all(engine)

app = FastAPI(
    title="ResQMesh API",
    version="2.0.0",
    description="Academic emergency-messaging prototype API (gateway demo, no BLE).",
)

# Wildcard origin is allowed only because we do not send credentials.
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

clients: set[WebSocket] = set()


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "request method=%s path=%s status=%s duration_ms=%.1f",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


async def broadcast(payload: dict) -> None:
    dead: list[WebSocket] = []
    text = json.dumps(payload, default=str)
    for ws in clients:
        try:
            await ws.send_text(text)
        except Exception:
            dead.append(ws)
    for ws in dead:
        clients.discard(ws)


@app.get("/api/health")
def health() -> dict:
    return {"status": "online", "service": "ResQMesh API", "mode": "gateway-demo", "version": app.version}


@app.post("/api/messages/receive", dependencies=[Depends(require_api_key)])
async def receive(data: Incoming) -> dict:
    message_id = str(data.message_id)
    with Session() as db:
        existing = db.query(Incident).filter(Incident.message_id == message_id).one_or_none()
        if existing:
            # Idempotent retry: same message_id returns the stored record.
            logger.info("dedupe message_id=%s id=%s", message_id, existing.id)
            return serialize(existing)

        triage = classify(data.message)
        now = datetime.now(timezone.utc)
        # Provenance is server-controlled; the client cannot invent hops.
        route = [data.sender_id, "GATEWAY"]
        row = Incident(
            id="RQ-" + uuid4().hex[:8].upper(),
            message_id=message_id,
            message=data.message,
            sender_id=data.sender_id,
            priority=triage["priority"],
            confidence=triage["confidence"],
            keywords=",".join(triage["keywords"]),
            status="classified",
            route=json.dumps(route),
            hop_count=1,
            simulated=bool(data.simulated),
            location=data.location,
            created_at=data.created_at or now,
            received_at=now,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        result = serialize(row)

    await broadcast({"type": "incident_received", "incident": result})
    logger.info("received id=%s priority=%s simulated=%s", result["id"], result["priority"], result["simulated"])
    return result


@app.get("/api/messages", dependencies=[Depends(require_api_key)])
def messages() -> list[dict]:
    with Session() as db:
        rows = db.query(Incident).order_by(Incident.received_at.desc()).all()
        return [serialize(x) for x in rows]


@app.get("/api/messages/{message_id}", dependencies=[Depends(require_api_key)])
def get_message(message_id: str) -> dict:
    with Session() as db:
        # Accept either the display id (RQ-...) or the client UUID.
        x = db.get(Incident, message_id)
        if not x:
            x = db.query(Incident).filter(Incident.message_id == message_id).one_or_none()
        if not x:
            raise HTTPException(status_code=404, detail="Incident not found")
        return serialize(x)


@app.delete("/api/messages", dependencies=[Depends(require_api_key)])
def clear_messages() -> dict:
    """Clear all incidents. Used by the seed script's --clear flag."""
    with Session() as db:
        deleted = db.query(Incident).delete()
        db.commit()
    logger.info("cleared incidents count=%s", deleted)
    return {"deleted": deleted}


@app.get("/api/analytics", dependencies=[Depends(require_api_key)])
def analytics() -> dict:
    with Session() as db:
        rows = db.query(Incident).all()
        total = len(rows)
        by_priority = {p: sum(x.priority == p for x in rows) for p in ("CRITICAL", "URGENT", "ROUTINE")}
        received = sum(x.status in ("received", "classified") for x in rows)
        return {
            "total": total,
            "by_priority": by_priority,
            "received": received,
            "classified": sum(x.status == "classified" for x in rows),
            "simulated": sum(bool(x.simulated) for x in rows),
        }


@app.websocket("/ws/live")
async def live(ws: WebSocket) -> None:
    # Browsers cannot set headers on WebSocket; the key comes as a query param.
    if not check_ws_key(ws.query_params.get("api_key")):
        await ws.close(code=1008)
        return
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        clients.discard(ws)

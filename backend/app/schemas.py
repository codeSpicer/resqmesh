"""Pydantic request/response schemas."""
from __future__ import annotations

import json
from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class Incoming(BaseModel):
    # Client-generated UUID. Required so retries can be deduped.
    message_id: UUID
    message: str = Field(min_length=3, max_length=2000)
    sender_id: str = Field(default="DEMO-SENDER", max_length=64)
    location: str = Field(default="Not shared", max_length=200)
    # Only the simulation script sets this True.
    simulated: bool = False
    created_at: datetime | None = None


def serialize(x: Any) -> dict:
    return {
        "id": x.id,
        "message_id": x.message_id,
        "message": x.message,
        "sender_id": x.sender_id,
        "priority": x.priority,
        "confidence": x.confidence,
        "keywords": [k for k in (x.keywords or "").split(",") if k],
        "status": x.status,
        "route": json.loads(x.route),
        "hop_count": x.hop_count,
        "simulated": bool(x.simulated),
        "location": x.location,
        "created_at": x.created_at.isoformat(),
        "received_at": x.received_at.isoformat(),
    }

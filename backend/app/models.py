"""SQLAlchemy ORM models."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class Incident(Base):
    __tablename__ = "incidents"

    # Human-friendly display id, e.g. RQ-1A2B3C4D.
    id: Mapped[str] = mapped_column(String, primary_key=True)
    # Client-generated UUID. Unique so retries are idempotent (dedupe key).
    message_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    message: Mapped[str] = mapped_column(Text)
    sender_id: Mapped[str] = mapped_column(String)
    priority: Mapped[str] = mapped_column(String)
    confidence: Mapped[float]
    # Matched keywords, comma-joined, in the order they were detected.
    keywords: Mapped[str] = mapped_column(Text, default="")
    # Delivery lifecycle: "received" -> "classified".
    status: Mapped[str] = mapped_column(String, default="received")
    # Server-controlled provenance. Never taken from the client.
    route: Mapped[str] = mapped_column(Text, default="[]")
    hop_count: Mapped[int] = mapped_column(Integer, default=1)
    # True only for messages inserted by the simulation script.
    simulated: Mapped[bool] = mapped_column(Boolean, default=False)
    location: Mapped[str] = mapped_column(String, default="Not shared")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

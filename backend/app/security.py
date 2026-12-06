"""API-key authentication: one shared key for the demo."""
from __future__ import annotations

from fastapi import Header, HTTPException

from .config import API_KEY


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """Dependency that rejects requests without the correct X-API-Key header."""
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key header")


def check_ws_key(api_key: str | None) -> bool:
    """WebSocket clients pass the key as a query param (browsers cannot set headers)."""
    return api_key == API_KEY

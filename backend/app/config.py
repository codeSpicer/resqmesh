"""Runtime configuration, loaded from environment variables and backend/.env."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# backend/ directory (parent of app/)
BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent

# Load backend/.env if present. Real env vars take precedence.
load_dotenv(BACKEND_DIR / ".env")

# Shared API key for the demo. Override in backend/.env or the environment.
API_KEY = os.getenv("RESQMESH_API_KEY", "demo-key")

# SQLite file. Tests override this with a temp path.
DB_PATH = os.getenv("RESQMESH_DB", str(BACKEND_DIR / "resqmesh.db"))

# CORS origins. Comma separated. "*" allows any origin, but we never send
# credentials (allow_credentials=False), which is what the wildcard forbids.
CORS_ORIGINS = [o.strip() for o in os.getenv("RESQMESH_CORS_ORIGINS", "*").split(",") if o.strip()]

# Server bind settings (used by run scripts, not by uvicorn directly).
HOST = os.getenv("RESQMESH_HOST", "0.0.0.0")
PORT = int(os.getenv("RESQMESH_PORT", "8000"))

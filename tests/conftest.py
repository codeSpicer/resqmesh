"""Shared pytest setup: isolate the DB and API key before the app imports."""
import os
import sys
import tempfile
from pathlib import Path

# Make ``backend`` importable as a package root (app.*), independent of CWD.
BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

# Point the app at a throwaway DB and a known key BEFORE importing it.
_tmp_db = Path(tempfile.gettempdir()) / "resqmesh_test.db"
if _tmp_db.exists():
    _tmp_db.unlink()
os.environ["RESQMESH_DB"] = str(_tmp_db)
os.environ["RESQMESH_API_KEY"] = "test-key"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

API_KEY = "test-key"
HEADERS = {"X-API-Key": API_KEY}


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _clean_db():
    """Clear incidents before each test so counts are deterministic."""
    from app.db import Session
    from app.models import Incident

    with Session() as db:
        db.query(Incident).delete()
        db.commit()
    yield

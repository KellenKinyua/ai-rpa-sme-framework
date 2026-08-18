import os
import sys
import tempfile
from pathlib import Path

import pytest

# Point the app at an isolated, throwaway data directory before any app
# module is imported -- app/config.py reads this env var at import time, so
# tests never touch the real dev database or upload folder.
_TEST_DATA_DIR = tempfile.mkdtemp(prefix="rpa_test_")
os.environ["RPA_DATA_DIR"] = _TEST_DATA_DIR

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

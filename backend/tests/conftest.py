"""Test fixtures: the app runs against a temporary SQLite database."""

import os
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))


@pytest.fixture(scope="session", autouse=True)
def _test_database(tmp_path_factory):
    db_path = tmp_path_factory.mktemp("db") / "test.db"
    os.environ["OPENANCHORS_DATABASE_URL"] = f"sqlite:///{db_path}"
    os.environ["OPENANCHORS_DATA_DIR"] = str(db_path.parent)
    os.environ["OPENANCHORS_SCANS_DIR"] = str(db_path.parent / "scans")
    yield


@pytest.fixture()
def client(_test_database):
    from fastapi.testclient import TestClient

    from openanchors.database import Base, engine, init_db
    from openanchors.main import app

    init_db()
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def anchor_payload():
    return {
        "name": "Praça da Sé — placa",
        "description": "Placa histórica na praça",
        "position": {"lat": -23.5505, "lon": -46.6333, "h": 760.0},
        "quaternion": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0},
        "content_type": "text",
        "content": "Bem-vindo à Praça da Sé",
        "tags": ["praça", "história"],
        "visibility": "public",
    }

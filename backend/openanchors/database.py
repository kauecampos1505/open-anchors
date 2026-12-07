"""Database setup.

SQLite is the default (zero-config, single file under ``data/``). Setting
``OPENANCHORS_DATABASE_URL`` to a PostgreSQL URL (see ``docker-compose.yml``)
switches the same models to Postgres/PostGIS without code changes — the
proximity search is done in Python (bounding box + haversine), so it works
identically on both engines.
"""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from . import config


class Base(DeclarativeBase):
    pass


def _engine_kwargs(database_url: str) -> dict:
    if database_url.startswith("sqlite"):
        return {"connect_args": {"check_same_thread": False}}
    return {"pool_pre_ping": True}


engine = create_engine(config.DATABASE_URL, **_engine_kwargs(config.DATABASE_URL))
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    """Create tables (and the data directory) if they do not exist yet."""
    from . import models  # noqa: F401  (import registers the models)

    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    config.SCANS_DIR.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency yielding a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

"""Runtime configuration for the Open-Anchors server.

All settings come from the environment (see ``.env.example``). Defaults are
chosen so the server runs out of the box with a local SQLite database and
no external services.
"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = Path(os.environ.get("OPENANCHORS_DATA_DIR", BASE_DIR / "data"))
SCANS_DIR = Path(os.environ.get("OPENANCHORS_SCANS_DIR", DATA_DIR / "scans"))

# SQLite by default; set DATABASE_URL to e.g.
# postgresql+psycopg://openanchors:openanchors@db:5432/openanchors
# to use the PostGIS service from docker-compose.yml.
DATABASE_URL = os.environ.get(
    "OPENANCHORS_DATABASE_URL",
    f"sqlite:///{DATA_DIR / 'openanchors.db'}",
)

# Optional Visual Positioning backend (OpenVPS / HLOC). When unset, the
# /api/v1/localize endpoint honestly reports that visual localization is
# not configured (HTTP 501) instead of pretending to localize.
HLOC_ENDPOINT = os.environ.get("OPENANCHORS_HLOC_ENDPOINT", "").strip() or None
HLOC_TIMEOUT_SECONDS = float(os.environ.get("OPENANCHORS_HLOC_TIMEOUT", "30"))

API_TITLE = "Open-Anchors"
API_VERSION = "0.1.0"

MAX_SCAN_UPLOAD_BYTES = int(
    os.environ.get("OPENANCHORS_MAX_SCAN_BYTES", str(200 * 1024 * 1024))
)

ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("OPENANCHORS_CORS_ORIGINS", "*").split(",")
    if origin.strip()
]

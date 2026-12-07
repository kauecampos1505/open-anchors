# Architecture

## Overview

Open-Anchors is a small, self-hosted server plus thin clients. The core
idea: **an anchor is an OGC GeoPose** (WGS-84 position + orientation).
Everything else — storage, sync, SDKs — is built around that one fact.

```mermaid
flowchart TB
    subgraph Clients
        D[Web dashboard<br/>Leaflet map + CRUD]
        X[WebXR demo<br/>immersive-ar]
        U[Unity SDK<br/>C# / UnityWebRequest]
    end
    subgraph Server["Open-Anchors server (FastAPI)"]
        API[REST API<br/>/api/v1]
        WS[WebSocket<br/>/ws/anchors]
        HLOC[HLOC adapter<br/>optional]
    end
    DB[(SQLite default<br/>or Postgres/PostGIS)]
    VPS[OpenVPS / HLOC<br/>optional service]
    D --> API
    X --> API
    U --> API
    D --> WS
    API --> DB
    WS --> DB
    API --> HLOC
    HLOC --> VPS
```

## Components

### Backend (`backend/openanchors/`)

| Module | Responsibility |
| --- | --- |
| `main.py` | FastAPI app, mounts, WebSocket endpoint, static front-ends |
| `config.py` | Environment-based settings |
| `database.py` | SQLAlchemy engine/session; SQLite default, Postgres via `DATABASE_URL` |
| `models.py` | `Anchor` and `Scan` tables |
| `schemas.py` | Pydantic schemas (GeoPose-based API shapes) |
| `geopose.py` | OGC GeoPose 1.0: Basic-Quaternion / Basic-YPR, validation, conversion |
| `geo.py` | WGS-84 validation, haversine distance, bounding boxes |
| `routers/anchors.py` | Anchor CRUD + proximity search |
| `routers/scans.py` | Scan upload/list (metadata; files on disk) |
| `routers/localize.py` | `POST /localize` (delegates to HLOC or answers 501) |
| `hloc.py` | Optional OpenVPS/HLOC integration seam |
| `websocket.py` | Multi-user sync: presence + anchor event broadcast |

### Data model

An **anchor** is a named GeoPose plus an optional content payload:

- `position`: latitude, longitude, ellipsoidal height (WGS-84)
- `quaternion`: unit quaternion (x, y, z, w); YPR angles accepted on input
- `content_type` / `content` / `content_url`: what the anchor shows
  (`text`, `url`, `model`, `image`, `audio`, `other`)
- `tags`, `visibility` (`public` / `private` / `shared`), `created_by`
- `created_at`, `updated_at`

A **scan** is an uploaded file (photos / point cloud) plus metadata
(`map_name`, `status`). Scans are the raw material for building a VPS
map; building the map itself requires the optional HLOC integration.

### Proximity search

`GET /api/v1/anchors/nearby` filters with a bounding box in SQL and
then applies an exact haversine distance in Python. This works
identically on SQLite and on PostGIS, which is why the server does not
require PostGIS — it is an option, not a dependency.

### Multi-user sync

Clients connect to `/ws/anchors`. The server broadcasts:

- `{"type": "presence", "clients": [...], "count": N}` on connect/disconnect
- `{"type": "anchor.created" | "anchor.updated" | "anchor.deleted", "anchor": {...}}`
  whenever an anchor changes through the REST API

This is deliberately simple (2–10 people in the same place) rather than
a full CRDT/OT system. If you need offline-first collaboration, that is
a roadmap item, not a hidden limitation.

### Visual localization (optional)

`POST /api/v1/localize` accepts a photo and returns a GeoPose. It only
works when `OPENANCHORS_HLOC_ENDPOINT` points at an OpenVPS/HLOC
service exposing `POST /localize` (image + `map_name` → GeoPose JSON).
Without a backend it returns **HTTP 501** with an explanation. The
server never invents a pose.

**Integration contract** for a localization backend:

```
POST {OPENANCHORS_HLOC_ENDPOINT}/localize
  form fields: image (file), map_name (string)
  -> 200 {"geopose": {"position": {"lat":…,"lon":…,"h":…},
                      "quaternion": {"x":…,"y":…,"z":…,"w":…}},
            "confidence": 0.0–1.0, "map_name": "…", "detail": "…"}
```

## Front-ends

- **Dashboard** (`web/dashboard/`): Leaflet map, anchor CRUD, scan
  upload, localize form, live updates over WebSocket. Served by the
  server at `/`.
- **WebXR demo** (`web/webxr/`): minimal `immersive-ar` session check +
  nearby-anchor list. Served at `/webxr`.
- **Unity SDK** (`sdk/unity/`): C# client (`OpenAnchorsClient`),
  GeoPose types and conversions. No external packages.

## Deployment

- **Local dev:** `pip install -r backend/requirements.txt` then
  `python -m uvicorn openanchors.main:app --app-dir backend --reload`.
- **Docker:** `docker compose up --build` (API on :8000; PostGIS
  service included but optional — the API defaults to SQLite).
- **Production notes:** put a reverse proxy (nginx/Caddy) in front,
  terminate TLS there, set `OPENANCHORS_CORS_ORIGINS` to your domain,
  and use the Postgres service for multi-instance deployments (SQLite
  is single-writer).

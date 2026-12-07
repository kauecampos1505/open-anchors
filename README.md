<p align="center">
  <img src="assets/logo.png" alt="Open-Anchors logo" width="180" />
</p>

<h1 align="center">Open-Anchors</h1>

<p align="center">
  <strong>The open AR cloud.</strong> A self-hosted Visual Positioning System (VPS)
  and persistent, shared AR anchor cloud — free and open source.
</p>

<p align="center">
  <a href="https://github.com/kauecampos1505/open-anchors/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/kauecampos1505/open-anchors/actions/workflows/ci.yml/badge.svg" /></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-teal.svg" /></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-blue.svg" />
  <img alt="GeoPose" src="https://img.shields.io/badge/GeoPose-OGC%201.0-teal.svg" />
</p>

<p align="center">
  <a href="#quickstart">Quickstart</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture</a> ·
  <a href="CONTRIBUTING.md">Contributing</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

> **🇧🇷 Versão em português:** [README.pt-BR.md](README.pt-BR.md)

## The problem

To pin AR content to a physical place — a sign on a plaza, a 3D object in
a museum, a guided tour — so that it appears the same for everyone, a
developer today depends on a proprietary cloud: Niantic Spatial, Google
ARCore Geospatial API, Azure Spatial Anchors (discontinued), 8th Wall
(shutting down). Those services cost ~US$ 99–700+/month per project, lock
your data in, and can disappear — five major platforms closed in under
two years.

**Open-Anchors is the open alternative:** a server you run yourself that
stores persistent AR anchors as OGC GeoPoses, serves them over a REST
API, and syncs them live to every connected user. No account, no
per-user fee, no vendor that can shut you down.

## Status

| Feature | State |
| --- | --- |
| Anchor CRUD (REST, OGC GeoPose) | ✅ Working |
| Proximity search (`/anchors/nearby`) | ✅ Working |
| Scan upload (photos / point clouds) | ✅ Working (metadata + storage) |
| Web dashboard (map + CRUD + live sync) | ✅ Working |
| WebXR demo (minimal) | ✅ Working |
| Unity SDK (C# client) | ✅ Working |
| Multi-user sync (WebSocket) | ✅ Working (2–10 users) |
| Visual localization from a photo (`/localize`) | ⚠️ Optional — needs an OpenVPS/HLOC backend (see below) |
| Building a VPS map from scans | 🗺️ Roadmap — needs the HLOC integration |
| Native WebSocket sync in the Unity SDK | 🗺️ Roadmap |
| Offline-first / CRDT collaboration | 🗺️ Roadmap |

This README never claims as done what is on the roadmap. See
[CHANGELOG.md](CHANGELOG.md) for what each release actually contains.

## Quickstart

```bash
git clone https://github.com/kauecampos1505/open-anchors.git
cd open-anchors

# Option A — Docker (one command)
docker compose up --build
# Dashboard: http://localhost:8000  ·  API docs: http://localhost:8000/docs

# Option B — local Python
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
python -m uvicorn openanchors.main:app --app-dir backend --reload
```

Create your first anchor:

```bash
curl -X POST http://localhost:8000/api/v1/anchors \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Praça da Sé — placa",
    "position": {"lat": -23.5505, "lon": -46.6333, "h": 760},
    "angles": {"yaw": 90, "pitch": 0, "roll": 0},
    "content_type": "text",
    "content": "Bem-vindo à Praça da Sé"
  }'
```

Find anchors near a point:

```bash
curl 'http://localhost:8000/api/v1/anchors/nearby?lat=-23.5505&lon=-46.6333&radius_m=500'
```

## How it works

An **anchor is an OGC GeoPose** (OGC 21-056): a WGS-84 position
(latitude, longitude, height) plus an orientation (unit quaternion, or
yaw/pitch/roll). The server stores anchors, serves them over REST, and
broadcasts changes over WebSocket so everyone in the same place sees the
same anchors in real time.

```
Clients (dashboard / WebXR / Unity)
        │  REST + WebSocket
        ▼
Open-Anchors server (FastAPI)
        │  SQLite (default) or Postgres/PostGIS
        ▼
   Anchor store
        │  optional
        ▼
OpenVPS / HLOC service  →  visual localization from photos
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full design,
including the integration contract for a localization backend.

## API

Interactive docs are served at `/docs` (OpenAPI/Swagger). Main endpoints:

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/v1/health` | Health check + feature flags |
| `POST` | `/api/v1/anchors` | Create an anchor (quaternion or YPR pose) |
| `GET` | `/api/v1/anchors` | List anchors (filter by `tag`, `visibility`) |
| `GET` | `/api/v1/anchors/nearby?lat&lon&radius_m` | Anchors near a point, nearest first |
| `GET`/`PUT`/`DELETE` | `/api/v1/anchors/{id}` | Get / update / delete one anchor |
| `POST` | `/api/v1/scans` | Upload a scan (photo / point cloud) for a map |
| `GET` | `/api/v1/scans` | List scans |
| `POST` | `/api/v1/localize` | Localize a photo → GeoPose (optional backend) |
| `WS` | `/ws/anchors` | Live anchor events + presence |

Anchor poses use the OGC GeoPose forms:

```json
{
  "position": {"lat": -23.5505, "lon": -46.6333, "h": 760},
  "quaternion": {"x": 0, "y": 0, "z": 0, "w": 1}
}
```

or, equivalently:

```json
{
  "position": {"lat": -23.5505, "lon": -46.6333, "h": 760},
  "angles": {"yaw": 90, "pitch": 0, "roll": 0}
}
```

## Visual localization (optional, honest)

`POST /api/v1/localize` turns a photo into a GeoPose — but only if you
run a visual-localization backend (OpenVPS/HLOC) and point the server at
it:

```bash
OPENANCHORS_HLOC_ENDPOINT=http://localhost:8080
```

Without a backend, the endpoint returns **HTTP 501** with an explanation
instead of pretending to localize. Anchor CRUD, proximity search and
multi-user sync work fully without it. The integration contract is
documented in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Clients

- **Web dashboard** — served at `/`: Leaflet map, anchor CRUD, scan
  upload, localize form, live updates. No build step.
- **WebXR demo** — served at `/webxr`: minimal `immersive-ar` session
  check + nearby anchors.
- **Unity SDK** — [`sdk/unity/`](sdk/unity/): C# client
  (`OpenAnchorsClient`), GeoPose types, Unity world-coordinate
  conversion. Copy `sdk/unity/OpenAnchors/` into `Assets/`. No external
  packages.

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `OPENANCHORS_DATABASE_URL` | SQLite file under `data/` | Postgres URL for PostGIS mode |
| `OPENANCHORS_DATA_DIR` | `./data` | Database + scan storage |
| `OPENANCHORS_HLOC_ENDPOINT` | *(empty)* | OpenVPS/HLOC service URL (optional) |
| `OPENANCHORS_CORS_ORIGINS` | `*` | CORS origins, comma-separated |
| `OPENANCHORS_MAX_SCAN_BYTES` | 200 MB | Max scan upload size |

See [`.env.example`](.env.example).

## Development

```bash
pip install -r backend/requirements.txt
pip install pytest ruff
ruff check backend/openanchors backend/tests
ruff format --check backend/openanchors backend/tests
python -m pytest backend/tests -q
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports and pull requests are
welcome — please read the status table above first so expectations match
what the project actually does today.

## Security

See [SECURITY.md](SECURITY.md) for how to report vulnerabilities.

## License

MIT — see [LICENSE](LICENSE).

---

**Author:** Kauê Cerqueira Martins Campos — [kauecampos1505](https://github.com/kauecampos1505)

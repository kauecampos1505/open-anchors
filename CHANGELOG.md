# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] — 2026-12-07

### Added

- FastAPI server with OGC GeoPose anchor CRUD (quaternion and YPR forms),
  proximity search (`/anchors/nearby`), and strict pose validation.
- Scan upload/list API (photos / point clouds) for building VPS maps.
- WebSocket multi-user sync (`/ws/anchors`): presence + anchor
  created/updated/deleted broadcasts.
- Visual-localization endpoint (`POST /api/v1/localize`) with an honest
  501 when no HLOC/OpenVPS backend is configured.
- Web dashboard (Leaflet map, anchor CRUD, scan upload, localize form,
  live updates) served at `/`.
- Minimal WebXR demo (`immersive-ar` check + nearby anchors) at `/webxr`.
- Unity SDK (C#): `OpenAnchorsClient`, GeoPose types, Unity
  world-coordinate conversion.
- Docker + Docker Compose (API + optional PostGIS service), Dockerfile
  with healthcheck.
- CI (GitHub Actions): lint + tests on Python 3.10–3.13.
- Documentation: README (EN + pt-BR), architecture doc with Mermaid
  diagram, contributing guide, code of conduct, security policy.
- Project logo (`assets/logo.png`, `assets/logo.svg`).

### Known limitations

- Visual localization and map-building from scans require an external
  OpenVPS/HLOC service; without one, `/localize` returns 501.
- No authentication yet — do not expose the server publicly without a
  reverse proxy / auth in front of it (see SECURITY.md).
- Multi-user sync is a simple broadcast (2–10 users); no offline-first
  or CRDT support yet.

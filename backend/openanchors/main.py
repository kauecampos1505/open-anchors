"""Open-Anchors server: FastAPI app.

Serves:
* ``/api/v1/`` — anchor CRUD, proximity search, scan uploads, visual
  localization (optional), health check.
* ``/ws/anchors`` — multi-user anchor synchronization (WebSocket).
* ``/`` — the web dashboard (static files from ``web/dashboard``).
* ``/webxr`` — the minimal WebXR demo (static files from ``web/webxr``).
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import config
from .database import init_db
from .routers import anchors, localize, scans
from .websocket import manager

BASE_DIR = Path(__file__).resolve().parent.parent.parent
WEB_DIR = BASE_DIR / "web"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=config.API_TITLE,
    version=config.API_VERSION,
    description=(
        "Open, self-hosted Visual Positioning System (VPS) and persistent, "
        "shared AR anchor cloud. Anchors are OGC GeoPoses."
    ),
    license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(anchors.router)
app.include_router(localize.router)
app.include_router(scans.router)


@app.get("/api/v1/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": "open-anchors",
        "version": config.API_VERSION,
        "localization_configured": bool(config.HLOC_ENDPOINT),
    }


@app.websocket("/ws/anchors")
async def anchors_websocket(websocket: WebSocket):
    client_id = await manager.connect(websocket)
    try:
        while True:
            # Clients may send pings or (future) presence updates; the
            # server currently only broadcasts anchor events.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        await manager.broadcast_presence()


# Static front-ends (dashboard + WebXR demo). The more specific mount
# (/webxr) must come first: "/" matches every path.
if (WEB_DIR / "webxr").exists():

    @app.get("/webxr", include_in_schema=False)
    def _webxr_redirect():
        return RedirectResponse(url="/webxr/")

    app.mount(
        "/webxr",
        StaticFiles(directory=WEB_DIR / "webxr", html=True),
        name="webxr",
    )
if (WEB_DIR / "dashboard").exists():
    app.mount(
        "/",
        StaticFiles(directory=WEB_DIR / "dashboard", html=True),
        name="dashboard",
    )


@app.exception_handler(Exception)
async def _unhandled(request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"internal error: {exc}"},
    )


def main() -> None:
    """Run the server (``python -m openanchors.main``)."""
    import uvicorn

    uvicorn.run(
        "openanchors.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )


if __name__ == "__main__":
    main()

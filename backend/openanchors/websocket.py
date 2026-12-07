"""WebSocket manager for multi-user anchor synchronization.

Clients connect to ``/ws/anchors``. The server broadcasts anchor events
(``anchor.created`` / ``anchor.updated`` / ``anchor.deleted``) to every
connected client, so 2–10 people in the same place see the same anchors
appear, move and disappear in real time. A ``presence`` message lists the
currently connected clients.
"""

from __future__ import annotations

import json
import uuid

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self.active: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket) -> str:
        await websocket.accept()
        client_id = str(uuid.uuid4())[:8]
        self.active[client_id] = websocket
        await self.broadcast_presence()
        return client_id

    def disconnect(self, client_id: str) -> None:
        self.active.pop(client_id, None)

    async def broadcast(self, message: dict) -> None:
        payload = json.dumps(message)
        dead: list[str] = []
        for client_id, websocket in self.active.items():
            try:
                await websocket.send_text(payload)
            except Exception:
                dead.append(client_id)
        for client_id in dead:
            self.disconnect(client_id)
        if dead:
            await self.broadcast_presence()

    async def broadcast_presence(self) -> None:
        await self.broadcast(
            {
                "type": "presence",
                "clients": sorted(self.active.keys()),
                "count": len(self.active),
            }
        )

    async def broadcast_anchor_event(self, event: str, anchor: dict) -> None:
        await self.broadcast({"type": event, "anchor": anchor})


manager = ConnectionManager()

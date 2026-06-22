"""WebSocket hub for realtime worklog updates."""

import json
from typing import Any
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from rcpm_common.auth import decode_token

router = APIRouter()


class ConnectionManager:
    def __init__(self):
        self.active: dict[str, list[WebSocket]] = {}

    async def connect(self, project_id: str, websocket: WebSocket):
        await websocket.accept()
        if project_id not in self.active:
            self.active[project_id] = []
        self.active[project_id].append(websocket)

    def disconnect(self, project_id: str, websocket: WebSocket):
        if project_id in self.active:
            self.active[project_id] = [w for w in self.active[project_id] if w != websocket]

    async def broadcast(self, project_id: str, event: str, data: dict[str, Any]):
        message = json.dumps({"event": event, "data": data})
        for ws in self.active.get(project_id, []):
            try:
                await ws.send_text(message)
            except Exception:
                pass


manager = ConnectionManager()


@router.websocket("/ws/projects/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: UUID, token: str):
    try:
        decode_token(token)
    except Exception:
        await websocket.close(code=4001)
        return

    pid = str(project_id)
    await manager.connect(pid, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(pid, "ping", {"received": data})
    except WebSocketDisconnect:
        manager.disconnect(pid, websocket)

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["realtime"])


class ConnectionManager:
    def __init__(self) -> None:
        self.active: dict[str, list[WebSocket]] = {}

    async def connect(self, org_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active.setdefault(org_id, []).append(websocket)

    def disconnect(self, org_id: str, websocket: WebSocket) -> None:
        self.active[org_id] = [client for client in self.active.get(org_id, []) if client is not websocket]

    async def broadcast(self, org_id: str, message: dict) -> None:
        for websocket in self.active.get(org_id, []):
            await websocket.send_json(message)


manager = ConnectionManager()


@router.websocket("/ws/{org_id}")
async def websocket_endpoint(websocket: WebSocket, org_id: str):
    await manager.connect(org_id, websocket)
    try:
        while True:
            await websocket.receive_text()
            await websocket.send_json({"type": "heartbeat", "status": "ok"})
    except WebSocketDisconnect:
        manager.disconnect(org_id, websocket)

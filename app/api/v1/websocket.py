import json
import time
from typing import Any
from fastapi import APIRouter as Router, WebSocket, WebSocketDisconnect

from app.config import settings
from app.database import db, DatabaseUnavailable
from app.data import state
from app.logger import logger
from app.utils import find_device

router = Router()

async def _websocket_message(payload: dict[str, Any]) -> None:
    kind = payload.get("type")
    if kind == "AutorizeDevice":
        ip = payload.get("ipaddress")
        if not ip:
            return
        try:
            rows = await db.fetch_all("SELECT * FROM devices WHERE ipaddress = %s", (ip,))
        except DatabaseUnavailable as exc:
            logger.error("Device authorization failed: %s", exc)
            return
        if not rows:
            await state.broadcast({"state": "broadcast", "type": "MachineAuth", "data": None, "ip": ip})
            return
        row = rows[0]
        device = find_device(row.get("deviceId"))
        if device:
            device["volume"] = payload.get("volume", device.get("volume"))
            device["status"] = 1
            device["lastConnectTime"] = int(time.time())
        await state.broadcast({
            "data": row,
            "currentDeviceData": device or {},
            "state": "broadcast",
            "type": "MachineAuth",
            "ip": ip,
        })
    elif kind == "LogoutDevice":
        ip = payload.get("ipaddress")
        try:
            rows = await db.fetch_all("SELECT * FROM devices WHERE ipaddress = %s", (ip,))
        except DatabaseUnavailable as exc:
            logger.error("Device logout failed: %s", exc)
            return
        row = rows[0] if rows else {}
        device = find_device(row.get("deviceId"))
        if device:
            device["status"] = 0
        await state.broadcast({
            "data": row,
            "currentDeviceData": device or {},
            "state": "broadcast",
            "type": "MachineLogout",
        })
    elif kind in {"ConfirmPlay", "ConfirmPause", "ConfirmStop"}:
        device = find_device(payload.get("deviceId"))
        if device:
            if kind == "ConfirmPlay":
                device["isPlay"] = True
            else:
                device["isPlay"] = False
                if kind == "ConfirmStop":
                    device["progress"] = 0
        await state.broadcast({"state": "broadcast", "type": "None"})
    elif kind == "Ping":
        device = find_device(payload.get("deviceId"))
        if device and device.get("status") == 1:
            device["lastConnectTime"] = int(time.time())
        await state.broadcast({"state": "broadcast", "type": "Pong"})
    elif kind == "Ping1":
        await state.broadcast({"state": "broadcast", "type": "Pong1"})
    # EnablePirs/DisablePirs are recognized by the source switch but have no wired outputs.

@router.websocket("/ws/museumws")
async def museum_websocket(websocket: WebSocket):
    if settings.api_key and websocket.headers.get("x-api-key") != settings.api_key:
        await websocket.close(code=1008)
        return
    await websocket.accept()
    async with state.lock:
        state.clients.add(websocket)
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                payload = json.loads(raw or "{}")
            except json.JSONDecodeError:
                continue
            if isinstance(payload, dict):
                await _websocket_message(payload)
    except WebSocketDisconnect:
        pass
    finally:
        async with state.lock:
            state.clients.discard(websocket)
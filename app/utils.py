from typing import Any

from fastapi import HTTPException
from app.config import settings
from app.services import osc
from app.logger import logger
from app.data import state

def check_api_key(value: str | None) -> None:
    if settings.api_key and value != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

def osc_trigger(host: str, port: int, path: str) -> dict[str, Any]:
    try:
        osc.trigger(host, port, path)
        logger.info("OSC sent %s -> %s:%s", path, host, port)
        return {"type": "i", "value": 1}
    except OSError as exc:
        logger.exception("OSC send failed")
        raise HTTPException(status_code=502, detail=f"OSC UDP send failed: {exc}") from exc
    
def osc_set_volume(host: str, port: int, value: Any) -> dict[str, Any]:
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="JSON field 'value' must be numeric") from exc
    if not 0.0 <= numeric <= 1.0:
        raise HTTPException(status_code=422, detail="Volume must be between 0.0 and 1.0")
    try:
        osc.send(host, port, "/composition/audio/volume", numeric)
        logger.info("OSC volume %.3f -> %s:%s", numeric, host, port)
        return {"type": "f", "value": numeric}
    except OSError as exc:
        logger.exception("OSC volume send failed")
        raise HTTPException(status_code=502, detail=f"OSC UDP send failed: {exc}") from exc
    
def cmd(command: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    message: dict[str, Any] = {"state": "broadcast", "type": command}
    if payload:
        message.update(payload)
    return message

async def broadcast(command: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    message = cmd(command, payload)
    await state.broadcast(message)
    return message

def find_device(device_id: Any) -> dict[str, Any] | None:
    for item in state.devices_status:
        if str(item.get("deviceId")) == str(device_id):
            return item
    return None

def volume_body(body: dict[str, Any]) -> Any:
    if "value" not in body:
        raise HTTPException(status_code=422, detail="Missing JSON field 'value'")
    return body["value"]
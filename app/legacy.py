"""Unversioned compatibility API for the original Node-RED tablet client.

These routes intentionally live at /action/... (without /api/v1) and preserve
the HTTP methods and payload conventions used by the legacy MuseumAdmin tablet.
New integrations should use the versioned /api/v1 API instead.
"""
from typing import Any
import time

from fastapi import APIRouter, Header, HTTPException, Request

from app.config import settings
from app.data import state
from app.database import db, DatabaseUnavailable
from app.utils import broadcast, find_device, osc_trigger, osc_set_volume, volume_body

router = APIRouter(tags=["Legacy compatibility"], include_in_schema=True)


# ---------------------------------------------------------------------------
# Device state and map queue
# ---------------------------------------------------------------------------

@router.get("/action/getStatus/")
async def legacy_get_status():
    return {"data": state.devices_status}


@router.get("/action/getDevices/")
async def legacy_get_devices():
    return {"data": state.devices_status}


@router.get("/action/getMap/")
async def legacy_get_map():
    return {"currentSec": state.get_current_seconds(), "data": state.devices_status}


@router.post("/action/setMap/")
async def legacy_set_map(body: Any = None):
    # The original Node-RED flow connected HTTP In directly to HTTP Response.
    return body if body is not None else {}


@router.post("/action/updateMap/")
async def legacy_update_map(body: dict[str, Any]):
    data = body.get("data")
    if not isinstance(data, list):
        raise HTTPException(status_code=422, detail="Expected JSON array in 'data'")

    updates: list[tuple[Any, Any, Any]] = []
    for item in data:
        if not isinstance(item, dict) or not {"deviceId", "order", "interval"} <= item.keys():
            raise HTTPException(
                status_code=422,
                detail="Each data item needs deviceId, order and interval",
            )
        updates.append((item["order"], item["interval"], item["deviceId"]))

    if updates:
        try:
            await db.execute_many(
                "UPDATE queue SET orderNum = %s, `interval` = %s WHERE deviceId = %s",
                updates,
            )
        except DatabaseUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

        for item in data:
            device = find_device(item["deviceId"])
            if device:
                device["order"] = item["order"]
                device["interval"] = item["interval"]

        state.devices_status.sort(
            key=lambda item: (item.get("order", -1) == -1, item.get("order", -1))
        )
    return "done"


@router.get("/action/mapCommand/")
async def legacy_map_command(command: str | None = Header(default=None)):
    if command == "Play":
        state.map_status = 1
        state.map_start = int(time.time())
        return {"result": True}
    if command == "Stop":
        state.map_status = 2
        state.secs = 0
        return {"result": True}
    if command == "Pause":
        if state.map_start in (None, -1):
            return {"result": False, "command": "None"}
        state.map_status = 3
        return {"sec": state.map_secs, "result": True}
    raise HTTPException(status_code=400, detail="Header 'command' must be Play, Stop or Pause")


# ---------------------------------------------------------------------------
# Tablet command endpoints
# ---------------------------------------------------------------------------

@router.get("/action/commandToAll/")
async def legacy_command_to_all(request: Request, command: str | None = Header(default=None)):
    body: dict[str, Any] = {}
    try:
        parsed = await request.json()
        if isinstance(parsed, dict):
            body = parsed
    except Exception:
        pass

    mapping = {
        "PlayAll": "PlayAll",
        "StopAll": "StopAll",
        "PauseAll": "PauseAll",
        "AutoOn": "EnablePirs",
        "AutoOff": "DisablePirs",
    }
    if command == "Power":
        if "id" not in body:
            raise HTTPException(status_code=422, detail="Power command requires JSON field 'id'")
        return await broadcast("PowerOff", {"id": body["id"]})
    if command in mapping:
        return await broadcast(mapping[command])
    raise HTTPException(status_code=400, detail="Unsupported command header")


@router.post("/action/forceCommand/")
async def legacy_force_command(body: dict[str, Any], command: str | None = Header(default=None)):
    data = body.get("data")
    if not isinstance(data, list):
        raise HTTPException(status_code=422, detail="Expected JSON array in 'data'")

    mapping = {
        "Play": "PlaySelected",
        "Pause": "PauseSelected",
        "Stop": "StopSelected",
        "UsePir": "UsePirSelected",
        "Volume": "VolumeSelected",
    }
    if command not in mapping and command != "None":
        raise HTTPException(status_code=400, detail="Unsupported command header")

    if command in {"UsePir", "Volume"}:
        for item in data:
            if not isinstance(item, dict) or "deviceId" not in item:
                continue
            device = find_device(item["deviceId"])
            if device:
                field = "usePir" if command == "UsePir" else "volume"
                if field in item:
                    device[field] = item[field]

    if command != "None":
        await broadcast(mapping[command], {"data": data})
    return body


# ---------------------------------------------------------------------------
# Legacy OSC routes. The original tablet calls these with GET.
# ---------------------------------------------------------------------------

@router.get("/action/PlayBigKino1/")
async def legacy_play_big_kino_1():
    return osc_trigger(settings.osc_big_kino_host, settings.osc_big_kino_port, "/composition/columns/1/connect")


@router.get("/action/PlayBigKino2/")
async def legacy_play_big_kino_2():
    return osc_trigger(settings.osc_big_kino_host, settings.osc_big_kino_port, "/composition/columns/2/connect")


@router.get("/action/PlayBigKino3/")
async def legacy_play_big_kino_3():
    return osc_trigger(settings.osc_big_kino_host, settings.osc_big_kino_port, "/composition/columns/3/connect")


@router.get("/action/StopBigKino/")
async def legacy_stop_big_kino():
    return osc_trigger(settings.osc_big_kino_host, settings.osc_big_kino_port, "/composition/columns/4/connect")


@router.post("/action/SetVolumeBigKino/")
async def legacy_set_volume_big_kino(body: dict[str, Any]):
    return osc_set_volume(settings.osc_big_kino_volume_host, settings.osc_big_kino_volume_port, volume_body(body))


@router.get("/action/PlaySmallKino1/")
async def legacy_play_small_kino_1():
    return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/1/clips/1/connect")


@router.get("/action/PlaySmallKino2/")
async def legacy_play_small_kino_2():
    return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/1/clips/2/connect")


@router.get("/action/PlaySmallKino3/")
async def legacy_play_small_kino_3():
    return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/1/clips/3/connect")


@router.get("/action/StopSmallKino/")
async def legacy_stop_small_kino():
    return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/1/clips/4/connect")


@router.post("/action/SetVolumeSmallKino/")
async def legacy_set_volume_small_kino(body: dict[str, Any]):
    return osc_set_volume(settings.osc_book_small_host, settings.osc_book_small_port, volume_body(body))


@router.get("/action/PlayBalet/")
async def legacy_play_balet():
    result = osc_trigger(settings.osc_ballet_host, settings.osc_ballet_port, "/composition/columns/1/connect")
    # The exported Node-RED flow has a second HTTP In node with this exact
    # method/path which also triggers Book ON. Preserve that behavior by default.
    if settings.legacy_playbalet_duplicate:
        osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/2/clips/1/connect")
    return result


@router.get("/action/StopBalet/")
async def legacy_stop_balet():
    return osc_trigger(settings.osc_ballet_host, settings.osc_ballet_port, "/composition/columns/2/connect")


@router.get("/action/ShowBata1/")
async def legacy_show_bata_1():
    return osc_trigger(settings.osc_bata_host, settings.osc_bata_port, "/composition/columns/1/connect")


@router.get("/action/ShowBata2/")
async def legacy_show_bata_2():
    return osc_trigger(settings.osc_bata_host, settings.osc_bata_port, "/composition/columns/2/connect")


@router.get("/action/StopBata/")
async def legacy_stop_bata():
    return osc_trigger(settings.osc_bata_host, settings.osc_bata_port, "/composition/columns/3/connect")


@router.post("/action/SetVolumeBata/")
async def legacy_set_volume_bata(body: dict[str, Any]):
    return osc_set_volume(settings.osc_bata_host, settings.osc_bata_port, volume_body(body))


# Preserve the exact lower-case "k" spelling used by the Node-RED HTTP In URL.
@router.get("/action/ShowkorVrem1/")
async def legacy_show_korvrem_1():
    return osc_trigger(settings.osc_korvrem_host, settings.osc_korvrem_port, "/composition/columns/1/connect")


@router.get("/action/ShowkorVrem2/")
async def legacy_show_korvrem_2():
    return osc_trigger(settings.osc_korvrem_host, settings.osc_korvrem_port, "/composition/columns/2/connect")


@router.get("/action/StopKorVrem/")
async def legacy_stop_korvrem():
    return osc_trigger(settings.osc_korvrem_host, settings.osc_korvrem_port, "/composition/columns/3/connect")


@router.post("/action/SetVolumeKorVrem/")
async def legacy_set_volume_korvrem(body: dict[str, Any]):
    return osc_set_volume(settings.osc_korvrem_host, settings.osc_korvrem_port, volume_body(body))


@router.get("/action/BookOff/")
async def legacy_book_off():
    return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/2/clips/2/connect")


# ---------------------------------------------------------------------------
# Legacy playback broadcasts
# ---------------------------------------------------------------------------

@router.post("/action/PlayGame/")
async def legacy_play_game():
    return await broadcast("PlayGame")


@router.post("/action/PlayVideo/")
async def legacy_play_video():
    return await broadcast("PlayVideo")


@router.post("/action/PlayRuMap/")
async def legacy_play_ru_map():
    return await broadcast("PlayMap")


@router.post("/action/PlayRuMap1/")
async def legacy_play_ru_map_1():
    return await broadcast("PlayMap1")


@router.post("/action/PlayRuMap2/")
async def legacy_play_ru_map_2():
    return await broadcast("PlayMap2")


@router.post("/action/StopRuMap/")
async def legacy_stop_ru_map():
    return await broadcast("StopMap")

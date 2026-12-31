import time
from typing import Any
from fastapi import APIRouter as Router, HTTPException, Header

from app.data import state
from app.database import db, DatabaseUnavailable
from app.utils import find_device

router = Router(tags=["Map"])

# @router.get("/map/")
# async def get_map_status():
#     return {"currentSec": state.get_current_seconds(), "data": state.devices_status}

# @router.post("/map/action/Set/")
# async def map_set(body: Any = None):
#     # The exported flow wires HTTP In directly to HTTP Response; there is no transform.
#     return body if body is not None else {}

# @router.post("/map/action/Update/")
# async def map_update(body: dict[str, Any]):
#     data = body.get("data")
#     if not isinstance(data, list):
#         raise HTTPException(status_code=422, detail="Expected JSON array in 'data'")
#     updates = []
#     for item in data:
#         if not isinstance(item, dict) or not {"deviceId", "order", "interval"} <= item.keys():
#             raise HTTPException(status_code=422, detail="Each data item needs deviceId, order and interval")
#         updates.append((item["order"], item["interval"], item["deviceId"]))
#     if updates:
#         try:
#             await db.execute_many(
#                 "UPDATE queue SET orderNum = %s, `interval` = %s WHERE deviceId = %s",
#                 updates,
#             )
#         except DatabaseUnavailable as exc:
#             raise HTTPException(status_code=503, detail=str(exc)) from exc
#         for update in data:
#             device = find_device(update["deviceId"])
#             if device:
#                 device["order"] = update["order"]
#                 device["interval"] = update["interval"]
#         state.devices_status.sort(
#             key=lambda item: (item.get("order", -1) == -1, item.get("order", -1))
#         )
#     return "done"

# @router.post("/map/action/SendCommand/")
# async def map_send_command(command: str | None = Header(default=None)):
#     if command == "Play":
#         state.map_status = 1
#         state.map_start = int(time.time())
#         return {"result": True}
#     if command == "Stop":
#         state.map_status = 2
#         state.secs = 0
#         return {"result": True}
#     if command == "Pause":
#         if state.map_start in (None, -1):
#             return {"result": False, "command": "None"}
#         state.map_status = 3
#         return {"sec": state.map_secs, "result": True}
#     raise HTTPException(status_code=400, detail="Header 'command' must be Play, Stop or Pause")



# @router.get("/action/getMap/", deprecated=True)
# async def get_map():
#     return {"currentSec": state.get_current_seconds(), "data": state.devices_status}

# @router.post("/action/setMap/", deprecated=True)
# async def set_map(body: Any = None):
#     # The exported flow wires HTTP In directly to HTTP Response; there is no transform.
#     return body if body is not None else {}

# @router.post("/action/updateMap/", deprecated=True)
# async def update_map(body: dict[str, Any]):
#     data = body.get("data")
#     if not isinstance(data, list):
#         raise HTTPException(status_code=422, detail="Expected JSON array in 'data'")
#     updates = []
#     for item in data:
#         if not isinstance(item, dict) or not {"deviceId", "order", "interval"} <= item.keys():
#             raise HTTPException(status_code=422, detail="Each data item needs deviceId, order and interval")
#         updates.append((item["order"], item["interval"], item["deviceId"]))
#     if updates:
#         try:
#             await db.execute_many(
#                 "UPDATE queue SET orderNum = %s, `interval` = %s WHERE deviceId = %s",
#                 updates,
#             )
#         except DatabaseUnavailable as exc:
#             raise HTTPException(status_code=503, detail=str(exc)) from exc
#         for update in data:
#             device = find_device(update["deviceId"])
#             if device:
#                 device["order"] = update["order"]
#                 device["interval"] = update["interval"]
#         state.devices_status.sort(
#             key=lambda item: (item.get("order", -1) == -1, item.get("order", -1))
#         )
#     return "done"

# @router.post("/action/mapCommand/", deprecated=True)
# async def map_command(command: str | None = Header(default=None)):
#     if command == "Play":
#         state.map_status = 1
#         state.map_start = int(time.time())
#         return {"result": True}
#     if command == "Stop":
#         state.map_status = 2
#         state.secs = 0
#         return {"result": True}
#     if command == "Pause":
#         if state.map_start in (None, -1):
#             return {"result": False, "command": "None"}
#         state.map_status = 3
#         return {"sec": state.map_secs, "result": True}
#     raise HTTPException(status_code=400, detail="Header 'command' must be Play, Stop or Pause")

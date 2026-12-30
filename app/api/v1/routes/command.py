from typing import Any
from fastapi import APIRouter as Router, HTTPException, Header, Request

from app.utils import broadcast, find_device

router = Router(tags=["Command"])

# @router.post("/action/commandToAll/", deprecated=True)
# async def command_to_all(request: Request, command: str | None = Header(default=None)):
#     body = {}
#     try:
#         body = await request.json()
#     except Exception:
#         pass
#     mapping = {
#         "PlayAll": "PlayAll",
#         "StopAll": "StopAll",
#         "PauseAll": "PauseAll",
#         "AutoOn": "EnablePirs",
#         "AutoOff": "DisablePirs",
#     }
#     if command == "Power":
#         if "id" not in body:
#             raise HTTPException(status_code=422, detail="Power command requires JSON field 'id'")
#         message = await broadcast("PowerOff", {"id": body["id"]})
#     elif command in mapping:
#         message = await broadcast(mapping[command])
#     else:
#         raise HTTPException(status_code=400, detail="Unsupported command header")
#     return message

# @router.post("/action/forceCommand/", deprecated=True)
# async def force_command(body: dict[str, Any], command: str | None = Header(default=None)):
#     data = body.get("data")
#     if not isinstance(data, list):
#         raise HTTPException(status_code=422, detail="Expected JSON array in 'data'")
#     mapping = {
#         "Play": "PlaySelected",
#         "Pause": "PauseSelected",
#         "Stop": "StopSelected",
#         "UsePir": "UsePirSelected",
#         "Volume": "VolumeSelected",
#     }
#     if command not in mapping and command != "None":
#         raise HTTPException(status_code=400, detail="Unsupported command header")
#     if command in {"UsePir", "Volume"}:
#         for item in data:
#             if not isinstance(item, dict) or "deviceId" not in item:
#                 continue
#             device = find_device(item["deviceId"])
#             if device:
#                 field = "usePir" if command == "UsePir" else "volume"
#                 if field in item:
#                     device[field] = item[field]
#     if command != "None":
#         await broadcast(mapping[command], {"data": data})
#     return body

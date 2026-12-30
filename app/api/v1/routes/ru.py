from fastapi import APIRouter as Router

from app.utils import broadcast

router = Router(tags=["RU Map"])

# @router.post("/ruMap/action/Start/", description="Start RU Map composition on specified clip (1, 2 or 0)")
# async def ru_map_start(clip: int = 0):
#     return await broadcast("PlayMap" if clip == 0 else f"PlayMap{clip}")

# @router.post("/ruMap/action/StopRuMap/", description="Stop RU Map composition")
# async def ru_map_stop():
#     return await broadcast("StopMap")



# @router.post("/action/PlayRuMap/", deprecated=True)
# async def play_ru_map():
#     return await broadcast("PlayMap")

# @router.post("/action/StopRuMap/", deprecated=True)
# async def stop_ru_map():
#     return await broadcast("StopMap")

# @router.post("/action/PlayRuMap1/", deprecated=True)
# async def play_ru_map_1():
#     return await broadcast("PlayMap1")

# @router.post("/action/PlayRuMap2/", deprecated=True)
# async def play_ru_map_2():
#     return await broadcast("PlayMap2")

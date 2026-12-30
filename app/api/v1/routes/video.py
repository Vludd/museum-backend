from fastapi import APIRouter as Router

from app.utils import broadcast

router = Router(tags=["Video"])

# @router.post("/action/PlayVideo/", deprecated=True)
# async def play_video():
#     return await broadcast("PlayVideo")

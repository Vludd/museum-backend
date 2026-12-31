from fastapi import APIRouter as Router

from app.utils import broadcast

router = Router(tags=["Game"])

# @router.post("/game/action/Start/")
# async def game_start():
#     return await broadcast("PlayGame")

# @router.post("/action/PlayGame/", deprecated=True)
# async def play_game():
#     return await broadcast("PlayGame")

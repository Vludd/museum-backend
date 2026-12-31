from fastapi import APIRouter as Router

from app.config import settings
from app.utils import osc_trigger

router = Router(tags=["Ballet"])

# @router.post("/ballet/action/Start")
# async def ballet_start():
#     result = osc_trigger(settings.osc_ballet_host, settings.osc_ballet_port, "/composition/columns/1/connect")
#     if settings.legacy_playbalet_duplicate:
#         osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/2/clips/1/connect")
#     return result

# @router.post("/ballet/action/Stop")
# async def ballet_stop():
#     return osc_trigger(settings.osc_ballet_host, settings.osc_ballet_port, "/composition/columns/2/connect")



# @router.post("/action/PlayBalet/", deprecated=True)
# async def play_balet():
#     result = osc_trigger(settings.osc_ballet_host, settings.osc_ballet_port, "/composition/columns/1/connect")
#     if settings.legacy_playbalet_duplicate:
#         osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/2/clips/1/connect")
#     return result

# @router.post("/action/StopBalet/", deprecated=True)
# async def stop_balet():
#     return osc_trigger(settings.osc_ballet_host, settings.osc_ballet_port, "/composition/columns/2/connect")

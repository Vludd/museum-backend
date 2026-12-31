from typing import Any
from fastapi import APIRouter as Router

from app.config import settings
from app.utils import osc_trigger, osc_set_volume, volume_body

router = Router(tags=["Bata"])

@router.post("/bata/action/Start", description="Start Bata composition on specified column (1 - 3)")
async def bata_start(column: int = 1):
    return osc_trigger(settings.osc_bata_host, settings.osc_bata_port, f"/composition/columns/{column}/connect")

@router.post("/bata/action/Stop", description="Stop Bata composition")
async def bata_stop():
    return osc_trigger(settings.osc_bata_host, settings.osc_bata_port, "/composition/columns/3/connect")

# @router.post("/bata/action/SetVolume", description="Set volume for Bata composition")
# async def bata_set_volume(body: dict[str, Any]):
#     return osc_set_volume(settings.osc_bata_host, settings.osc_bata_port, volume_body(body))



# @router.post("/action/ShowBata1/", deprecated=True)
# async def show_bata_1():
#     return osc_trigger(settings.osc_bata_host, settings.osc_bata_port, "/composition/columns/1/connect")

# @router.post("/action/ShowBata2/", deprecated=True)
# async def show_bata_2():
#     return osc_trigger(settings.osc_bata_host, settings.osc_bata_port, "/composition/columns/2/connect")

# @router.post("/action/StopBata/", deprecated=True)
# async def stop_bata():
#     return osc_trigger(settings.osc_bata_host, settings.osc_bata_port, "/composition/columns/3/connect")

# @router.post("/action/SetVolumeBata/", deprecated=True)
# async def set_volume_bata(body: dict[str, Any]):
#     return osc_set_volume(settings.osc_bata_host, settings.osc_bata_port, volume_body(body))

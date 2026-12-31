from fastapi import APIRouter as Router
from enum import IntEnum

from app.utils import broadcast

router = Router(tags=["RU Map"])

class Lang(IntEnum):
    KZ = 0
    RU = 1
    EN = 2

LANG_COMMANDS = {
    Lang.KZ: "PlayMap",
    Lang.RU: "PlayMap1",
    Lang.EN: "PlayMap2",
}

@router.post("/ruMap/action/Start", description="Start RU Map composition: 0=Kazakh, 1=Russian, 2=English")
async def ru_map_start(lang: Lang):
    return await broadcast(LANG_COMMANDS[lang])

@router.post("/ruMap/action/Stop", description="Stop RU Map composition")
async def ru_map_stop():
    return await broadcast("StopMap")

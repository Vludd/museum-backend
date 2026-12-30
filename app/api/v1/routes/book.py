from fastapi import APIRouter as Router

from app.config import settings
from app.utils import osc_trigger

router = Router(tags=["Book"])


# @router.post("/action/BookOff/", deprecated=True)
# async def book_off():
#     return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/2/clips/2/connect")

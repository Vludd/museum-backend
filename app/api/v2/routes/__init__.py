from fastapi import APIRouter as Router

from app.api.v2.routes.system import router as system_router
from app.api.v2.routes.devices import router as devices_router
from app.api.v2.routes.playback import router as playback_router
from app.api.v2.routes.queues import router as queues_router

router = Router()

router.include_router(system_router)
router.include_router(devices_router)
router.include_router(playback_router)
router.include_router(queues_router)
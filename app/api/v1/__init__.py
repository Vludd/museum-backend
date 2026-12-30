from fastapi import APIRouter as Router

from app.api.v1.routes.ballet import router as ballet_router
from app.api.v1.routes.bata import router as bata_router
from app.api.v1.routes.book import router as book_router
from app.api.v1.routes.command import router as command_router
from app.api.v1.routes.cube import router as cube_router
from app.api.v1.routes.devices import router as devices_router
from app.api.v1.routes.game import router as game_router
from app.api.v1.routes.map import router as map_router
from app.api.v1.routes.movie import router as movie_router
from app.api.v1.routes.ru import router as ru_router
from app.api.v1.routes.system import router as system_router
from app.api.v1.routes.time_corridor import router as time_corridor_router
from app.api.v1.routes.video import router as video_router

router = Router()

router.include_router(ballet_router)
router.include_router(bata_router)
router.include_router(book_router)
router.include_router(command_router)
router.include_router(cube_router)
router.include_router(devices_router)
router.include_router(game_router)
router.include_router(map_router)
router.include_router(movie_router)
router.include_router(ru_router)
router.include_router(system_router)
router.include_router(time_corridor_router)
router.include_router(video_router)

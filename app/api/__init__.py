from fastapi import APIRouter as Router

from app.api.v1 import router as v1_router
from app.api.v2 import router as v2_router

router = Router()
router.include_router(v1_router, prefix="/v1")
# router.include_router(v2_router, prefix="/v2")

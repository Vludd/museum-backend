from fastapi import APIRouter as Router

router = Router(tags=["System"])

# @router.get("/system/info/", name="System Info")
# async def info():
#     return {"data": "IN DEV"}

# @router.get("/system/status/", name="System Status")
# async def status():
#     return {"data": "IN DEV"}

# @router.get("/system/diagnostics/", name="System Diagnostics")
# async def diagnostics():
#     return {"data": "IN DEV"}

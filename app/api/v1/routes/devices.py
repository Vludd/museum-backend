from fastapi import APIRouter as Router

from app.data import state

router = Router(tags=["Devices"])

# @router.get("/devices/", name="Get Devices")
# async def devices_status():
#     return {"data": state.devices_status}


# @router.get("/action/getDevices/", name="Get Devices", deprecated=True)
# async def get_devices():
#     return {"data": state.devices_status}

# @router.get("/action/getStatus/", name="Get Status", deprecated=True)
# async def get_status():
#     return {"data": state.devices_status}

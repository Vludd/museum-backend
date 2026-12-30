from typing import Any
from fastapi import APIRouter as Router, HTTPException
from fastapi.responses import JSONResponse

from app.api.v1.models.time_corridor import (
    SetVolumeData, 
    SetVolumeRequest, 
    SetVolumeResponse, 
    StartData, 
    StartRequest,
    StartResponse,
    GetVolumeResponse,
    VolumeData
)
from app.config import settings
from app.services.resolume_service import ResolumeAPIError, ResolumeAPITimeout, get_volume
from app.utils import osc_trigger, osc_set_volume, volume_body

router = Router(tags=["Time Corridor"])

@router.post(
    "/timeCorridor/action/Start/",
    description="Select Time Corridor state: column 3 is Idle state. Columns 1-2 start column of compositions.",
    response_model=StartResponse,
    responses={502: {"model": StartResponse}},
)
async def time_corridor_start(body: StartRequest) -> StartResponse | JSONResponse:
    try:
        data = osc_trigger(
            settings.osc_korvrem_host, 
            settings.osc_korvrem_port, 
            f"/composition/columns/{body.column}/connect"
        )
        return StartResponse(
            success=True,
            data=StartData.model_validate(data),
            error=None,
        )
    except HTTPException as exc:
        if exc.status_code == 422:
            raise
        return JSONResponse(
            status_code=exc.status_code,
            content=StartResponse(
                success=False,
                data=None,
                error=str(exc.detail),
            ).model_dump(),
        )

@router.post(
    "/timeCorridor/action/SetVolume",
    description="Set volume for Time Corridor composition",
    response_model=SetVolumeResponse,
    responses={502: {"model": SetVolumeResponse}},
)
async def time_corridor_set_volume(body: SetVolumeRequest) -> SetVolumeResponse | JSONResponse:
    try:
        data = osc_set_volume(
            settings.osc_korvrem_host, 
            settings.osc_korvrem_port, 
            volume_body(body.model_dump())
        )
        return SetVolumeResponse(
            success=True,
            data=SetVolumeData.model_validate(data),
            error=None,
        )
    except HTTPException as exc:
        if exc.status_code == 422:
            raise
        return JSONResponse(
            status_code=exc.status_code,
            content=SetVolumeResponse(
                success=False,
                data=None,
                error=str(exc.detail),
            ).model_dump(),
        )

# @router.get(
#     "/timeCorridor/volume",
#     description="Retrieve current volume from Resolume Arena",
#     response_model=GetVolumeResponse,
#     responses={
#         502: {"model": GetVolumeResponse},
#         504: {"model": GetVolumeResponse},
#     },
# )
# async def time_corridor_get_volume() -> GetVolumeResponse | JSONResponse:
#     try:
#         return GetVolumeResponse(
#             success=True,
#             data=VolumeData.model_validate(
#                 await get_volume(
#                     settings.resolume_time_corridor_host,
#                     settings.resolume_api_port,
#                     settings.resolume_api_timeout,
#                 )
#             ),
#             error=None,
#         )

#     except ResolumeAPITimeout as exc:
#         return JSONResponse(
#             status_code=504,
#             content=GetVolumeResponse(
#                 success=False,
#                 data=None,
#                 error=str(exc),
#             ).model_dump(),
#         )

#     except ResolumeAPIError as exc:
#         return JSONResponse(
#             status_code=502,
#             content=GetVolumeResponse(
#                 success=False,
#                 data=None,
#                 error=str(exc),
#             ).model_dump(),
#         )


# ===== DEPRECATED BELOW =====
# @router.post("/action/ShowKorVrem1/", deprecated=True)
# async def show_korvrem_1():
#     return osc_trigger(settings.osc_korvrem_host, settings.osc_korvrem_port, "/composition/columns/1/connect")

# @router.post("/action/ShowKorVrem2/", deprecated=True)
# async def show_korvrem_2():
#     return osc_trigger(settings.osc_korvrem_host, settings.osc_korvrem_port, "/composition/columns/2/connect")

# @router.post("/action/StopKorVrem/", deprecated=True)
# async def stop_korvrem():
#     return osc_trigger(settings.osc_korvrem_host, settings.osc_korvrem_port, "/composition/columns/3/connect")

# @router.post("/action/SetVolumeKorVrem/", deprecated=True)
# async def set_volume_korvrem(body: dict[str, Any]):
#     return osc_set_volume(settings.osc_korvrem_host, settings.osc_korvrem_port, volume_body(body))
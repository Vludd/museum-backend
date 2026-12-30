from typing import Any
from fastapi import APIRouter as Router, HTTPException

from fastapi.responses import JSONResponse

from app.services.resolume_service import (
    get_volume,
    ResolumeAPIError,
    ResolumeAPITimeout,
)

from app.api.v1.models.cube import (
    SetVolumeRequest,
    StartRequest,
    StartResponse,
    StartData,
    GetVolumeResponse,
    SetVolumeResponse,
    SetVolumeData,
    VolumeData
)
from app.config import settings
from app.utils import osc_trigger, osc_set_volume, volume_body

router = Router(tags=["Cube"])

@router.post(
    "/cube/action/Start/",
    description="Select Cube state: column 1 is Idle; columns 2-4 start their compositions.",
    response_model=StartResponse,
    responses={502: {"model": StartResponse}},
)
async def cube_start(body: StartRequest) -> StartResponse | JSONResponse:
    try:
        data = osc_trigger(
            settings.osc_big_kino_host, 
            settings.osc_big_kino_port, 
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
    "/cube/action/SetVolume",
    description="Set volume for Cube composition",
    response_model=SetVolumeResponse,
    responses={502: {"model": SetVolumeResponse}},
)
async def cube_set_volume(body: SetVolumeRequest) -> SetVolumeResponse | JSONResponse:
    try:
        data = osc_set_volume(
            settings.osc_big_kino_volume_host, 
            settings.osc_big_kino_volume_port, 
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


@router.get(
    "/cube/volume",
    description="Retrieve current volume from Resolume Arena",
    response_model=GetVolumeResponse,
    responses={
        502: {"model": GetVolumeResponse},
        504: {"model": GetVolumeResponse},
    },
)
async def cube_get_volume() -> GetVolumeResponse | JSONResponse:
    try:
        return GetVolumeResponse(
            success=True,
            data=VolumeData.model_validate(await get_volume(
                settings.resolume_cube_host,
                settings.resolume_api_port,
                settings.resolume_api_timeout,
            )),
            error=None,
        )

    except ResolumeAPITimeout as exc:
        return JSONResponse(
            status_code=504,
            content=GetVolumeResponse(
                success=False,
                data=None,
                error=str(exc),
            ).model_dump(),
        )

    except ResolumeAPIError as exc:
        return JSONResponse(
            status_code=502,
            content=GetVolumeResponse(
                success=False,
                data=None,
                error=str(exc),
            ).model_dump(),
        )


# ===== DEPRECATED ROUTES BELOW =====
# @router.post("/action/PlayBigKino1/", deprecated=True)
# async def play_big_kino_1():
#     return osc_trigger(settings.osc_big_kino_host, settings.osc_big_kino_port, "/composition/columns/1/connect")

# @router.post("/action/PlayBigKino2/", deprecated=True)
# async def play_big_kino_2():
#     return osc_trigger(settings.osc_big_kino_host, settings.osc_big_kino_port, "/composition/columns/2/connect")

# @router.post("/action/PlayBigKino3/", deprecated=True)
# async def play_big_kino_3():
#     return osc_trigger(settings.osc_big_kino_host, settings.osc_big_kino_port, "/composition/columns/3/connect")

# @router.post("/action/StopBigKino/", deprecated=True)
# async def stop_big_kino():
#     return osc_trigger(settings.osc_big_kino_host, settings.osc_big_kino_port, "/composition/columns/4/connect")

# @router.post("/action/SetVolumeBigKino/", deprecated=True)
# async def set_volume_big(body: dict[str, Any]):
#     return osc_set_volume(settings.osc_big_kino_volume_host, settings.osc_big_kino_volume_port, volume_body(body))

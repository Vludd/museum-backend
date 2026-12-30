from typing import Any
from fastapi import APIRouter as Router, HTTPException
from fastapi.responses import JSONResponse

from app.config import settings
from app.services.resolume_service import ResolumeAPIError, ResolumeAPITimeout, get_volume
from app.utils import osc_trigger, osc_set_volume, volume_body

from app.api.v1.models.movie import (
    GetVolumeResponse,
    SetVolumeData,
    SetVolumeRequest,
    SetVolumeResponse,
    StartResponse,
    StartRequest,
    StartData,
    VolumeData,
)

router = Router(tags=["Movie"])

@router.post(
    "/movie/action/Start/",
    description="Select Movie state: clip 4 is Idle; clips 1-3 start clips of composition.",
    response_model=StartResponse,
    responses={502: {"model": StartResponse}},
)
async def movie_start(body: StartRequest) -> StartResponse | JSONResponse:
    try:
        data = osc_trigger(
            settings.osc_book_small_host, 
            settings.osc_book_small_port, 
            f"/composition/layers/1/clips/{body.clip}/connect"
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
    "/movie/action/SetVolume",
    description="Set volume for Movie composition",
    response_model=SetVolumeResponse,
    responses={502: {"model": SetVolumeResponse}},
)
async def movie_set_volume(body: SetVolumeRequest) -> SetVolumeResponse | JSONResponse:
    try:
        data = osc_set_volume(
            settings.osc_book_small_host, 
            settings.osc_book_small_port, 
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
    "/movie/volume",
    description="Retrieve current volume from Resolume Arena",
    response_model=GetVolumeResponse,
    responses={
        502: {"model": GetVolumeResponse},
        504: {"model": GetVolumeResponse},
    },
)
async def movie_get_volume() -> GetVolumeResponse | JSONResponse:
    try:
        return GetVolumeResponse(
            success=True,
            data=VolumeData.model_validate(await get_volume(
                settings.resolume_movie_host,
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


# ===== DEPRECATED BELOW =====
# @router.post("/action/PlaySmallKino1/", deprecated=True)
# async def play_small_1():
#     return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/1/clips/1/connect")

# @router.post("/action/PlaySmallKino2/", deprecated=True)
# async def play_small_2():
#     return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/1/clips/2/connect")

# @router.post("/action/PlaySmallKino3/", deprecated=True)
# async def play_small_3():
#     return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/1/clips/3/connect")

# @router.post("/action/StopSmallKino/", deprecated=True)
# async def stop_small():
#     return osc_trigger(settings.osc_book_small_host, settings.osc_book_small_port, "/composition/layers/1/clips/4/connect")

# @router.post("/action/SetVolumeSmallKino/", deprecated=True)
# async def set_volume_small(body: dict[str, Any]):
#     return osc_set_volume(settings.osc_book_small_host, settings.osc_book_small_port, volume_body(body))
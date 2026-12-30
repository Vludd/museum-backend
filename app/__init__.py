from __future__ import annotations
import asyncio
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import db, DatabaseUnavailable
from app.data import state

from app.api import router as api_router
from app.api.v1.websocket import router as websocket_router
from app.legacy import router as legacy_router
from app.logger import logger

_background_task: asyncio.Task | None = None

async def _maintenance_loop() -> None:
    """Mirror the 1-second progress tick and 120-second stale-device check."""
    tick = 0
    while True:
        await asyncio.sleep(1)
        tick += 1
        for device in state.devices_status:
            if device.get("status") == 0 or not device.get("isPlay"):
                continue
            device["progress"] = int(device.get("progress") or 0) + 1
            duration = int(device.get("duration") or 0)
            if duration > 0 and device["progress"] >= duration:
                # The Node-RED Function has a typo ('progess'); this port resets
                # the intended field rather than preserving a stuck progress value.
                device["progress"] = 0
                device["isPlay"] = False
        if tick % 120 == 0:
            now = int(time.time())
            for device in state.devices_status:
                if device.get("status") == 1:
                    last = int(device.get("lastConnectTime") or 0)
                    if last == 0 or now - last > 120:
                        device["status"] = 0

app = FastAPI(
    title="Museum Control API",
    version="0.1.0",
    description="Python port of the supplied Node-RED flows. Hardware execution is not acknowledged by HTTP.",
)

app.include_router(api_router, prefix="/api")
app.include_router(legacy_router)
app.include_router(websocket_router)

@app.middleware("http")
async def api_key_middleware(request: Request, call_next):
    # The original MuseumAdmin tablet cannot attach x-api-key. Keep the
    # unversioned /action/* compatibility API reachable like the old Node-RED
    # service. Restrict these routes to the trusted equipment network/firewall.
    is_legacy_request = request.url.path.startswith("/action/")
    public_paths = {"/health", "/openapi.json", "/docs", "/redoc"}
    if settings.api_key and not is_legacy_request and request.url.path not in public_paths:
        if request.headers.get("x-api-key") != settings.api_key:
            return JSONResponse(status_code=401, content={"detail": "Invalid or missing API key"})
    return await call_next(request)

@app.on_event("startup")
async def startup() -> None:
    global _background_task
    _background_task = asyncio.create_task(_maintenance_loop())
    if settings.mysql_enabled:
        try:
            state.devices_status = await db.load_devices_status()
            logger.info("Loaded %d devices from MySQL", len(state.devices_status))
        except DatabaseUnavailable as exc:
            logger.error("MySQL initialization failed: %s", exc)
    else:
        logger.warning("MySQL is not configured; starting with an empty device list")

@app.on_event("shutdown")
async def shutdown() -> None:
    global _background_task
    if _background_task:
        _background_task.cancel()
        try:
            await _background_task
        except asyncio.CancelledError:
            pass
        _background_task = None
        
@app.exception_handler(DatabaseUnavailable)
async def database_error_handler(request: Request, exc: DatabaseUnavailable):
    return JSONResponse(status_code=503, content={"detail": str(exc)})

@app.get("/health", name="Health Check", tags=["Health"], description="Check service health and database configuration")
async def health():
    return {
        "status": "ok",
        "databaseConfigured": settings.mysql_enabled,
        "deviceCount": len(state.devices_status),
        "websocketClients": len(state.clients),
    }


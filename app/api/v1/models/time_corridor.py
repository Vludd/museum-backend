from pydantic import BaseModel, Field

class SetVolumeRequest(BaseModel):
    value: float = Field(ge=0.0, le=1.0)
    
class StartRequest(BaseModel):
    column: int = Field(
        ge=1,
        le=4,
        description="Column 3 = idle state; columns 1-2 = corresponding columns of composition.",
    )

class SetVolumeData(BaseModel):
    type: str
    value: float

class VolumeData(BaseModel):
    value: float
    min: float
    max: float
    unit: str
    source: str
    
class StartData(BaseModel):
    type: str
    value: float

class StartResponse(BaseModel):
    success: bool
    data: StartData | None
    error: str | None

class SetVolumeResponse(BaseModel):
    success: bool
    data: SetVolumeData | None
    error: str | None
    
class GetVolumeResponse(BaseModel):
    success: bool
    data: VolumeData | None
    error: str | None
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.core.enums import AREA_UNIT, PlotStatus


class PlotOut(BaseModel):
    id: int
    code: str
    name: str
    areaSqm: float = Field(..., validation_alias="area_sqm", description="地块面积，单位平方米")
    areaUnit: str = AREA_UNIT
    soilType: str = Field(..., validation_alias="soil_type")
    sunlight: str
    status: PlotStatus

    model_config = {"from_attributes": True, "populate_by_name": True}


class AdoptionRequest(BaseModel):
    residentName: str = Field(..., min_length=1, max_length=80)
    contact: Optional[str] = Field(default=None, max_length=80)
    note: Optional[str] = Field(default=None, max_length=255)

    @field_validator("residentName")
    @classmethod
    def _strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("residentName 不能为空")
        return cleaned


class AdoptionResult(BaseModel):
    adoptionId: int
    plot: PlotOut
    message: str

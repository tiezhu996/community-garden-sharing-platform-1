from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class PlotBase(BaseModel):
    code: str
    name: str
    area_sqm: float = Field(gt=0)
    soil_type: str
    sunlight: str
    status: str = "available"
    description: Optional[str] = None


class PlotCreate(PlotBase):
    pass


class PlotResponse(PlotBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime


class PlotListResponse(BaseModel):
    items: list[PlotResponse]
    total: int
    filter_status: Optional[str] = None


class ApplicationCreate(BaseModel):
    applicant_name: str = Field(min_length=1, max_length=50)
    applicant_phone: str = Field(min_length=1, max_length=20)
    intended_crops: Optional[str] = Field(default=None, max_length=500)
    remark: Optional[str] = Field(default=None, max_length=500)


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    plot_id: int
    applicant_name: str
    applicant_phone: str
    intended_crops: Optional[str]
    remark: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime


class OverviewStats(BaseModel):
    total: int
    available: int
    locked: int
    adopted: int


class ApiError(BaseModel):
    detail: str
    code: str

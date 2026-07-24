from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict, field_validator

PLOT_STATUSES = {"available", "locked", "adopted"}
APPLICATION_STATUSES = {"pending", "approved", "rejected"}

PLOT_STATUS_LABELS = {
    "available": "空闲",
    "locked": "已锁定",
    "adopted": "已认养",
}

APPLICATION_STATUS_LABELS = {
    "pending": "待审核",
    "approved": "已通过",
    "rejected": "已驳回",
}


class PlotBase(BaseModel):
    code: str
    name: str
    area_sqm: Decimal = Field(..., gt=0)
    soil_type: str
    sunlight: str
    status: str = "available"
    location_desc: Optional[str] = None

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in PLOT_STATUSES:
            raise ValueError(f"status must be one of {PLOT_STATUSES}")
        return v


class PlotOut(PlotBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    status_label: Optional[str] = None


class PlotListResponse(BaseModel):
    items: List[PlotOut]
    total: int
    filters: dict


class ApplicationCreate(BaseModel):
    applicant_name: str = Field(..., min_length=1, max_length=80)
    applicant_phone: str = Field(..., min_length=5, max_length=40)
    intended_crops: Optional[str] = Field(None, max_length=200)
    remark: Optional[str] = Field(None, max_length=500)

    @field_validator("applicant_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("applicant_name must not be blank")
        return v

    @field_validator("applicant_phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("applicant_phone must not be blank")
        return v


class ReviewLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    plot_id: int
    action: str
    reviewer_name: str
    review_comment: Optional[str] = None
    from_status: Optional[str] = None
    to_status: Optional[str] = None
    created_at: Optional[datetime] = None


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_no: str
    plot_id: int
    applicant_name: str
    applicant_phone: str
    intended_crops: Optional[str] = None
    remark: Optional[str] = None
    status: str
    reviewer_name: Optional[str] = None
    review_comment: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    status_label: Optional[str] = None
    plot: Optional[PlotOut] = None
    review_logs: Optional[List[ReviewLogOut]] = None


class ApplicationSubmitResponse(BaseModel):
    success: bool
    message: str
    application: Optional[ApplicationOut] = None
    plot: Optional[PlotOut] = None


class ApplicationListResponse(BaseModel):
    items: List[ApplicationOut]
    total: int
    page: int
    page_size: int
    filters: dict


class ApplicationReviewRequest(BaseModel):
    action: str = Field(..., description="approve or reject")
    reviewer_name: str = Field(..., min_length=1, max_length=80)
    review_comment: Optional[str] = Field(None, max_length=500)

    @field_validator("action")
    @classmethod
    def validate_action(cls, v: str) -> str:
        v = v.strip().lower()
        if v not in ("approve", "reject"):
            raise ValueError("action must be 'approve' or 'reject'")
        return v

    @field_validator("reviewer_name")
    @classmethod
    def validate_reviewer(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("reviewer_name must not be blank")
        return v


class ApplicationReviewResponse(BaseModel):
    success: bool
    message: str
    application: Optional[ApplicationOut] = None
    plot: Optional[PlotOut] = None

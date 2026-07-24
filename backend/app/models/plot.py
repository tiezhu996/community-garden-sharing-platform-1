from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


def _utcnow():
    return datetime.now(timezone.utc)


class Plot(Base):
    __tablename__ = "plots"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    area_sqm = Column(Float, nullable=False)
    soil_type = Column(String(50), nullable=False)
    sunlight = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False, default="available", index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    applications = relationship("PlotApplication", back_populates="plot")


class PlotApplication(Base):
    __tablename__ = "plot_applications"
    __table_args__ = (
        UniqueConstraint("plot_id", "applicant_name", "applicant_phone", name="uq_plot_applicant"),
    )

    id = Column(Integer, primary_key=True, index=True)
    plot_id = Column(Integer, ForeignKey("plots.id"), nullable=False, index=True)
    applicant_name = Column(String(50), nullable=False)
    applicant_phone = Column(String(20), nullable=False)
    intended_crops = Column(Text, nullable=True)
    remark = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="pending")
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    plot = relationship("Plot", back_populates="applications")

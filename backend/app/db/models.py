from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from app.db.session import Base


class Plot(Base):
    __tablename__ = "plots"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(40), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    area_sqm = Column(Numeric(10, 2), nullable=False)
    soil_type = Column(String(60), nullable=False)
    sunlight = Column(String(60), nullable=False)
    status = Column(String(20), nullable=False, default="available", index=True)
    location_desc = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    applications = relationship("PlotApplication", back_populates="plot", cascade="all, delete-orphan")
    review_logs = relationship("PlotReviewLog", back_populates="plot", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("status IN ('available', 'locked', 'adopted')", name="plots_status_check"),
        CheckConstraint("area_sqm > 0", name="plots_area_positive"),
    )


class PlotApplication(Base):
    __tablename__ = "plot_applications"

    id = Column(Integer, primary_key=True, index=True)
    application_no = Column(String(40), unique=True, nullable=False, index=True)
    plot_id = Column(Integer, ForeignKey("plots.id", ondelete="CASCADE"), nullable=False, index=True)
    applicant_name = Column(String(80), nullable=False)
    applicant_phone = Column(String(40), nullable=False)
    intended_crops = Column(String(200))
    remark = Column(String(500))
    status = Column(String(20), nullable=False, default="pending", index=True)
    reviewer_name = Column(String(80))
    review_comment = Column(String(500))
    reviewed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    plot = relationship("Plot", back_populates="applications")
    review_logs_list = relationship("PlotReviewLog", backref="application", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("status IN ('pending', 'approved', 'rejected')", name="applications_status_check"),
        UniqueConstraint("plot_id", "applicant_name", "applicant_phone", name="applications_uniqueness"),
        Index("idx_applications_plot_id", "plot_id"),
        Index("idx_applications_status", "status"),
    )


class PlotReviewLog(Base):
    __tablename__ = "plot_review_logs"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("plot_applications.id", ondelete="CASCADE"), nullable=False, index=True)
    plot_id = Column(Integer, ForeignKey("plots.id", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(String(20), nullable=False)
    reviewer_name = Column(String(80), nullable=False)
    review_comment = Column(String(500))
    from_status = Column(String(20))
    to_status = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)

    plot = relationship("Plot", back_populates="review_logs")

    __table_args__ = (
        CheckConstraint("action IN ('approve', 'reject')", name="review_logs_action_check"),
    )

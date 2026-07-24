from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.enums import PLOT_STATUS_VALUES, PlotStatus


class Plot(Base):
    """菜园地块。面积单位统一为平方米。"""

    __tablename__ = "plots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    area_sqm: Mapped[float] = mapped_column(Float, nullable=False)
    soil_type: Mapped[str] = mapped_column(String(60), nullable=False)
    sunlight: Mapped[str] = mapped_column(String(60), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=PlotStatus.AVAILABLE.value
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    adoptions: Mapped[list["PlotAdoption"]] = relationship(
        back_populates="plot", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint("area_sqm > 0", name="ck_plots_area_positive"),
        CheckConstraint(
            "status in ('%s')" % "','".join(PLOT_STATUS_VALUES),
            name="ck_plots_status",
        ),
    )


class PlotAdoption(Base):
    """地块认养申请记录。同一地块不能被同一居民重复申请。"""

    __tablename__ = "plot_adoptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plot_id: Mapped[int] = mapped_column(
        ForeignKey("plots.id", ondelete="CASCADE"), nullable=False
    )
    resident_name: Mapped[str] = mapped_column(String(80), nullable=False)
    contact: Mapped[str] = mapped_column(String(80), nullable=True)
    note: Mapped[str] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    plot: Mapped["Plot"] = relationship(back_populates="adoptions")

    __table_args__ = (
        UniqueConstraint(
            "plot_id", "resident_name", name="uq_plot_adoption_resident"
        ),
    )

from sqlalchemy.orm import Session
from sqlalchemy import func, update
from app.models.plot import Plot, PlotApplication
from app.schemas.plot import PlotCreate, ApplicationCreate
from app.core.constants import (
    PLOT_STATUSES,
    PLOT_STATUS_AVAILABLE,
    PLOT_STATUS_LOCKED,
    PLOT_STATUS_ADOPTED,
    APPLICATION_STATUS_PENDING,
)


class PlotNotFoundError(Exception):
    pass


class PlotNotAvailableError(Exception):
    pass


class DuplicateApplicationError(Exception):
    pass


def _validate_status(status: str | None) -> str | None:
    if status is None:
        return None
    if status not in PLOT_STATUSES:
        raise ValueError(f"Invalid plot status: {status}")
    return status


def list_plots(db: Session, status: str | None = None) -> tuple[list[Plot], int, str | None]:
    status = _validate_status(status)
    query = db.query(Plot)
    if status:
        query = query.filter(Plot.status == status)
    items = query.order_by(Plot.id).all()
    total = len(items)
    return items, total, status


def get_plot(db: Session, plot_id: int) -> Plot:
    plot = db.query(Plot).filter(Plot.id == plot_id).first()
    if not plot:
        raise PlotNotFoundError(f"Plot {plot_id} not found")
    return plot


def get_overview_stats(db: Session) -> dict:
    rows = db.query(Plot.status, func.count(Plot.id)).group_by(Plot.status).all()
    stats = {"total": 0, "available": 0, "locked": 0, "adopted": 0}
    for status, count in rows:
        stats[status] = count
        stats["total"] += count
    return stats


def apply_for_plot(db: Session, plot_id: int, application_data: ApplicationCreate) -> PlotApplication:
    plot = db.query(Plot).filter(Plot.id == plot_id).first()
    if not plot:
        raise PlotNotFoundError(f"Plot {plot_id} not found")

    existing = (
        db.query(PlotApplication)
        .filter(
            PlotApplication.plot_id == plot_id,
            PlotApplication.applicant_name == application_data.applicant_name,
            PlotApplication.applicant_phone == application_data.applicant_phone,
        )
        .first()
    )
    if existing:
        raise DuplicateApplicationError(
            f"Applicant {application_data.applicant_name} has already applied for plot {plot.code}"
        )

    result = db.execute(
        update(Plot)
        .where(Plot.id == plot_id, Plot.status == PLOT_STATUS_AVAILABLE)
        .values(status=PLOT_STATUS_LOCKED)
    )
    db.flush()

    if result.rowcount == 0:
        db.rollback()
        refreshed = db.query(Plot).filter(Plot.id == plot_id).first()
        current_status = refreshed.status if refreshed else "unknown"
        raise PlotNotAvailableError(
            f"Plot {plot.code} is currently {current_status}, application not accepted"
        )

    application = PlotApplication(
        plot_id=plot_id,
        applicant_name=application_data.applicant_name,
        applicant_phone=application_data.applicant_phone,
        intended_crops=application_data.intended_crops,
        remark=application_data.remark,
        status=APPLICATION_STATUS_PENDING,
    )
    db.add(application)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(application)
    return application


def seed_plots(db: Session):
    existing = db.query(Plot).count()
    if existing > 0:
        return

    seed_data = [
        {"code": "A-01", "name": "阳光1号", "area_sqm": 12.5, "soil_type": "壤土", "sunlight": "全日照", "status": PLOT_STATUS_AVAILABLE, "description": "靠近灌溉口，排水良好，适合叶菜类种植。"},
        {"code": "A-02", "name": "阳光2号", "area_sqm": 15.0, "soil_type": "沙壤土", "sunlight": "全日照", "status": PLOT_STATUS_AVAILABLE, "description": "日照充足，适合番茄、辣椒等喜阳作物。"},
        {"code": "A-03", "name": "绿荫1号", "area_sqm": 10.0, "soil_type": "黏壤土", "sunlight": "半日照", "status": PLOT_STATUS_LOCKED, "description": "部分遮阴，适合耐阴蔬菜如生菜、菠菜。"},
        {"code": "B-01", "name": "沃土1号", "area_sqm": 20.0, "soil_type": "腐殖土", "sunlight": "全日照", "status": PLOT_STATUS_ADOPTED, "description": "土壤肥沃，已被认养，种植有机蔬菜。"},
        {"code": "B-02", "name": "沃土2号", "area_sqm": 18.5, "soil_type": "壤土", "sunlight": "全日照", "status": PLOT_STATUS_AVAILABLE, "description": "面积较大，适合家庭联合认养。"},
        {"code": "B-03", "name": "清风1号", "area_sqm": 8.0, "soil_type": "沙壤土", "sunlight": "半日照", "status": PLOT_STATUS_ADOPTED, "description": "通风好，适合香草类植物。"},
        {"code": "C-01", "name": "雨露1号", "area_sqm": 14.0, "soil_type": "壤土", "sunlight": "半日照", "status": PLOT_STATUS_AVAILABLE, "description": "靠近水源，浇水便利。"},
        {"code": "C-02", "name": "雨露2号", "area_sqm": 11.0, "soil_type": "黏壤土", "sunlight": "全日照", "status": PLOT_STATUS_LOCKED, "description": "土地平整，适合根茎类作物。"},
    ]

    for data in seed_data:
        plot = Plot(**data)
        db.add(plot)
    db.commit()

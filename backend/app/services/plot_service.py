from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.enums import PLOT_STATUS_VALUES, PlotStatus
from app.core.errors import AppError, ERROR_MESSAGES
from app.models import Plot, PlotAdoption

# 初始化种子数据：面积单位为平方米，覆盖三种状态便于筛选演示。
SEED_PLOTS = [
    {
        "code": "A-01",
        "name": "向阳一号地",
        "area_sqm": 25.0,
        "soil_type": "壤土",
        "sunlight": "全日照",
        "status": PlotStatus.AVAILABLE.value,
    },
    {
        "code": "A-02",
        "name": "向阳二号地",
        "area_sqm": 18.5,
        "soil_type": "砂壤土",
        "sunlight": "全日照",
        "status": PlotStatus.AVAILABLE.value,
    },
    {
        "code": "B-01",
        "name": "溪畔一号地",
        "area_sqm": 32.0,
        "soil_type": "黏土",
        "sunlight": "半日照",
        "status": PlotStatus.LOCKED.value,
    },
    {
        "code": "B-02",
        "name": "溪畔二号地",
        "area_sqm": 20.0,
        "soil_type": "壤土",
        "sunlight": "半日照",
        "status": PlotStatus.ADOPTED.value,
    },
    {
        "code": "C-01",
        "name": "林荫一号地",
        "area_sqm": 15.0,
        "soil_type": "腐殖土",
        "sunlight": "散射光",
        "status": PlotStatus.AVAILABLE.value,
    },
]


def seed_plots(db: Session) -> None:
    """首次启动时写入种子地块（幂等，已有数据则跳过）。"""
    existing = db.scalar(select(Plot).limit(1))
    if existing is not None:
        return
    db.add_all([Plot(**item) for item in SEED_PLOTS])
    db.commit()


def normalize_status_filter(status: Optional[str]) -> Optional[str]:
    if status is None or status == "":
        return None
    if status not in PLOT_STATUS_VALUES:
        raise AppError(
            ERROR_MESSAGES["invalid_status_filter"],
            status_code=400,
            code="invalid_status_filter",
        )
    return status


def list_plots(db: Session, status: Optional[str] = None) -> list[Plot]:
    normalized = normalize_status_filter(status)
    stmt = select(Plot).order_by(Plot.code)
    if normalized is not None:
        stmt = stmt.where(Plot.status == normalized)
    return list(db.scalars(stmt).all())


def get_plot(db: Session, plot_id: int) -> Plot:
    plot = db.get(Plot, plot_id)
    if plot is None:
        raise AppError(
            ERROR_MESSAGES["plot_not_found"], status_code=404, code="plot_not_found"
        )
    return plot


def adopt_plot(
    db: Session,
    plot_id: int,
    resident_name: str,
    contact: Optional[str] = None,
    note: Optional[str] = None,
) -> tuple[PlotAdoption, Plot]:
    """提交地块认养申请。

    状态流转：available -> locked（提交申请后先进入锁定态，不直接变为已认养）。

    并发安全：使用带条件的原子 UPDATE（WHERE status='available'）抢占地块，
    只有 rowcount==1 的那个请求获得锁定权，其余并发请求得到 0 行、判定为不可认养，
    从而保证同一地块并发申请时仅一个申请生效。整个操作在单个事务内完成，
    锁定与写入认养记录同时提交，失败则一起回滚。
    """
    plot = get_plot(db, plot_id)

    if plot.status != PlotStatus.AVAILABLE.value:
        raise AppError(
            ERROR_MESSAGES["plot_not_available"],
            status_code=409,
            code="plot_not_available",
        )

    duplicate = db.scalar(
        select(PlotAdoption).where(
            PlotAdoption.plot_id == plot_id,
            PlotAdoption.resident_name == resident_name,
        )
    )
    if duplicate is not None:
        raise AppError(
            ERROR_MESSAGES["already_adopted"], status_code=409, code="already_adopted"
        )

    # 原子抢占：仅当地块仍为 available 时才置为 locked。
    result = db.execute(
        update(Plot)
        .where(Plot.id == plot_id, Plot.status == PlotStatus.AVAILABLE.value)
        .values(status=PlotStatus.LOCKED.value)
    )
    if result.rowcount == 0:
        # 并发竞争失败：其他申请已抢先锁定该地块。
        db.rollback()
        raise AppError(
            ERROR_MESSAGES["plot_not_available"],
            status_code=409,
            code="plot_not_available",
        )

    adoption = PlotAdoption(
        plot_id=plot_id,
        resident_name=resident_name,
        contact=contact,
        note=note,
    )
    db.add(adoption)
    try:
        db.commit()
    except IntegrityError:
        # 唯一约束兜底，防止同一居民对同一地块重复申请写入。
        db.rollback()
        raise AppError(
            ERROR_MESSAGES["already_adopted"], status_code=409, code="already_adopted"
        )
    db.refresh(adoption)
    plot = get_plot(db, plot_id)
    return adoption, plot

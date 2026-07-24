from datetime import datetime
from typing import Optional, List
from sqlalchemy import update, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.db.models import Plot, PlotApplication, PlotReviewLog
from app.schemas.plot import (
    PlotOut, PlotListResponse, ApplicationCreate, ApplicationOut,
    ApplicationSubmitResponse, ApplicationListResponse,
    ApplicationReviewRequest, ApplicationReviewResponse,
    ReviewLogOut, PLOT_STATUS_LABELS, APPLICATION_STATUS_LABELS,
)
from app.core.constants import (
    PLOT_STATUS_AVAILABLE, PLOT_STATUS_LOCKED, PLOT_STATUS_ADOPTED,
    PLOT_STATUS_VALUES, APPLICATION_STATUS_PENDING, APPLICATION_STATUS_APPROVED,
    APPLICATION_STATUS_REJECTED,
)


def _plot_to_out(plot: Plot) -> PlotOut:
    return PlotOut(
        id=plot.id,
        code=plot.code,
        name=plot.name,
        area_sqm=plot.area_sqm,
        soil_type=plot.soil_type,
        sunlight=plot.sunlight,
        status=plot.status,
        location_desc=plot.location_desc,
        created_at=plot.created_at,
        updated_at=plot.updated_at,
        status_label=PLOT_STATUS_LABELS.get(plot.status, plot.status),
    )


def _review_log_to_out(log: PlotReviewLog) -> ReviewLogOut:
    return ReviewLogOut(
        id=log.id,
        application_id=log.application_id,
        plot_id=log.plot_id,
        action=log.action,
        reviewer_name=log.reviewer_name,
        review_comment=log.review_comment,
        from_status=log.from_status,
        to_status=log.to_status,
        created_at=log.created_at,
    )


def _application_to_out(app: PlotApplication, include_plot: bool = False, include_logs: bool = False) -> ApplicationOut:
    plot_out = _plot_to_out(app.plot) if (include_plot and app.plot) else None
    logs = None
    if include_logs:
        logs = [_review_log_to_out(l) for l in sorted(app.review_logs_list, key=lambda x: x.created_at or datetime.min)]
    return ApplicationOut(
        id=app.id,
        application_no=app.application_no,
        plot_id=app.plot_id,
        applicant_name=app.applicant_name,
        applicant_phone=app.applicant_phone,
        intended_crops=app.intended_crops,
        remark=app.remark,
        status=app.status,
        reviewer_name=app.reviewer_name,
        review_comment=app.review_comment,
        reviewed_at=app.reviewed_at,
        created_at=app.created_at,
        updated_at=app.updated_at,
        status_label=APPLICATION_STATUS_LABELS.get(app.status, app.status),
        plot=plot_out,
        review_logs=logs,
    )


def _generate_application_no(db: Session) -> str:
    today = datetime.utcnow().strftime("%Y%m%d")
    prefix = f"APP-{today}-"
    count = (
        db.query(func.count(PlotApplication.id))
        .filter(PlotApplication.application_no.like(f"{prefix}%"))
        .scalar()
    )
    return f"{prefix}{count + 1:03d}"


def list_plots(db: Session, status: Optional[str] = None) -> PlotListResponse:
    query = db.query(Plot)
    filters: dict = {}
    if status:
        if status not in PLOT_STATUS_VALUES:
            raise ValueError(f"invalid status filter: {status}")
        query = query.filter(Plot.status == status)
        filters["status"] = status
    items = [_plot_to_out(p) for p in query.order_by(Plot.code).all()]
    return PlotListResponse(items=items, total=len(items), filters=filters)


def get_plot(db: Session, plot_id: int) -> Optional[PlotOut]:
    plot = db.query(Plot).filter(Plot.id == plot_id).first()
    if not plot:
        return None
    return _plot_to_out(plot)


def submit_application(db: Session, plot_id: int, payload: ApplicationCreate) -> ApplicationSubmitResponse:
    name = payload.applicant_name.strip()
    phone = payload.applicant_phone.strip()
    crops = payload.intended_crops.strip() if payload.intended_crops else None
    remark = payload.remark.strip() if payload.remark else None

    plot = db.query(Plot).filter(Plot.id == plot_id).first()
    if not plot:
        return ApplicationSubmitResponse(success=False, message="地块不存在")

    existing = (
        db.query(PlotApplication)
        .filter(
            PlotApplication.plot_id == plot_id,
            PlotApplication.applicant_name == name,
            PlotApplication.applicant_phone == phone,
        )
        .first()
    )
    if existing:
        return ApplicationSubmitResponse(
            success=False,
            message="您已对该地块提交过申请，请勿重复提交",
            application=_application_to_out(existing, include_plot=True),
        )

    if plot.status != PLOT_STATUS_AVAILABLE:
        label = PLOT_STATUS_LABELS.get(plot.status, plot.status)
        return ApplicationSubmitResponse(
            success=False,
            message=f"地块当前状态为「{label}」，无法提交申请",
        )

    result = db.execute(
        update(Plot)
        .where(Plot.id == plot_id, Plot.status == PLOT_STATUS_AVAILABLE)
        .values(status=PLOT_STATUS_LOCKED, updated_at=datetime.utcnow())
    )
    db.flush()

    if result.rowcount == 0:
        return ApplicationSubmitResponse(
            success=False,
            message="该地块刚刚被其他居民锁定，请选择其他地块",
        )

    app_no = _generate_application_no(db)
    application = PlotApplication(
        application_no=app_no,
        plot_id=plot_id,
        applicant_name=name,
        applicant_phone=phone,
        intended_crops=crops,
        remark=remark,
        status=APPLICATION_STATUS_PENDING,
    )
    db.add(application)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return ApplicationSubmitResponse(success=False, message="申请提交失败，请稍后重试")

    db.refresh(application)
    db.refresh(plot)

    return ApplicationSubmitResponse(
        success=True,
        message=f"申请已提交，地块已为您锁定，申请编号 {app_no}，请妥善保存以便查询进度",
        application=_application_to_out(application),
        plot=_plot_to_out(plot),
    )


def list_applications(
    db: Session,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
) -> ApplicationListResponse:
    query = db.query(PlotApplication)
    filters: dict = {}
    if status:
        if status not in (APPLICATION_STATUS_PENDING, APPLICATION_STATUS_APPROVED, APPLICATION_STATUS_REJECTED):
            raise ValueError(f"invalid application status: {status}")
        query = query.filter(PlotApplication.status == status)
        filters["status"] = status

    total = query.count()
    rows = (
        query.order_by(PlotApplication.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    items = [_application_to_out(a, include_plot=True) for a in rows]
    return ApplicationListResponse(
        items=items, total=total, page=page, page_size=page_size, filters=filters,
    )


def get_application_progress(db: Session, application_no: str, phone: str) -> Optional[ApplicationOut]:
    app = (
        db.query(PlotApplication)
        .filter(
            PlotApplication.application_no == application_no.strip(),
            PlotApplication.applicant_phone == phone.strip(),
        )
        .first()
    )
    if not app:
        return None
    return _application_to_out(app, include_plot=True, include_logs=True)


def get_application_by_id(db: Session, application_id: int) -> Optional[ApplicationOut]:
    app = db.query(PlotApplication).filter(PlotApplication.id == application_id).first()
    if not app:
        return None
    return _application_to_out(app, include_plot=True, include_logs=True)


def review_application(db: Session, application_id: int, payload: ApplicationReviewRequest) -> ApplicationReviewResponse:
    reviewer = payload.reviewer_name.strip()
    comment = payload.review_comment.strip() if payload.review_comment else None
    action = payload.action

    app = db.query(PlotApplication).filter(PlotApplication.id == application_id).first()
    if not app:
        return ApplicationReviewResponse(success=False, message="申请不存在")

    if app.status != APPLICATION_STATUS_PENDING:
        label = APPLICATION_STATUS_LABELS.get(app.status, app.status)
        return ApplicationReviewResponse(
            success=False,
            message=f"该申请已审核（当前状态：{label}），不能重复审核",
        )

    plot = db.query(Plot).filter(Plot.id == app.plot_id).first()
    if not plot:
        return ApplicationReviewResponse(success=False, message="关联地块不存在")

    now = datetime.utcnow()
    new_status = APPLICATION_STATUS_APPROVED if action == "approve" else APPLICATION_STATUS_REJECTED

    app_result = db.execute(
        update(PlotApplication)
        .where(
            PlotApplication.id == application_id,
            PlotApplication.status == APPLICATION_STATUS_PENDING,
        )
        .values(
            status=new_status,
            reviewer_name=reviewer,
            review_comment=comment,
            reviewed_at=now,
            updated_at=now,
        )
    )
    db.flush()

    if app_result.rowcount == 0:
        db.rollback()
        return ApplicationReviewResponse(
            success=False,
            message="该申请刚刚被其他管理员审核，请刷新后查看",
        )

    if action == "approve":
        plot_result = db.execute(
            update(Plot)
            .where(Plot.id == app.plot_id, Plot.status == PLOT_STATUS_LOCKED)
            .values(status=PLOT_STATUS_ADOPTED, updated_at=now)
        )
        db.flush()
        if plot_result.rowcount == 0:
            db.rollback()
            return ApplicationReviewResponse(
                success=False,
                message="地块状态异常，无法完成认养审核",
            )
        msg = "审核通过，地块已认养"
    else:
        plot_result = db.execute(
            update(Plot)
            .where(Plot.id == app.plot_id, Plot.status == PLOT_STATUS_LOCKED)
            .values(status=PLOT_STATUS_AVAILABLE, updated_at=now)
        )
        db.flush()
        if plot_result.rowcount == 0:
            db.rollback()
            return ApplicationReviewResponse(
                success=False,
                message="地块状态异常，无法完成驳回操作",
            )
        msg = "审核已驳回，地块已恢复空闲"

    log = PlotReviewLog(
        application_id=application_id,
        plot_id=app.plot_id,
        action=action,
        reviewer_name=reviewer,
        review_comment=comment,
        from_status=APPLICATION_STATUS_PENDING,
        to_status=new_status,
        created_at=now,
    )
    db.add(log)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return ApplicationReviewResponse(success=False, message="审核操作失败，请重试")

    db.refresh(app)
    db.refresh(plot)

    return ApplicationReviewResponse(
        success=True,
        message=msg,
        application=_application_to_out(app, include_plot=True, include_logs=True),
        plot=_plot_to_out(plot),
    )

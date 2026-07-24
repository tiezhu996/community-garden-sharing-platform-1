from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.services.overview_service import get_overview
from app.services import plot_service
from app.schemas.plot import (
    ApplicationCreate, PlotListResponse, PlotOut, ApplicationSubmitResponse,
    ApplicationListResponse, ApplicationOut, ApplicationReviewRequest,
    ApplicationReviewResponse,
)

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "ok"}

@router.get("/api/health")
def api_health():
    return {"status": "ok"}

@router.get("/overview")
def overview():
    return get_overview()

@router.get("/api/overview")
def api_overview():
    return get_overview()

def _list_plots(status: Optional[str], db: Session):
    try:
        return plot_service.list_plots(db, status=status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

def _get_plot(plot_id: int, db: Session):
    plot = plot_service.get_plot(db, plot_id)
    if not plot:
        raise HTTPException(status_code=404, detail="地块不存在")
    return plot

def _apply_plot(plot_id: int, payload: ApplicationCreate, db: Session):
    result = plot_service.submit_application(db, plot_id, payload)
    if not result.success:
        raise HTTPException(status_code=409, detail=result.message)
    return result

def _list_applications(status: Optional[str], page: int, page_size: int, db: Session):
    try:
        return plot_service.list_applications(db, status=status, page=page, page_size=page_size)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

def _query_progress(application_no: str, phone: str, db: Session):
    result = plot_service.get_application_progress(db, application_no, phone)
    if not result:
        raise HTTPException(status_code=404, detail="未找到对应申请，请核对申请编号和联系电话")
    return result

def _review_application(application_id: int, payload: ApplicationReviewRequest, db: Session):
    result = plot_service.review_application(db, application_id, payload)
    if not result.success:
        raise HTTPException(status_code=409, detail=result.message)
    return result

@router.get("/plots", response_model=PlotListResponse)
def list_plots_bare(status: Optional[str] = Query(None), db: Session = Depends(get_db)):
    return _list_plots(status, db)

@router.get("/api/plots", response_model=PlotListResponse)
def list_plots_api(status: Optional[str] = Query(None), db: Session = Depends(get_db)):
    return _list_plots(status, db)

@router.get("/plots/{plot_id}", response_model=PlotOut)
def get_plot_bare(plot_id: int, db: Session = Depends(get_db)):
    return _get_plot(plot_id, db)

@router.get("/api/plots/{plot_id}", response_model=PlotOut)
def get_plot_api(plot_id: int, db: Session = Depends(get_db)):
    return _get_plot(plot_id, db)

@router.post("/plots/{plot_id}/apply", response_model=ApplicationSubmitResponse)
def apply_plot_bare(plot_id: int, payload: ApplicationCreate, db: Session = Depends(get_db)):
    return _apply_plot(plot_id, payload, db)

@router.post("/api/plots/{plot_id}/apply", response_model=ApplicationSubmitResponse)
def apply_plot_api(plot_id: int, payload: ApplicationCreate, db: Session = Depends(get_db)):
    return _apply_plot(plot_id, payload, db)

@router.get("/applications", response_model=ApplicationListResponse)
def list_applications_bare(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return _list_applications(status, page, page_size, db)

@router.get("/api/applications", response_model=ApplicationListResponse)
def list_applications_api(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return _list_applications(status, page, page_size, db)

@router.get("/applications/progress", response_model=ApplicationOut)
def query_progress_bare(
    application_no: str = Query(..., min_length=1),
    phone: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    return _query_progress(application_no, phone, db)

@router.get("/api/applications/progress", response_model=ApplicationOut)
def query_progress_api(
    application_no: str = Query(..., min_length=1),
    phone: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    return _query_progress(application_no, phone, db)

@router.get("/applications/{application_id}", response_model=ApplicationOut)
def get_application_bare(application_id: int, db: Session = Depends(get_db)):
    app = plot_service.get_application_by_id(db, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="申请不存在")
    return app

@router.get("/api/applications/{application_id}", response_model=ApplicationOut)
def get_application_api(application_id: int, db: Session = Depends(get_db)):
    app = plot_service.get_application_by_id(db, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="申请不存在")
    return app

@router.post("/applications/{application_id}/review", response_model=ApplicationReviewResponse)
def review_application_bare(application_id: int, payload: ApplicationReviewRequest, db: Session = Depends(get_db)):
    return _review_application(application_id, payload, db)

@router.post("/api/applications/{application_id}/review", response_model=ApplicationReviewResponse)
def review_application_api(application_id: int, payload: ApplicationReviewRequest, db: Session = Depends(get_db)):
    return _review_application(application_id, payload, db)

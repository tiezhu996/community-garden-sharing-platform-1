from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.constants import PLOT_STATUSES
from app.schemas.plot import (
    PlotResponse,
    PlotListResponse,
    ApplicationCreate,
    ApplicationResponse,
    OverviewStats,
)
from app.services.plot_service import (
    list_plots,
    get_plot,
    apply_for_plot,
    get_overview_stats,
    PlotNotFoundError,
    PlotNotAvailableError,
    DuplicateApplicationError,
)
from app.services.overview_service import get_overview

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


@router.get("/plots", response_model=PlotListResponse)
@router.get("/api/plots", response_model=PlotListResponse)
def api_list_plots(
    status: Optional[str] = Query(None, description="Filter by plot status"),
    db: Session = Depends(get_db),
):
    if status is not None and status not in PLOT_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status filter. Must be one of: {', '.join(PLOT_STATUSES)}")
    items, total, filter_status = list_plots(db, status=status)
    return PlotListResponse(items=items, total=total, filter_status=filter_status)


@router.get("/plots/stats", response_model=OverviewStats)
@router.get("/api/plots/stats", response_model=OverviewStats)
def api_plot_stats(db: Session = Depends(get_db)):
    return get_overview_stats(db)


@router.get("/plots/{plot_id}", response_model=PlotResponse)
@router.get("/api/plots/{plot_id}", response_model=PlotResponse)
def api_get_plot(plot_id: int, db: Session = Depends(get_db)):
    try:
        return get_plot(db, plot_id)
    except PlotNotFoundError:
        raise HTTPException(status_code=404, detail=f"Plot {plot_id} not found")


@router.post("/plots/{plot_id}/apply", response_model=ApplicationResponse, status_code=201)
@router.post("/api/plots/{plot_id}/apply", response_model=ApplicationResponse, status_code=201)
def api_apply_for_plot(plot_id: int, application: ApplicationCreate, db: Session = Depends(get_db)):
    try:
        return apply_for_plot(db, plot_id, application)
    except PlotNotFoundError:
        raise HTTPException(status_code=404, detail=f"Plot {plot_id} not found")
    except PlotNotAvailableError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except DuplicateApplicationError as e:
        raise HTTPException(status_code=409, detail=str(e))

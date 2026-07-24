from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas import AdoptionRequest, AdoptionResult, PlotOut
from app.services.overview_service import get_overview
from app.services.plot_service import adopt_plot, get_plot, list_plots

router = APIRouter()

# 业务路由统一挂在 api_router 上，并同时以 "" 和 "/api" 两个前缀注册。
# 原因：nginx 反向代理 `proxy_pass http://backend:29516/;`（带尾斜杠）与
# 开发环境 vite 代理 `rewrite: path.replace(/^\/api/, "")` 都会把 `/api` 前缀剥掉，
# 后端实际收到的是 `/plots`；若只注册 `/api/plots`，代理链路下会 404。
api_router = APIRouter()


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


@api_router.get("/plots", response_model=list[PlotOut])
def list_plots_endpoint(
    status: Optional[str] = Query(
        default=None, description="按状态筛选：available / locked / adopted"
    ),
    db: Session = Depends(get_db),
):
    return list_plots(db, status)


@api_router.get("/plots/{plot_id}", response_model=PlotOut)
def get_plot_endpoint(
    plot_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
):
    return get_plot(db, plot_id)


@api_router.post(
    "/plots/{plot_id}/adopt", response_model=AdoptionResult, status_code=201
)
def adopt_plot_endpoint(
    payload: AdoptionRequest,
    plot_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
):
    adoption, plot = adopt_plot(
        db,
        plot_id,
        resident_name=payload.residentName,
        contact=payload.contact,
        note=payload.note,
    )
    return AdoptionResult(
        adoptionId=adoption.id,
        plot=PlotOut.model_validate(plot),
        message="认养申请提交成功，地块已进入锁定态",
    )


# 同一批业务路由分别挂到根路径与 /api 前缀，兼容有无 /api 前缀的代理链路。
router.include_router(api_router)
router.include_router(api_router, prefix="/api")

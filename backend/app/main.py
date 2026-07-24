from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.core.constants import APP_NAME
from app.core.database import Base, SessionLocal, engine
from app.core.errors import AppError
from app.services.plot_service import seed_plots


@asynccontextmanager
async def lifespan(_: FastAPI):
    # 建表并写入种子地块，保证接口首次访问即有可用数据。
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_plots(db)
    finally:
        db.close()
    yield


app = FastAPI(title=APP_NAME, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message},
    )


app.include_router(router)

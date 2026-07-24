from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.core.constants import APP_NAME
from app.core.database import engine, SessionLocal, Base
from app.models import plot as plot_models
from app.services.plot_service import seed_plots

app = FastAPI(title=APP_NAME)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_plots(db)
    finally:
        db.close()


app.include_router(router)

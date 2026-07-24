import os
import sys
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.db.session import Base, get_db
from app.db.models import Plot, PlotApplication, PlotReviewLog
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test_plots.db"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    future=True,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    seed_plots()
    yield
    Base.metadata.drop_all(bind=engine)


def seed_plots():
    db = TestingSessionLocal()
    try:
        plots = [
            Plot(code="P-A01", name="东区阳光畦 A01", area_sqm=25.50, soil_type="壤土", sunlight="全日照", status="available", location_desc="园区东侧"),
            Plot(code="P-A02", name="东区阳光畦 A02", area_sqm=30.00, soil_type="砂壤土", sunlight="全日照", status="available", location_desc="园区东侧"),
            Plot(code="P-B01", name="西区半阴畦 B01", area_sqm=18.00, soil_type="黏土", sunlight="半日照", status="locked", location_desc="园区西侧"),
            Plot(code="P-C01", name="南区香草园 C01", area_sqm=15.00, soil_type="腐殖土", sunlight="散射光", status="adopted", location_desc="园区南侧"),
        ]
        db.add_all(plots)
        db.commit()

        seed_app = PlotApplication(
            application_no="APP-SEED-001",
            plot_id=3,
            applicant_name="种子用户",
            applicant_phone="13800000000",
            intended_crops="生菜",
            status="pending",
        )
        db.add(seed_app)
        db.commit()
    finally:
        db.close()


def apply_and_get_no(client, plot_id: int, name: str, phone: str, **extra) -> str:
    payload = {"applicant_name": name, "applicant_phone": phone, **extra}
    resp = client.post(f"/api/plots/{plot_id}/apply", json=payload)
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["success"] is True
    return data["application"]["application_no"]


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

import pytest
import threading
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_garden.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    from app.services.plot_service import seed_plots
    db = TestingSessionLocal()
    try:
        seed_plots(db)
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


class TestHealthEndpoint:
    def test_health_ok(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    def test_api_health_ok(self, client):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestOverviewEndpoint:
    def test_overview_structure(self, client):
        resp = client.get("/api/overview")
        assert resp.status_code == 200
        data = resp.json()
        assert data["appName"] == "城市共享菜园管理平台"
        assert "features" in data
        assert "kpis" in data
        assert "records" in data

    def test_overview_backward_compat(self, client):
        resp_legacy = client.get("/overview")
        resp_api = client.get("/api/overview")
        assert resp_legacy.status_code == 200
        assert resp_api.status_code == 200
        assert resp_legacy.json() == resp_api.json()


class TestListPlots:
    def test_list_all_plots(self, client):
        resp = client.get("/api/plots")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 8
        assert len(data["items"]) == 8
        assert data["filter_status"] is None
        for plot in data["items"]:
            assert "id" in plot
            assert "code" in plot
            assert "area_sqm" in plot
            assert "soil_type" in plot
            assert "sunlight" in plot
            assert plot["status"] in ("available", "locked", "adopted")

    def test_list_plots_filter_available(self, client):
        resp = client.get("/api/plots?status=available")
        assert resp.status_code == 200
        data = resp.json()
        assert data["filter_status"] == "available"
        for plot in data["items"]:
            assert plot["status"] == "available"

    def test_list_plots_filter_locked(self, client):
        resp = client.get("/api/plots?status=locked")
        assert resp.status_code == 200
        data = resp.json()
        assert data["filter_status"] == "locked"
        for plot in data["items"]:
            assert plot["status"] == "locked"

    def test_list_plots_filter_adopted(self, client):
        resp = client.get("/api/plots?status=adopted")
        assert resp.status_code == 200
        data = resp.json()
        assert data["filter_status"] == "adopted"
        for plot in data["items"]:
            assert plot["status"] == "adopted"

    def test_list_plots_invalid_status(self, client):
        resp = client.get("/api/plots?status=invalid")
        assert resp.status_code == 400


class TestPlotDetail:
    def test_get_plot_detail(self, client):
        resp = client.get("/api/plots/1")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == 1
        assert data["code"] == "A-01"
        assert data["area_sqm"] == 12.5
        assert data["soil_type"] == "壤土"
        assert data["sunlight"] == "全日照"
        assert data["status"] == "available"

    def test_get_plot_not_found(self, client):
        resp = client.get("/api/plots/9999")
        assert resp.status_code == 404


class TestPlotStats:
    def test_plot_stats(self, client):
        resp = client.get("/api/plots/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 8
        assert data["available"] == 4
        assert data["locked"] == 2
        assert data["adopted"] == 2


class TestApplyForPlot:
    def test_apply_for_available_plot(self, client):
        apply_data = {
            "applicant_name": "张三",
            "applicant_phone": "NOkT4YYwjyD",
            "intended_crops": "番茄、黄瓜",
            "remark": "第一次种地，请多关照",
        }
        resp = client.post("/api/plots/1/apply", json=apply_data)
        assert resp.status_code == 201
        data = resp.json()
        assert data["plot_id"] == 1
        assert data["applicant_name"] == "张三"
        assert data["status"] == "pending"

        plot_resp = client.get("/api/plots/1")
        assert plot_resp.json()["status"] == "locked"

    def test_apply_locks_plot(self, client):
        apply_data = {
            "applicant_name": "李四",
            "applicant_phone": "pPEDIoA7MAp",
        }
        client.post("/api/plots/2/apply", json=apply_data)
        plot_resp = client.get("/api/plots/2")
        assert plot_resp.json()["status"] == "locked"

    def test_duplicate_application_blocked(self, client):
        apply_data = {
            "applicant_name": "张三",
            "applicant_phone": "NOkT4YYwjyD",
            "intended_crops": "番茄",
        }
        first_resp = client.post("/api/plots/1/apply", json=apply_data)
        assert first_resp.status_code == 201

        second_resp = client.post("/api/plots/1/apply", json=apply_data)
        assert second_resp.status_code == 409

    def test_cannot_apply_for_locked_plot(self, client):
        apply_data1 = {"applicant_name": "王五", "applicant_phone": "veGdrBuRZzj"}
        client.post("/api/plots/3/apply", json=apply_data1)

        apply_data2 = {"applicant_name": "赵六", "applicant_phone": "vA9FhK6jD0B"}
        resp = client.post("/api/plots/3/apply", json=apply_data2)
        assert resp.status_code == 409

    def test_cannot_apply_for_adopted_plot(self, client):
        apply_data = {"applicant_name": "钱七", "applicant_phone": "k4t20JbeBgv"}
        resp = client.post("/api/plots/4/apply", json=apply_data)
        assert resp.status_code == 409

    def test_apply_nonexistent_plot(self, client):
        apply_data = {"applicant_name": "测试", "applicant_phone": "rLSdC5sgRHa"}
        resp = client.post("/api/plots/9999/apply", json=apply_data)
        assert resp.status_code == 404

    def test_apply_validates_required_fields(self, client):
        apply_data = {"applicant_name": "", "applicant_phone": "NOkT4YYwjyD"}
        resp = client.post("/api/plots/1/apply", json=apply_data)
        assert resp.status_code == 422

    def test_stats_update_after_apply(self, client):
        stats_before = client.get("/api/plots/stats").json()
        assert stats_before["available"] == 4
        assert stats_before["locked"] == 2

        apply_data = {"applicant_name": "测试用户", "applicant_phone": "rLSdC5sgRHa"}
        client.post("/api/plots/1/apply", json=apply_data)

        stats_after = client.get("/api/plots/stats").json()
        assert stats_after["available"] == 3
        assert stats_after["locked"] == 3
        assert stats_after["total"] == 8


class TestProxyPathCompatibility:
    def test_plots_without_api_prefix(self, client):
        resp = client.get("/plots")
        assert resp.status_code == 200
        assert resp.json()["total"] == 8

    def test_plots_filter_without_api_prefix(self, client):
        resp = client.get("/plots?status=available")
        assert resp.status_code == 200
        data = resp.json()
        assert data["filter_status"] == "available"
        for plot in data["items"]:
            assert plot["status"] == "available"

    def test_plot_detail_without_api_prefix(self, client):
        resp = client.get("/plots/1")
        assert resp.status_code == 200
        assert resp.json()["code"] == "A-01"

    def test_plot_stats_without_api_prefix(self, client):
        resp = client.get("/plots/stats")
        assert resp.status_code == 200
        assert resp.json()["total"] == 8

    def test_apply_without_api_prefix(self, client):
        apply_data = {"applicant_name": "测试", "applicant_phone": "rLSdC5sgRHa"}
        resp = client.post("/plots/1/apply", json=apply_data)
        assert resp.status_code == 201
        assert resp.json()["plot_id"] == 1


class TestConcurrency:
    def test_concurrent_applications_only_one_succeeds(self, client):
        results = []
        lock = threading.Lock()

        def apply_for_plot(name, phone):
            resp = client.post("/api/plots/2/apply", json={
                "applicant_name": name,
                "applicant_phone": phone,
            })
            with lock:
                results.append(resp.status_code)

        threads = [
            threading.Thread(target=apply_for_plot, args=("用户A", "rLSdC5sgRHa")),
            threading.Thread(target=apply_for_plot, args=("用户B", "pPEDIoA7MAp")),
            threading.Thread(target=apply_for_plot, args=("用户C", "veGdrBuRZzj")),
            threading.Thread(target=apply_for_plot, args=("用户D", "vA9FhK6jD0B")),
            threading.Thread(target=apply_for_plot, args=("用户E", "k4t20JbeBgv")),
        ]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        success_count = sum(1 for code in results if code == 201)
        conflict_count = sum(1 for code in results if code == 409)
        assert success_count == 1, f"Expected exactly 1 success, got {success_count}: {results}"
        assert conflict_count == 4, f"Expected 4 conflicts, got {conflict_count}: {results}"

        plot_resp = client.get("/api/plots/2")
        assert plot_resp.json()["status"] == "locked"

        apps_resp = client.get("/api/plots")
        locked_count = sum(1 for p in apps_resp.json()["items"] if p["status"] == "locked")
        assert locked_count == 3

    def test_concurrent_same_applicant_one_wins(self, client):
        results = []
        lock = threading.Lock()

        def apply_for_plot():
            resp = client.post("/api/plots/5/apply", json={
                "applicant_name": "重复用户",
                "applicant_phone": "rLSdC5sgRHa",
            })
            with lock:
                results.append(resp.status_code)

        threads = [threading.Thread(target=apply_for_plot) for _ in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        success_count = sum(1 for code in results if code == 201)
        assert success_count == 1, f"Expected exactly 1 success, got {success_count}: {results}"

        plot_resp = client.get("/api/plots/5")
        assert plot_resp.json()["status"] == "locked"

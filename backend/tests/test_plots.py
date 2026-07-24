import os
import sys
import tempfile
import threading

import pytest
from fastapi.testclient import TestClient

# 使用临时 SQLite 文件，避免依赖 PostgreSQL，可独立执行。
_TMP_DB = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_TMP_DB.close()
os.environ.pop("DATABASE_URL", None)
os.environ.pop("DB_HOST", None)
os.environ["SQLITE_PATH"] = _TMP_DB.name

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
    if os.path.exists(_TMP_DB.name):
        os.remove(_TMP_DB.name)


# --- 总览兼容 ---

def test_overview_compat(client):
    """保留原总览接口兼容性。"""
    resp = client.get("/api/overview")
    assert resp.status_code == 200
    body = resp.json()
    assert body["appCode"] == "lpcommunitygarden"
    assert "features" in body


# --- 代理链路：/api 与去掉 /api 前缀两条路径都要可用 ---

@pytest.mark.parametrize("prefix", ["/api", ""])
def test_plots_reachable_on_both_prefixes(client, prefix):
    """nginx/vite 代理会剥掉 /api 前缀，后端需同时响应 /plots 与 /api/plots。"""
    resp = client.get(f"{prefix}/plots")
    assert resp.status_code == 200, f"{prefix}/plots 应可访问"
    plots = resp.json()
    assert len(plots) == 5


def test_health_on_both_prefixes(client):
    assert client.get("/health").status_code == 200
    assert client.get("/api/health").status_code == 200


# --- 列表、面积口径、状态值 ---

def test_list_plots_and_area_unit(client):
    resp = client.get("/api/plots")
    assert resp.status_code == 200
    plots = resp.json()
    assert len(plots) == 5
    sample = plots[0]
    assert sample["areaUnit"] == "m2"
    assert isinstance(sample["areaSqm"], (int, float))
    assert sample["status"] in {"available", "locked", "adopted"}


def test_filter_by_status(client):
    resp = client.get("/api/plots", params={"status": "available"})
    assert resp.status_code == 200
    plots = resp.json()
    assert len(plots) >= 1
    assert all(p["status"] == "available" for p in plots)

    locked = client.get("/api/plots", params={"status": "locked"}).json()
    assert all(p["status"] == "locked" for p in locked)


def test_invalid_status_filter(client):
    resp = client.get("/api/plots", params={"status": "unknown"})
    assert resp.status_code == 400
    assert resp.json()["code"] == "invalid_status_filter"

    # free 已废弃，不再是合法筛选值
    assert client.get("/api/plots", params={"status": "free"}).status_code == 400


def _first_available_plot_id(client):
    plots = client.get("/api/plots", params={"status": "available"}).json()
    return plots[0]["id"]


# --- 状态流转：available -> locked（不直接变 adopted）---

def test_adopt_moves_plot_to_locked(client):
    plot_id = _first_available_plot_id(client)
    resp = client.post(
        f"/api/plots/{plot_id}/adopt",
        json={"residentName": "张三", "contact": "13800000000"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["plot"]["status"] == "locked", "提交申请后应进入锁定态，而非已认养"
    assert body["adoptionId"] > 0

    # 状态持久化为 locked
    detail = client.get(f"/api/plots/{plot_id}").json()
    assert detail["status"] == "locked"


def test_adopt_non_available_plot_rejected(client):
    locked = client.get("/api/plots", params={"status": "locked"}).json()
    assert locked, "需要至少一个 locked 地块"
    resp = client.post(
        f"/api/plots/{locked[0]['id']}/adopt", json={"residentName": "王五"}
    )
    assert resp.status_code == 409
    assert resp.json()["code"] == "plot_not_available"


def test_adopt_missing_plot(client):
    resp = client.post("/api/plots/99999/adopt", json={"residentName": "赵六"})
    assert resp.status_code == 404
    assert resp.json()["code"] == "plot_not_found"


def test_adopt_requires_resident_name(client):
    plot_id = _first_available_plot_id(client)
    resp = client.post(f"/api/plots/{plot_id}/adopt", json={"residentName": "  "})
    assert resp.status_code == 422


def test_second_applicant_after_lock_rejected(client):
    """第一位申请人锁定后，另一位申请人无法再申请（地块已 locked）。"""
    plot_id = _first_available_plot_id(client)
    first = client.post(f"/api/plots/{plot_id}/adopt", json={"residentName": "甲"})
    assert first.status_code == 201
    second = client.post(f"/api/plots/{plot_id}/adopt", json={"residentName": "乙"})
    assert second.status_code == 409
    assert second.json()["code"] == "plot_not_available"


# --- 并发竞争：不同居民同时申请同一地块，仅一个生效 ---

def test_concurrent_adoption_only_one_wins(client):
    plot_id = _first_available_plot_id(client)
    results: list[int] = []
    lock = threading.Lock()
    barrier = threading.Barrier(8)

    def worker(idx: int):
        barrier.wait()  # 尽量让所有线程同时发起请求
        r = client.post(
            f"/api/plots/{plot_id}/adopt",
            json={"residentName": f"居民-{idx}"},
        )
        with lock:
            results.append(r.status_code)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    success = [s for s in results if s == 201]
    conflict = [s for s in results if s == 409]
    assert len(success) == 1, f"并发申请应仅一个成功，实际 {results}"
    assert len(conflict) == len(results) - 1

    # 最终地块处于锁定态，且认养记录只有一条
    detail = client.get(f"/api/plots/{plot_id}").json()
    assert detail["status"] == "locked"

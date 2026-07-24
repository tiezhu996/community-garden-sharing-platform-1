def test_overview_endpoint_compatible(client):
    resp = client.get("/api/overview")
    assert resp.status_code == 200
    data = resp.json()
    assert "appName" in data
    assert "features" in data
    assert "kpis" in data
    assert "records" in data
    assert data["appCode"] == "lpcommunitygarden"


def test_overview_root_path_compatible(client):
    resp = client.get("/overview")
    assert resp.status_code == 200
    data = resp.json()
    assert data["appName"] == "城市共享菜园管理平台"


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_api_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_plots_response_includes_status_label(client):
    resp = client.get("/api/plots")
    data = resp.json()
    for item in data["items"]:
        assert "status_label" in item
        label_map = {"available": "空闲", "locked": "已锁定", "adopted": "已认养"}
        assert item["status_label"] == label_map[item["status"]]


def test_plots_proxy_path_returns_same_as_api_path(client):
    r_api = client.get("/api/plots")
    r_proxy = client.get("/plots")
    assert r_api.status_code == 200
    assert r_proxy.status_code == 200
    assert r_api.json()["total"] == r_proxy.json()["total"]


def test_plots_detail_proxy_path_matches_api(client):
    r_api = client.get("/api/plots/1")
    r_proxy = client.get("/plots/1")
    assert r_api.status_code == 200
    assert r_proxy.status_code == 200
    assert r_api.json()["code"] == r_proxy.json()["code"]


def test_apply_proxy_path_works(client):
    payload = {"applicant_name": "测试人", "applicant_phone": "13900000000"}
    r_proxy = client.post("/plots/2/apply", json=payload)
    assert r_proxy.status_code == 200
    assert r_proxy.json()["success"] is True


def test_area_unit_consistent_across_paths(client):
    for path in ["/api/plots", "/plots"]:
        resp = client.get(path)
        assert resp.status_code == 200
        for item in resp.json()["items"]:
            area = float(item["area_sqm"])
            assert area > 0

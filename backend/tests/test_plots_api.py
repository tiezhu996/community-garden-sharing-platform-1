def test_list_all_plots(client):
    resp = client.get("/api/plots")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 4
    assert len(data["items"]) == 4
    assert data["filters"] == {}
    statuses = {item["status"] for item in data["items"]}
    assert "available" in statuses
    assert "locked" in statuses
    assert "adopted" in statuses


def test_list_plots_via_proxy_path(client):
    resp = client.get("/plots")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 4
    assert len(data["items"]) == 4


def test_list_plots_via_proxy_with_filter(client):
    resp = client.get("/plots?status=available")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    for item in data["items"]:
        assert item["status"] == "available"


def test_list_plots_filter_by_available(client):
    resp = client.get("/api/plots?status=available")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert data["filters"]["status"] == "available"
    for item in data["items"]:
        assert item["status"] == "available"
        assert "status_label" in item
        assert item["status_label"] == "空闲"


def test_list_plots_filter_by_locked(client):
    resp = client.get("/api/plots?status=locked")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["code"] == "P-B01"


def test_list_plots_filter_by_adopted(client):
    resp = client.get("/api/plots?status=adopted")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["code"] == "P-C01"


def test_list_plots_invalid_status(client):
    resp = client.get("/api/plots?status=unknown")
    assert resp.status_code == 400


def test_plot_area_in_square_meters(client):
    resp = client.get("/api/plots?status=available")
    data = resp.json()
    for item in data["items"]:
        assert "area_sqm" in item
        area = float(item["area_sqm"])
        assert area > 0
        assert "㎡" not in str(area)


def test_plot_detail(client):
    resp = client.get("/api/plots/1")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 1
    assert data["code"] == "P-A01"
    assert "area_sqm" in data
    assert "soil_type" in data
    assert "sunlight" in data


def test_plot_detail_via_proxy_path(client):
    resp = client.get("/plots/1")
    assert resp.status_code == 200
    assert resp.json()["code"] == "P-A01"


def test_plot_detail_not_found(client):
    resp = client.get("/api/plots/9999")
    assert resp.status_code == 404


def test_plot_detail_not_found_via_proxy(client):
    resp = client.get("/plots/9999")
    assert resp.status_code == 404

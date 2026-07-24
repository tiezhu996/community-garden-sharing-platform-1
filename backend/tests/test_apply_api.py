def test_apply_available_plot_success(client):
    payload = {
        "applicant_name": "张三",
        "applicant_phone": "13800138000",
        "intended_crops": "番茄、生菜",
        "remark": "希望周末打理",
    }
    resp = client.post("/api/plots/1/apply", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["application"]["applicant_name"] == "张三"
    assert data["application"]["plot_id"] == 1
    assert data["application"]["status"] == "pending"
    assert data["application"]["application_no"].startswith("APP-")
    assert len(data["application"]["application_no"]) > 8
    assert data["plot"]["code"] == "P-A01"
    assert data["plot"]["status"] == "locked"
    assert data["plot"]["status_label"] == "已锁定"


def test_apply_generates_unique_application_no(client):
    no1 = client.post("/api/plots/1/apply", json={"applicant_name": "甲", "applicant_phone": "13000000001"}).json()["application"]["application_no"]
    no2 = client.post("/api/plots/2/apply", json={"applicant_name": "乙", "applicant_phone": "13000000002"}).json()["application"]["application_no"]
    assert no1 != no2
    assert no1.startswith("APP-")
    assert no2.startswith("APP-")


def test_apply_via_proxy_path_success(client):
    payload = {"applicant_name": "张三", "applicant_phone": "13800138000"}
    resp = client.post("/plots/1/apply", json=payload)
    assert resp.status_code == 200
    assert resp.json()["success"] is True
    assert resp.json()["plot"]["status"] == "locked"


def test_apply_locks_plot_immediately(client):
    payload = {"applicant_name": "张三", "applicant_phone": "13800138000"}
    resp = client.post("/api/plots/1/apply", json=payload)
    assert resp.status_code == 200

    detail = client.get("/api/plots/1").json()
    assert detail["status"] == "locked"
    assert detail["status_label"] == "已锁定"

    available = client.get("/api/plots?status=available").json()
    available_codes = {p["code"] for p in available["items"]}
    assert "P-A01" not in available_codes

    locked = client.get("/api/plots?status=locked").json()
    locked_codes = {p["code"] for p in locked["items"]}
    assert "P-A01" in locked_codes


def test_apply_duplicate_same_plot_rejected(client):
    payload = {
        "applicant_name": "李四",
        "applicant_phone": "13900139000",
        "intended_crops": "香草",
    }
    resp1 = client.post("/api/plots/2/apply", json=payload)
    assert resp1.status_code == 200
    assert resp1.json()["success"] is True

    resp2 = client.post("/api/plots/2/apply", json=payload)
    assert resp2.status_code == 409
    assert "重复" in resp2.json()["detail"]


def test_second_concurrent_applicant_rejected(client):
    p1 = {"applicant_name": "甲", "applicant_phone": "13000000001"}
    p2 = {"applicant_name": "乙", "applicant_phone": "13000000002"}
    r1 = client.post("/api/plots/1/apply", json=p1)
    assert r1.status_code == 200
    assert r1.json()["plot"]["status"] == "locked"

    r2 = client.post("/api/plots/1/apply", json=p2)
    assert r2.status_code == 409
    detail = r2.json()["detail"]
    assert "锁定" in detail or "申请" in detail


def test_apply_prelocked_plot_rejected(client):
    payload = {"applicant_name": "王五", "applicant_phone": "13700137000"}
    resp = client.post("/api/plots/3/apply", json=payload)
    assert resp.status_code == 409
    assert "已锁定" in resp.json()["detail"]


def test_apply_adopted_plot_rejected(client):
    payload = {"applicant_name": "赵六", "applicant_phone": "13600136000"}
    resp = client.post("/api/plots/4/apply", json=payload)
    assert resp.status_code == 409
    assert "已认养" in resp.json()["detail"]


def test_apply_nonexistent_plot(client):
    payload = {"applicant_name": "钱七", "applicant_phone": "13500135000"}
    resp = client.post("/api/plots/9999/apply", json=payload)
    assert resp.status_code == 409


def test_apply_missing_name_rejected(client):
    payload = {"applicant_name": "", "applicant_phone": "13800138000"}
    resp = client.post("/api/plots/1/apply", json=payload)
    assert resp.status_code == 422


def test_apply_missing_phone_rejected(client):
    payload = {"applicant_name": "张三", "applicant_phone": ""}
    resp = client.post("/api/plots/1/apply", json=payload)
    assert resp.status_code == 422


def test_apply_strips_whitespace(client):
    payload = {
        "applicant_name": "  张三  ",
        "applicant_phone": "  13800138000  ",
        "intended_crops": "  番茄  ",
    }
    resp = client.post("/api/plots/1/apply", json=payload)
    assert resp.status_code == 200
    app = resp.json()["application"]
    assert app["applicant_name"] == "张三"
    assert app["applicant_phone"] == "13800138000"
    assert app["intended_crops"] == "番茄"


def test_apply_via_proxy_path_concurrent_rejected(client):
    p1 = {"applicant_name": "甲", "applicant_phone": "13000000001"}
    p2 = {"applicant_name": "乙", "applicant_phone": "13000000002"}
    r1 = client.post("/plots/2/apply", json=p1)
    assert r1.status_code == 200
    r2 = client.post("/plots/2/apply", json=p2)
    assert r2.status_code == 409


def test_only_one_valid_application_per_plot(client):
    p1 = {"applicant_name": "甲", "applicant_phone": "13000000001"}
    p2 = {"applicant_name": "乙", "applicant_phone": "13000000002"}
    p3 = {"applicant_name": "丙", "applicant_phone": "13000000003"}

    r1 = client.post("/api/plots/1/apply", json=p1)
    assert r1.status_code == 200
    assert r1.json()["plot"]["status"] == "locked"

    r2 = client.post("/api/plots/1/apply", json=p2)
    assert r2.status_code == 409

    r3 = client.post("/api/plots/1/apply", json=p3)
    assert r3.status_code == 409

    plot = client.get("/api/plots/1").json()
    assert plot["status"] == "locked"

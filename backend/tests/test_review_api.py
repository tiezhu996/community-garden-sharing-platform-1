import pytest
from tests.conftest import apply_and_get_no


def test_list_applications_pagination(client):
    resp = client.get("/api/applications")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["page"] == 1
    assert data["page_size"] == 10
    assert len(data["items"]) == 1
    assert data["items"][0]["application_no"] == "APP-SEED-001"


def test_list_applications_filter_by_status(client):
    resp = client.get("/api/applications?status=pending")
    assert resp.status_code == 200
    assert resp.json()["total"] == 1

    resp = client.get("/api/applications?status=approved")
    assert resp.status_code == 200
    assert resp.json()["total"] == 0


def test_list_applications_invalid_status(client):
    resp = client.get("/api/applications?status=bogus")
    assert resp.status_code == 400


def test_list_applications_via_proxy_path(client):
    resp = client.get("/applications")
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


def test_get_application_by_id(client):
    resp = client.get("/api/applications/1")
    assert resp.status_code == 200
    data = resp.json()
    assert data["application_no"] == "APP-SEED-001"
    assert data["status"] == "pending"
    assert data["plot"]["code"] == "P-B01"


def test_get_application_by_id_not_found(client):
    resp = client.get("/api/applications/9999")
    assert resp.status_code == 404


def test_query_progress_by_no_and_phone(client):
    resp = client.get("/api/applications/progress?application_no=APP-SEED-001&phone=13800000000")
    assert resp.status_code == 200
    data = resp.json()
    assert data["application_no"] == "APP-SEED-001"
    assert data["status"] == "pending"
    assert data["status_label"] == "待审核"
    assert data["plot"] is not None
    assert data["plot"]["code"] == "P-B01"


def test_query_progress_wrong_phone(client):
    resp = client.get("/api/applications/progress?application_no=APP-SEED-001&phone=00000000000")
    assert resp.status_code == 404


def test_query_progress_via_proxy_path(client):
    resp = client.get("/applications/progress?application_no=APP-SEED-001&phone=13800000000")
    assert resp.status_code == 200
    assert resp.json()["application_no"] == "APP-SEED-001"


def test_approve_application_success(client):
    no = apply_and_get_no(client, 1, "张三", "13800138000")
    list_resp = client.get("/api/applications?status=pending")
    app_id = [a["id"] for a in list_resp.json()["items"] if a["application_no"] == no][0]

    resp = client.post(
        f"/api/applications/{app_id}/review",
        json={"action": "approve", "reviewer_name": "管理员A", "review_comment": "符合条件"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["application"]["status"] == "approved"
    assert data["application"]["reviewer_name"] == "管理员A"
    assert data["application"]["review_comment"] == "符合条件"
    assert data["plot"]["status"] == "adopted"
    assert data["plot"]["status_label"] == "已认养"


def test_approve_moves_plot_to_adopted(client):
    no = apply_and_get_no(client, 2, "李四", "13900139000")
    app_id = client.get("/api/applications?status=pending").json()["items"]
    app_id = [a["id"] for a in app_id if a["application_no"] == no][0]

    client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "reviewer_name": "管理员"})

    plot = client.get("/api/plots/2").json()
    assert plot["status"] == "adopted"

    adopted = client.get("/api/plots?status=adopted").json()
    codes = {p["code"] for p in adopted["items"]}
    assert "P-A02" in codes

    available = client.get("/api/plots?status=available").json()
    codes = {p["code"] for p in available["items"]}
    assert "P-A02" not in codes


def test_reject_application_returns_plot_to_available(client):
    no = apply_and_get_no(client, 1, "王五", "13700137000")
    app_id = [a["id"] for a in client.get("/api/applications?status=pending").json()["items"] if a["application_no"] == no][0]

    resp = client.post(
        f"/api/applications/{app_id}/review",
        json={"action": "reject", "reviewer_name": "管理员B", "review_comment": "信息不全"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["application"]["status"] == "rejected"
    assert data["plot"]["status"] == "available"
    assert data["plot"]["status_label"] == "空闲"

    plot = client.get("/api/plots/1").json()
    assert plot["status"] == "available"

    new_apply = client.post("/api/plots/1/apply", json={"applicant_name": "赵六", "applicant_phone": "13600136000"})
    assert new_apply.status_code == 200


def test_double_approve_idempotent(client):
    no = apply_and_get_no(client, 1, "甲", "13000000001")
    app_id = [a["id"] for a in client.get("/api/applications?status=pending").json()["items"] if a["application_no"] == no][0]

    r1 = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "reviewer_name": "管理员"})
    assert r1.status_code == 200

    r2 = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "reviewer_name": "管理员"})
    assert r2.status_code == 409
    assert "已审核" in r2.json()["detail"] or "重复" in r2.json()["detail"]


def test_double_reject_idempotent(client):
    no = apply_and_get_no(client, 2, "乙", "13000000002")
    app_id = [a["id"] for a in client.get("/api/applications?status=pending").json()["items"] if a["application_no"] == no][0]

    r1 = client.post(f"/api/applications/{app_id}/review", json={"action": "reject", "reviewer_name": "管理员"})
    assert r1.status_code == 200

    r2 = client.post(f"/api/applications/{app_id}/review", json={"action": "reject", "reviewer_name": "管理员"})
    assert r2.status_code == 409


def test_approve_then_reject_conflict(client):
    no = apply_and_get_no(client, 1, "丙", "13000000003")
    app_id = [a["id"] for a in client.get("/api/applications?status=pending").json()["items"] if a["application_no"] == no][0]

    client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "reviewer_name": "管理员A"})
    r = client.post(f"/api/applications/{app_id}/review", json={"action": "reject", "reviewer_name": "管理员B"})
    assert r.status_code == 409


def test_reject_then_approve_conflict(client):
    no = apply_and_get_no(client, 2, "丁", "13000000004")
    app_id = [a["id"] for a in client.get("/api/applications?status=pending").json()["items"] if a["application_no"] == no][0]

    client.post(f"/api/applications/{app_id}/review", json={"action": "reject", "reviewer_name": "管理员A"})
    r = client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "reviewer_name": "管理员B"})
    assert r.status_code == 409


def test_review_nonexistent_application(client):
    resp = client.post("/api/applications/9999/review", json={"action": "approve", "reviewer_name": "管理员"})
    assert resp.status_code == 409


def test_review_invalid_action(client):
    resp = client.post("/api/applications/1/review", json={"action": "maybe", "reviewer_name": "管理员"})
    assert resp.status_code == 422


def test_review_missing_reviewer(client):
    resp = client.post("/api/applications/1/review", json={"action": "approve", "reviewer_name": ""})
    assert resp.status_code == 422


def test_review_via_proxy_path(client):
    no = apply_and_get_no(client, 1, "测试人", "13900000099")
    app_id = [a["id"] for a in client.get("/applications?status=pending").json()["items"] if a["application_no"] == no][0]
    resp = client.post(f"/applications/{app_id}/review", json={"action": "approve", "reviewer_name": "管理员"})
    assert resp.status_code == 200


def test_review_creates_audit_log(client):
    no = apply_and_get_no(client, 1, "审计测试", "13800000011")
    app_id = [a["id"] for a in client.get("/api/applications?status=pending").json()["items"] if a["application_no"] == no][0]

    client.post(
        f"/api/applications/{app_id}/review",
        json={"action": "approve", "reviewer_name": "审计员", "review_comment": "审核意见记录"},
    )

    progress = client.get(f"/api/applications/progress?application_no={no}&phone=13800000011").json()
    assert progress["review_logs"] is not None
    assert len(progress["review_logs"]) == 1
    log = progress["review_logs"][0]
    assert log["action"] == "approve"
    assert log["reviewer_name"] == "审计员"
    assert log["review_comment"] == "审核意见记录"
    assert log["from_status"] == "pending"
    assert log["to_status"] == "approved"


def test_rejected_plot_can_be_reapplied(client):
    no = apply_and_get_no(client, 1, "驳回测试", "13800000022")
    app_id = [a["id"] for a in client.get("/api/applications?status=pending").json()["items"] if a["application_no"] == no][0]

    reject_resp = client.post(
        f"/api/applications/{app_id}/review",
        json={"action": "reject", "reviewer_name": "管理员", "review_comment": "不符"},
    )
    assert reject_resp.status_code == 200
    assert reject_resp.json()["plot"]["status"] == "available"

    re_apply = client.post("/api/plots/1/apply", json={"applicant_name": "新居民", "applicant_phone": "13800000033"})
    assert re_apply.status_code == 200
    assert re_apply.json()["plot"]["status"] == "locked"


def test_e2e_apply_query_approve_flow(client):
    apply_resp = client.post("/api/plots/2/apply", json={
        "applicant_name": "端到端用户",
        "applicant_phone": "13800000044",
        "intended_crops": "番茄",
    })
    assert apply_resp.status_code == 200
    app_no = apply_resp.json()["application"]["application_no"]
    assert app_no.startswith("APP-")

    progress1 = client.get(f"/api/applications/progress?application_no={app_no}&phone=13800000044")
    assert progress1.status_code == 200
    assert progress1.json()["status"] == "pending"
    assert progress1.json()["status_label"] == "待审核"
    assert progress1.json()["plot"]["status"] == "locked"

    app_id = progress1.json()["id"]
    review_resp = client.post(
        f"/api/applications/{app_id}/review",
        json={"action": "approve", "reviewer_name": "系统管理员", "review_comment": "同意"},
    )
    assert review_resp.status_code == 200
    assert review_resp.json()["plot"]["status"] == "adopted"

    progress2 = client.get(f"/api/applications/progress?application_no={app_no}&phone=13800000044")
    assert progress2.json()["status"] == "approved"
    assert progress2.json()["status_label"] == "已通过"
    assert progress2.json()["reviewer_name"] == "系统管理员"
    assert progress2.json()["plot"]["status"] == "adopted"

    apply_again = client.post("/api/plots/2/apply", json={"applicant_name": "后来者", "applicant_phone": "13800000055"})
    assert apply_again.status_code == 409
    assert "已认养" in apply_again.json()["detail"]


def test_approve_seed_application(client):
    resp = client.post(
        "/api/applications/1/review",
        json={"action": "approve", "reviewer_name": "初始管理员"},
    )
    assert resp.status_code == 200
    assert resp.json()["plot"]["status"] == "adopted"


def test_application_status_label_in_list(client):
    no = apply_and_get_no(client, 1, "标签测试", "13800000066")
    resp = client.get("/api/applications?status=pending")
    items = resp.json()["items"]
    target = [a for a in items if a["application_no"] == no][0]
    assert target["status_label"] == "待审核"
    assert target["plot"] is not None
    assert "area_sqm" in target["plot"]


def test_area_remains_square_meters_after_review(client):
    no = apply_and_get_no(client, 2, "面积测试", "13800000077")
    app_id = [a["id"] for a in client.get("/api/applications?status=pending").json()["items"] if a["application_no"] == no][0]
    client.post(f"/api/applications/{app_id}/review", json={"action": "approve", "reviewer_name": "管理员"})

    plot = client.get("/api/plots/2").json()
    area = float(plot["area_sqm"])
    assert area > 0
    assert "㎡" not in str(area)

from fastapi.testclient import TestClient
from app.main import app
from app.weather import set_demo_cyclone_warning


client = TestClient(app)


def test_ratan_three_minute_demo_flow():
    # 1. Seed Ratan's test field
    res = client.post("/api/demo/seed-ratan")
    assert res.status_code == 200
    field_id = res.json()["field_id"]

    # 2. Report paddy leaf spots in Bengali
    rep = client.post(
        "/api/report",
        json={
            "farmer_id": "ratan",
            "field_id": field_id,
            "message_bn": "আমার ধানের পাতায় বাদামি দাগ দেখা যাচ্ছে। কী করব?",
        },
    )
    assert rep.status_code == 200
    data = rep.json()
    assert data["refer_extension_worker"] is True
    assert data["follow_up_days"] == 10
    report_id = data["report_id"]

    # 3. Return later & retrieve Geniffy briefing
    brief = client.get("/api/briefing/ratan")
    assert brief.status_code == 200
    assert brief.json()["briefing"]["pending_follow_up"] is not None
    assert brief.json()["follow_up_question_bn"] is not None

    # 4. Continue: Ratan reports spots decreased
    fu = client.post(
        "/api/follow-up",
        json={
            "farmer_id": "ratan",
            "field_id": field_id,
            "report_id": report_id,
            "outcome": "decreased",
        },
    )
    assert fu.status_code == 200
    assert fu.json()["refer_extension_worker"] is False

    # 5. Clean up memory
    deleted = client.delete("/api/memory/ratan")
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] == "all"


def test_cyclone_warning_prevents_field_visit():
    client.post("/api/demo/seed-ratan")
    set_demo_cyclone_warning(True)
    try:
        rep = client.post(
            "/api/report",
            json={
                "farmer_id": "ratan",
                "field_id": "field-ratan-paddy",
                "message_bn": "আমার ধানের পাতায় বাদামি দাগ দেখা যাচ্ছে।",
            },
        )
        assert rep.status_code == 200
        assert "মাঠে যাবেন না" in rep.json()["advice_bn"]
    finally:
        set_demo_cyclone_warning(False)
        client.delete("/api/memory/ratan")

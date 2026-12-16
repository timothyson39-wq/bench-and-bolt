import sqlite3
from contextlib import closing
import pytest
from app import create_app
from workflow import allowed

job = dict(rider="Rider A", bike_type="city", problem="Wheel noise")
repair = dict(diagnosis="Loose fitting", work_done="Adjusted fitting", fee="45.09")


@pytest.fixture
def desk(tmp_path):
    path = tmp_path / "shop.db"
    client = create_app(path).test_client()
    client.post("/inquiries", data=job)
    with closing(sqlite3.connect(path)) as db:
        db.row_factory = sqlite3.Row
        yield client, lambda: dict(db.execute("SELECT * FROM inquiry WHERE id=1").fetchone())


def test_decision_matrix(desk):
    client, read = desk
    for action in ("complete", "estimate", "unknown"):
        original = read()
        assert client.post("/inquiries/1/"+action, data=repair).status_code == 422
        assert read() == original
    assert client.post("/inquiries/1/accept").status_code == 303
    before = read()
    assert before["status"] == "Accepted" and before["estimate_day"] is None
    for action in ("complete", "decline", "accept", "estimate"):
        assert client.post("/inquiries/1/"+action, data=repair).status_code == 422
        assert read() == before
    assert client.post("/inquiries/1/estimate", data={"estimate_day":"2026-02-30"}).status_code == 422
    for day in ("2026-12-18", "2026-12-19"):
        assert client.post("/inquiries/1/estimate", data={"estimate_day":day}).status_code == 303
        assert read()["estimate_day"] == day
    assert client.post("/inquiries/1/complete", data=repair).status_code == 303
    final = read()
    assert final["fee_cents"] == 4509 and final["completed_at"]
    for action in ("estimate","accept","decline","complete"):
        assert client.post("/inquiries/1/"+action, data=repair).status_code == 422
        assert read() == final
    assert "$45.09" in client.get("/history").text
    assert "$45.09" in client.get("/inquiries/1").text
    assert "<summary>" not in client.get("/").text


@pytest.mark.parametrize("field,value", [
    ("diagnosis","  "), ("work_done",""), ("fee",""), ("fee","-2"),
    ("fee","0.123"), ("fee","NaN"), ("fee","1e9")])
def test_completion_requires_valid_fields(desk, field, value):
    client, read = desk
    client.post("/inquiries/1/accept")
    client.post("/inquiries/1/estimate", data={"estimate_day":"2026-12-22"})
    original = read()
    assert client.post("/inquiries/1/complete", data={**repair,field:value}).status_code == 422
    assert read() == original


def test_history_and_calendar(desk):
    client, read = desk
    client.post("/inquiries/1/decline")
    row = read()
    assert row["status"] == "Declined"
    assert client.post("/inquiries/1/accept").status_code == 422
    assert read() == row
    for day in ("2026-12-18","2026-12-17","2026-12-18"):
        client.post("/inquiries", data=dict(job, preferred_day=day))
    assert client.get("/?q=Rider").text.count("<summary>") == 4
    assert client.get("/history").text.count("<summary>") == 1
    assert client.get("/?kind=preferred_day&day=2026-12-18").text.count("<summary>") == 2
    assert '2026-12-18 Preferred 2' in client.get("/calendar?month=2026-12").text
    html = client.get("/?sort=preferred_day").text
    assert html.index("BB-0003") < html.index("BB-0004")
    assert client.get("/?status=Accepted").text.count("<summary>") == 0


def test_inline_vs_shared_policy():
    for status in ["Pending review","Accepted","Declined","Completed"]:
        for estimate in (None, "2026-12-21"):
            for action in ("accept","decline","estimate","complete"):
                inline = ((status == "Pending review" and action in ("accept","decline"))
                          or (status == "Accepted" and action == "estimate")
                          or (status == "Accepted" and action == "complete" and bool(estimate)))
                assert inline == allowed(dict(status=status, estimate_day=estimate), action)


def test_receipt_isolation_and_states(desk):
    client, read = desk
    client.post("/inquiries", data=dict(job, rider="Rider B", problem="Different problem"))

    def slip():
        result = client.get("/inquiries/1/receipt")
        assert result.status_code == 200
        for missing in ("Rider B", "BB-0002", "Different problem", "<form"):
            assert missing not in result.text
        for item in ("BB-0001", "Rider A", "Model not recorded", read()["status"]):
            assert item in result.text
        return result.text

    assert "No appointment" in slip()
    client.post("/inquiries/1/accept")
    assert "Estimate required" in slip()
    client.post("/inquiries/1/estimate", data={"estimate_day":"2026-12-19"})
    assert "Dec 19, 2026" in slip()
    client.post("/inquiries/1/complete", data=repair)
    assert "$45.09" in slip() and "Adjusted fitting" in slip()
    client.post("/inquiries/2/decline")
    declined = client.get("/inquiries/2/receipt").text
    assert "No repair is scheduled" in declined and "Final fee" not in declined
    assert client.get("/inquiries/999/receipt").status_code == 404

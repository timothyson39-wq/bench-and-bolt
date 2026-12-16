import pytest
from app import create_app, validate

valid = dict(rider="Rider A", bike_type="city", problem="Wheel noise")


def test_duplicate_names_and_restart(tmp_path):
    path = tmp_path / "shop.sqlite"
    client = create_app(path).test_client()
    for i in (1, 2):
        response = client.post("/inquiries", data=valid, follow_redirects=True)
        assert response.status_code == 200
        assert f"BB-000{i}" in response.text
        assert "Pending review" in response.text
    reopened = create_app(path).test_client()
    assert reopened.get("/?q=rIdEr").text.count("<summary>") == 2
    result = reopened.get("/?q=bb-0001").text
    assert "BB-0001" in result and "BB-0002" not in result
    assert "Wheel noise" in result and "No preference" in result
    assert reopened.get("/inquiries/3").status_code == 404


@pytest.mark.parametrize("field,value", [
    ("rider", " "), ("bike_type", "cargo"), ("problem", " \t"),
    ("problem", "x"*241), ("preferred_day", "2026-02-30"),
    ("model", "x"*101), ("rider", "x"*81)])
def test_invalid(tmp_path, field, value):
    client = create_app(tmp_path / "test.db").test_client()
    response = client.post("/inquiries", data={**valid, field:value})
    assert response.status_code == 422 and field+"-error" in response.text
    assert "No walk-ins yet" in client.get("/").text


def test_server_controls_and_escaping(tmp_path):
    client = create_app(tmp_path / "test.db").test_client()
    data = dict(valid, status="Completed", model="<script>", preferred_day="2026-12-21")
    assert client.post("/inquiries", data=data, headers={"Origin":"https://example.org"}).status_code == 403
    html = client.post("/inquiries", data=data, follow_redirects=True).text
    assert "Pending review" in html and "Completed" not in html
    assert "&lt;script&gt;" in html and "Dec 21, 2026" in html


def test_pattern_comparison():
    # Compare a short inline predicate with the reusable validator on intake.
    for value, expected in [("",False), ("   ",False), ("a",True),
                            ("x"*240,True), ("x"*241,False)]:
        inline = 0 < len(value.strip()) <= 240
        _, errors = validate(dict(valid, problem=value))
        assert inline == ("problem" not in errors) == expected

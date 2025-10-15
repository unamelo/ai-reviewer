from fastapi.testclient import TestClient

from services.webhook_listener import APP


def test_demo_review_endpoint_returns_outputs():
    client = TestClient(APP)
    resp = client.get("/demo/review")
    assert resp.status_code == 200
    data = resp.json()
    assert data["processed"] is True
    assert isinstance(data.get("inline_count"), int)
    assert "summary" in data


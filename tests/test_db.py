from __future__ import annotations

from fastapi.testclient import TestClient


def test_database_connection(client: TestClient) -> None:
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    response = client.get("/api/v1/db/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert payload["database"] == "xgrowth"
    assert "content_drafts" in payload["tables"]
    assert "publish_log" in payload["tables"]
    assert "content_assets" in payload["tables"]

from __future__ import annotations

import os

from fastapi.testclient import TestClient

from app.config import reset_settings_cache
from app.db import close_pool
from app.main import app


def test_database_exception_returns_503(client: TestClient) -> None:
    close_pool()
    reset_settings_cache()
    original = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = "postgresql://xgrowth:invalid@127.0.0.1:1/xgrowth"
    reset_settings_cache()
    try:
        with TestClient(app) as broken:
            response = broken.get("/api/v1/db/health")
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "database_unavailable"
    finally:
        close_pool()
        if original is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = original
        reset_settings_cache()


def test_missing_content_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/content/00000000-0000-0000-0000-000000000001")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"

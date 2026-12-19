from __future__ import annotations

import os
from collections.abc import Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.config import load_environment, reset_settings_cache
from app.db import close_pool, transaction
from app.main import app

MARKER_PREFIX = "xgrowth-api-test"


@pytest.fixture(scope="session", autouse=True)
def _load_env() -> None:
    load_environment()
    reset_settings_cache()
    if not os.environ.get("DATABASE_URL"):
        pytest.skip("DATABASE_URL is required for integration tests")


@pytest.fixture()
def client() -> Iterator[TestClient]:
    reset_settings_cache()
    with TestClient(app) as test_client:
        yield test_client
    close_pool()
    reset_settings_cache()


@pytest.fixture()
def marker() -> str:
    return f"{MARKER_PREFIX}-{uuid4()}"


@pytest.fixture()
def cleanup_marker(marker: str) -> Iterator[str]:
    yield marker
    like = f"%{marker}%"
    with transaction() as conn:
        conn.execute(
            """
            DELETE FROM publish_log
            WHERE notes LIKE %s
               OR platform_post_id LIKE %s
               OR post_url LIKE %s
            """,
            (like, like, like),
        )
        conn.execute(
            """
            DELETE FROM content_drafts
            WHERE title LIKE %s OR body LIKE %s
            """,
            (like, like),
        )


def create_payload(marker: str) -> dict:
    return {
        "content_type": "SHORT_POST",
        "language": "zh",
        "title": f"{marker} title",
        "body": f"{marker} body",
        "source_urls": [f"https://example.local/{marker}"],
        "visual_brief": "test visual brief",
        "visual_metadata": {"marker": marker, "layout": "card"},
        "status": "DRAFTED",
        "assets": [
            {
                "asset_type": "IMAGE",
                "uri": f"workspace/raw/{marker}.png",
                "alt_text": "verification image",
                "metadata": {"marker": marker},
            }
        ],
    }

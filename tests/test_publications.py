from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import create_payload


def _approve(client: TestClient, content_id: str) -> None:
    review = client.patch(
        f"/api/v1/content/{content_id}/status",
        json={"status": "REVIEW_REQUIRED", "reviewer_notes": "review"},
    )
    assert review.status_code == 200, review.text
    approved = client.patch(
        f"/api/v1/content/{content_id}/status",
        json={"status": "APPROVED", "reviewer_notes": "approved"},
    )
    assert approved.status_code == 200, approved.text


def test_publication_write_and_read(client: TestClient, cleanup_marker: str) -> None:
    created = client.post("/api/v1/content", json=create_payload(cleanup_marker))
    assert created.status_code == 201, created.text
    content_id = created.json()["id"]

    blocked = client.post(
        "/api/v1/publications",
        json={
            "draft_id": content_id,
            "post_url": f"https://example.local/post/{cleanup_marker}",
            "notes": cleanup_marker,
            "data_source": "MANUAL",
        },
    )
    assert blocked.status_code == 409

    _approve(client, content_id)
    published = client.post(
        "/api/v1/publications",
        json={
            "draft_id": content_id,
            "platform_post_id": cleanup_marker,
            "post_url": f"https://example.local/post/{cleanup_marker}",
            "notes": cleanup_marker,
            "data_source": "MANUAL",
            "impressions": 10,
            "engagements": 2,
        },
    )
    assert published.status_code == 201, published.text
    record = published.json()
    assert record["draft_id"] == content_id
    assert record["post_url"].endswith(cleanup_marker)

    listed = client.get("/api/v1/publications", params={"draft_id": content_id})
    assert listed.status_code == 200
    items = listed.json()["items"]
    assert len(items) == 1
    assert items[0]["id"] == record["id"]

    detail = client.get(f"/api/v1/content/{content_id}")
    assert detail.status_code == 200
    assert detail.json()["status"] == "PUBLISHED"
    assert len(detail.json()["publications"]) == 1
    assert len(detail.json()["assets"]) == 1

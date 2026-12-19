from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import create_payload


def test_create_and_read_content(client: TestClient, cleanup_marker: str) -> None:
    created = client.post("/api/v1/content", json=create_payload(cleanup_marker))
    assert created.status_code == 201, created.text
    body = created.json()
    content_id = body["id"]
    assert body["title"] == f"{cleanup_marker} title"
    assert body["status"] == "DRAFTED"
    assert body["visual_metadata"]["marker"] == cleanup_marker
    assert len(body["assets"]) == 1
    assert body["assets"][0]["uri"].endswith(".png")

    detail = client.get(f"/api/v1/content/{content_id}")
    assert detail.status_code == 200
    reread = detail.json()
    assert reread["id"] == content_id
    assert reread["body"] == f"{cleanup_marker} body"
    assert reread["assets"][0]["draft_id"] == content_id
    assert reread["language"] == "zh"

    listed = client.get("/api/v1/content", params={"language": "zh"})
    assert listed.status_code == 200
    ids = [item["id"] for item in listed.json()["items"]]
    assert content_id in ids


def test_update_content_status(client: TestClient, cleanup_marker: str) -> None:
    created = client.post("/api/v1/content", json=create_payload(cleanup_marker))
    assert created.status_code == 201, created.text
    content_id = created.json()["id"]

    invalid = client.patch(
        f"/api/v1/content/{content_id}/status",
        json={"status": "APPROVED"},
    )
    assert invalid.status_code == 409

    review = client.patch(
        f"/api/v1/content/{content_id}/status",
        json={"status": "REVIEW_REQUIRED", "reviewer_notes": "ready for review"},
    )
    assert review.status_code == 200, review.text
    assert review.json()["status"] == "REVIEW_REQUIRED"

    approved = client.patch(
        f"/api/v1/content/{content_id}/status",
        json={"status": "APPROVED", "reviewer_notes": "approved locally"},
    )
    assert approved.status_code == 200, approved.text
    assert approved.json()["status"] == "APPROVED"

    reread = client.get(f"/api/v1/content/{content_id}")
    assert reread.status_code == 200
    assert reread.json()["status"] == "APPROVED"
    assert reread.json()["reviewer_notes"] == "approved locally"

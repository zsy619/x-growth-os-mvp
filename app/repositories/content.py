from __future__ import annotations

from typing import Any
from uuid import UUID

from psycopg import Connection
from psycopg.errors import CheckViolation, ForeignKeyViolation, UniqueViolation
from psycopg.types.json import Jsonb

from app.db import fetch_all, fetch_one
from app.exceptions import ConflictError, NotFoundError
from app.schemas import ContentCreate
from app.status import can_transition

CONTENT_COLUMNS = """
  id, research_item_id, content_type, language, title, body, source_urls,
  visual_brief, visual_metadata, quality_score, status, reviewer_notes,
  created_at, updated_at
"""

ASSET_COLUMNS = "id, draft_id, asset_type, uri, alt_text, metadata, created_at"
PUBLICATION_COLUMNS = """
  id, draft_id, platform_post_id, post_url, published_at, language,
  impressions, engagements, likes, reposts, replies, profile_visits,
  follows, data_source, notes, created_at
"""


def _assets_for_draft(conn: Connection, draft_id: UUID) -> list[dict[str, Any]]:
    return fetch_all(
        conn,
        f"""
        SELECT {ASSET_COLUMNS}
        FROM content_assets
        WHERE draft_id = %s
        ORDER BY created_at ASC
        """,
        (draft_id,),
    )


def _publications_for_draft(conn: Connection, draft_id: UUID) -> list[dict[str, Any]]:
    return fetch_all(
        conn,
        f"""
        SELECT {PUBLICATION_COLUMNS}
        FROM publish_log
        WHERE draft_id = %s
        ORDER BY created_at DESC
        """,
        (draft_id,),
    )


def serialize_content(conn: Connection, row: dict[str, Any]) -> dict[str, Any]:
    data = dict(row)
    data["source_urls"] = list(data.get("source_urls") or [])
    data["visual_metadata"] = dict(data.get("visual_metadata") or {})
    data["assets"] = _assets_for_draft(conn, data["id"])
    data["publications"] = _publications_for_draft(conn, data["id"])
    return data


def insert_asset(conn: Connection, draft_id: UUID, asset: Any) -> dict[str, Any]:
    try:
        row = fetch_one(
            conn,
            f"""
            INSERT INTO content_assets (draft_id, asset_type, uri, alt_text, metadata)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING {ASSET_COLUMNS}
            """,
            (draft_id, asset.asset_type, asset.uri, asset.alt_text, Jsonb(asset.metadata)),
        )
    except (CheckViolation, ForeignKeyViolation, UniqueViolation) as exc:
        raise ConflictError("failed to create content asset") from exc
    if row is None:
        raise ConflictError("failed to create content asset")
    return row


def create_content(conn: Connection, data: ContentCreate) -> dict[str, Any]:
    try:
        row = fetch_one(
            conn,
            f"""
            INSERT INTO content_drafts (
              research_item_id, content_type, language, title, body, source_urls,
              visual_brief, visual_metadata, quality_score, status, reviewer_notes
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING {CONTENT_COLUMNS}
            """,
            (
                data.research_item_id,
                data.content_type,
                data.language,
                data.title,
                data.body,
                data.source_urls,
                data.visual_brief,
                Jsonb(data.visual_metadata),
                data.quality_score,
                data.status,
                data.reviewer_notes,
            ),
        )
    except (CheckViolation, ForeignKeyViolation, UniqueViolation) as exc:
        raise ConflictError("failed to create content") from exc
    if row is None:
        raise ConflictError("failed to create content")
    for asset in data.assets:
        insert_asset(conn, row["id"], asset)
    return serialize_content(conn, row)


def get_content(conn: Connection, content_id: UUID) -> dict[str, Any]:
    row = fetch_one(
        conn,
        f"SELECT {CONTENT_COLUMNS} FROM content_drafts WHERE id = %s",
        (content_id,),
    )
    if row is None:
        raise NotFoundError(f"content not found: {content_id}")
    return serialize_content(conn, row)


def list_content(
    conn: Connection,
    *,
    status: str | None,
    language: str | None,
    content_type: str | None,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    clauses = ["TRUE"]
    params: list[Any] = []
    if status:
        clauses.append("status = %s")
        params.append(status)
    if language:
        clauses.append("language = %s")
        params.append(language)
    if content_type:
        clauses.append("content_type = %s")
        params.append(content_type)
    where_sql = " AND ".join(clauses)
    total_row = fetch_one(
        conn,
        f"SELECT COUNT(*) AS total FROM content_drafts WHERE {where_sql}",
        tuple(params),
    )
    rows = fetch_all(
        conn,
        f"""
        SELECT {CONTENT_COLUMNS}
        FROM content_drafts
        WHERE {where_sql}
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """,
        tuple([*params, limit, offset]),
    )
    return {
        "items": [serialize_content(conn, row) for row in rows],
        "total": int(total_row["total"] if total_row else 0),
        "limit": limit,
        "offset": offset,
    }


def update_content_status(
    conn: Connection,
    content_id: UUID,
    status: str,
    reviewer_notes: str | None,
) -> dict[str, Any]:
    current = fetch_one(
        conn,
        "SELECT id, status FROM content_drafts WHERE id = %s FOR UPDATE",
        (content_id,),
    )
    if current is None:
        raise NotFoundError(f"content not found: {content_id}")
    if not can_transition(current["status"], status):
        raise ConflictError(f"invalid status transition: {current['status']} -> {status}")
    try:
        row = fetch_one(
            conn,
            f"""
            UPDATE content_drafts
            SET status = %s,
                reviewer_notes = COALESCE(%s, reviewer_notes),
                updated_at = NOW()
            WHERE id = %s
            RETURNING {CONTENT_COLUMNS}
            """,
            (status, reviewer_notes, content_id),
        )
    except CheckViolation as exc:
        raise ConflictError(f"invalid status transition: {current['status']} -> {status}") from exc
    if row is None:
        raise NotFoundError(f"content not found: {content_id}")
    return serialize_content(conn, row)

from __future__ import annotations

from typing import Any
from uuid import UUID

from psycopg import Connection
from psycopg.errors import CheckViolation, ForeignKeyViolation, UniqueViolation

from app.db import fetch_all, fetch_one
from app.exceptions import ConflictError, NotFoundError
from app.schemas import PublicationCreate

PUBLICATION_COLUMNS = """
  id, draft_id, platform_post_id, post_url, published_at, language,
  impressions, engagements, likes, reposts, replies, profile_visits,
  follows, data_source, notes, created_at
"""


def create_publication(conn: Connection, data: PublicationCreate) -> dict[str, Any]:
    draft = fetch_one(
        conn,
        "SELECT id, status, language FROM content_drafts WHERE id = %s FOR UPDATE",
        (data.draft_id,),
    )
    if draft is None:
        raise NotFoundError(f"content not found: {data.draft_id}")
    if draft["status"] != "APPROVED":
        raise ConflictError(
            f"publication requires APPROVED content, current status: {draft['status']}"
        )
    existing = fetch_one(
        conn,
        "SELECT id FROM publish_log WHERE draft_id = %s",
        (data.draft_id,),
    )
    if existing is not None:
        raise ConflictError(f"publication already recorded for content: {data.draft_id}")

    language = data.language or draft["language"]
    try:
        row = fetch_one(
            conn,
            f"""
            INSERT INTO publish_log (
              draft_id, platform_post_id, post_url, published_at, language,
              impressions, engagements, likes, reposts, replies, profile_visits,
              follows, data_source, notes
            ) VALUES (%s, %s, %s, COALESCE(%s, NOW()), %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING {PUBLICATION_COLUMNS}
            """,
            (
                data.draft_id,
                data.platform_post_id,
                data.post_url,
                data.published_at,
                language,
                data.impressions,
                data.engagements,
                data.likes,
                data.reposts,
                data.replies,
                data.profile_visits,
                data.follows,
                data.data_source,
                data.notes,
            ),
        )
    except (CheckViolation, ForeignKeyViolation, UniqueViolation) as exc:
        raise ConflictError("failed to record publication") from exc
    if row is None:
        raise ConflictError("failed to record publication")

    fetch_one(
        conn,
        """
        UPDATE content_drafts
        SET status = 'PUBLISHED', updated_at = NOW()
        WHERE id = %s
        RETURNING id
        """,
        (data.draft_id,),
    )
    return row


def list_publications(
    conn: Connection,
    *,
    draft_id: UUID | None,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    if draft_id is None:
        total_row = fetch_one(conn, "SELECT COUNT(*) AS total FROM publish_log")
        rows = fetch_all(
            conn,
            f"""
            SELECT {PUBLICATION_COLUMNS}
            FROM publish_log
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s
            """,
            (limit, offset),
        )
    else:
        total_row = fetch_one(
            conn,
            "SELECT COUNT(*) AS total FROM publish_log WHERE draft_id = %s",
            (draft_id,),
        )
        rows = fetch_all(
            conn,
            f"""
            SELECT {PUBLICATION_COLUMNS}
            FROM publish_log
            WHERE draft_id = %s
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s
            """,
            (draft_id, limit, offset),
        )
    return {
        "items": rows,
        "total": int(total_row["total"] if total_row else 0),
        "limit": limit,
        "offset": offset,
    }

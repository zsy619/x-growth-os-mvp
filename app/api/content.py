from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.db import transaction
from app.exceptions import AppError
from app.repositories import content as content_repo
from app.schemas import ContentCreate, ContentListOut, ContentOut, ContentStatusUpdate
from app.status import CONTENT_LANGUAGES, CONTENT_STATUSES, CONTENT_TYPES

router = APIRouter(prefix="/api/v1/content", tags=["content"])


@router.post("", response_model=ContentOut, status_code=201)
def create_content(payload: ContentCreate) -> dict:
    with transaction() as conn:
        return content_repo.create_content(conn, payload)


@router.get("", response_model=ContentListOut)
def list_content(
    status: str | None = None,
    language: str | None = None,
    content_type: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> dict:
    if status is not None and status not in CONTENT_STATUSES:
        raise AppError(f"status must be one of {', '.join(CONTENT_STATUSES)}")
    if language is not None and language not in CONTENT_LANGUAGES:
        raise AppError(f"language must be one of {', '.join(CONTENT_LANGUAGES)}")
    if content_type is not None and content_type not in CONTENT_TYPES:
        raise AppError(f"content_type must be one of {', '.join(CONTENT_TYPES)}")
    with transaction() as conn:
        return content_repo.list_content(
            conn,
            status=status,
            language=language,
            content_type=content_type,
            limit=limit,
            offset=offset,
        )


@router.get("/{content_id}", response_model=ContentOut)
def get_content(content_id: UUID) -> dict:
    with transaction() as conn:
        return content_repo.get_content(conn, content_id)


@router.patch("/{content_id}/status", response_model=ContentOut)
def update_content_status(content_id: UUID, payload: ContentStatusUpdate) -> dict:
    with transaction() as conn:
        return content_repo.update_content_status(
            conn, content_id, payload.status, payload.reviewer_notes
        )

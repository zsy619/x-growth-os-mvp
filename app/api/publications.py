from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.db import transaction
from app.repositories import publications as publication_repo
from app.schemas import PublicationCreate, PublicationListOut, PublicationOut

router = APIRouter(prefix="/api/v1/publications", tags=["publications"])


@router.post("", response_model=PublicationOut, status_code=201)
def create_publication(payload: PublicationCreate) -> dict:
    with transaction() as conn:
        return publication_repo.create_publication(conn, payload)


@router.get("", response_model=PublicationListOut)
def list_publications(
    draft_id: UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> dict:
    with transaction() as conn:
        return publication_repo.list_publications(
            conn, draft_id=draft_id, limit=limit, offset=offset
        )

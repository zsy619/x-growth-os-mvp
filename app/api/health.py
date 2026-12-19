from __future__ import annotations

from fastapi import APIRouter

from app.db import check_database

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "x-growth-os"}


@router.get("/api/v1/db/health")
def db_health() -> dict:
    return check_database()

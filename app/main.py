from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg import Error as PsycopgError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api import content, health, publications
from app.config import get_settings
from app.db import close_pool, init_pool
from app.exceptions import AppError, DatabaseUnavailableError
from app.logging_setup import configure_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    get_settings()
    try:
        init_pool()
    except Exception:
        logger.exception("PostgreSQL pool failed to start")
    logger.info("X Growth OS API started")
    try:
        yield
    finally:
        close_pool()
        logger.info("X Growth OS API stopped")


app = FastAPI(title="X Growth OS API", version="0.2.0", lifespan=lifespan)
app.include_router(health.router)
app.include_router(content.router)
app.include_router(publications.router)


@app.exception_handler(AppError)
async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message}},
    )


@app.exception_handler(DatabaseUnavailableError)
async def handle_db_error(_: Request, exc: DatabaseUnavailableError) -> JSONResponse:
    logger.error("Database unavailable: %s", exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message}},
    )


@app.exception_handler(PsycopgError)
async def handle_psycopg_error(_: Request, exc: PsycopgError) -> JSONResponse:
    sqlstate = getattr(exc, "sqlstate", None)
    logger.warning("Database query error sqlstate=%s", sqlstate)
    if sqlstate and str(sqlstate).startswith("08"):
        return JSONResponse(
            status_code=503,
            content={"error": {"code": "database_unavailable", "message": "database connection failed"}},
        )
    if sqlstate in {"23503", "23505", "23514"}:
        return JSONResponse(
            status_code=409,
            content={"error": {"code": "conflict", "message": "database constraint rejected the write"}},
        )
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "database_error", "message": "database query failed"}},
    )


@app.exception_handler(Exception)
async def handle_unexpected(_: Request, exc: Exception) -> JSONResponse:
    if isinstance(exc, (StarletteHTTPException, RequestValidationError)):
        raise exc
    logger.exception("Unhandled application error")
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "internal_error", "message": "internal server error"}},
    )

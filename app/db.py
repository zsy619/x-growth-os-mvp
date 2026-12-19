from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from psycopg import Connection, Error, OperationalError
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool, PoolTimeout

from app.config import Settings, get_settings
from app.exceptions import DatabaseUnavailableError

logger = logging.getLogger(__name__)

_pool: ConnectionPool | None = None


def init_pool(settings: Settings | None = None) -> ConnectionPool:
    global _pool
    settings = settings or get_settings()
    if _pool is not None:
        return _pool
    logger.info("Opening PostgreSQL pool for %s", settings.redacted_database_url)
    _pool = ConnectionPool(
        conninfo=settings.database_url,
        min_size=settings.db_pool_min,
        max_size=settings.db_pool_max,
        timeout=settings.db_pool_timeout,
        kwargs={"row_factory": dict_row},
        open=True,
    )
    return _pool


def close_pool() -> None:
    global _pool
    if _pool is None:
        return
    logger.info("Closing PostgreSQL pool")
    _pool.close()
    _pool = None


def get_pool() -> ConnectionPool:
    if _pool is None:
        try:
            return init_pool()
        except Exception as exc:
            logger.exception("Database connection failed")
            raise DatabaseUnavailableError("database connection failed") from exc
    return _pool


def _is_connection_error(exc: BaseException) -> bool:
    sqlstate = getattr(exc, "sqlstate", None)
    if isinstance(exc, (PoolTimeout, OperationalError)):
        return True
    return bool(sqlstate) and str(sqlstate).startswith("08")


@contextmanager
def connection() -> Iterator[Connection]:
    try:
        with get_pool().connection() as conn:
            yield conn
    except DatabaseUnavailableError:
        raise
    except (PoolTimeout, OperationalError) as exc:
        logger.exception("Database connection failed")
        raise DatabaseUnavailableError("database connection failed") from exc
    except Error as exc:
        if _is_connection_error(exc):
            logger.exception("Database connection failed")
            raise DatabaseUnavailableError("database connection failed") from exc
        raise


@contextmanager
def transaction() -> Iterator[Connection]:
    with connection() as conn:
        with conn.transaction():
            yield conn


def fetch_one(
    conn: Connection,
    sql: str,
    params: tuple[Any, ...] | list[Any] | None = None,
) -> dict[str, Any] | None:
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def fetch_all(
    conn: Connection,
    sql: str,
    params: tuple[Any, ...] | list[Any] | None = None,
) -> list[dict[str, Any]]:
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return list(cur.fetchall())


def execute(
    conn: Connection,
    sql: str,
    params: tuple[Any, ...] | list[Any] | None = None,
) -> None:
    with conn.cursor() as cur:
        cur.execute(sql, params)


def check_database() -> dict[str, Any]:
    try:
        with connection() as conn:
            info = fetch_one(
                conn,
                """
                SELECT
                  current_database() AS database,
                  current_user AS db_user,
                  NOW() AS checked_at
                """,
            )
            tables = fetch_all(
                conn,
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
                ORDER BY table_name
                """,
            )
    except DatabaseUnavailableError:
        raise
    except Exception as exc:
        logger.exception("Database health check failed")
        raise DatabaseUnavailableError("database health check failed") from exc

    if info is None:
        raise DatabaseUnavailableError("database health check failed")

    checked_at = info["checked_at"]
    return {
        "ok": True,
        "database": info["database"],
        "user": info["db_user"],
        "checked_at": checked_at.isoformat() if hasattr(checked_at, "isoformat") else str(checked_at),
        "tables": [row["table_name"] for row in tables],
    }

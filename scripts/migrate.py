from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import get_settings
from app.db import close_pool, fetch_all, fetch_one, init_pool, transaction
from app.logging_setup import configure_logging

MIGRATIONS_DIR = ROOT / "database" / "migrations"


def applied_versions(conn) -> set[str]:
    exists = fetch_one(
        conn,
        """
        SELECT 1 AS ok
        FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'schema_migrations'
        """,
    )
    if not exists:
        return set()
    rows = fetch_all(conn, "SELECT version FROM schema_migrations")
    return {row["version"] for row in rows}


def apply_migrations() -> list[str]:
    applied: list[str] = []
    with transaction() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
              version TEXT PRIMARY KEY,
              applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
        done = applied_versions(conn)
        for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            if path.name in done:
                continue
            conn.execute(path.read_text(encoding="utf-8"))
            conn.execute(
                """
                INSERT INTO schema_migrations (version)
                VALUES (%s)
                ON CONFLICT (version) DO NOTHING
                """,
                (path.name,),
            )
            applied.append(path.name)
    return applied


def main() -> None:
    configure_logging()
    get_settings()
    init_pool()
    try:
        applied = apply_migrations()
    finally:
        close_pool()
    if applied:
        print("Applied migrations:")
        for name in applied:
            print("-", name)
    else:
        print("No pending migrations.")


if __name__ == "__main__":
    main()

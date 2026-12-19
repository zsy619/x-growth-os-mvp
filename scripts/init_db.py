from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import get_settings
from app.db import close_pool, fetch_one, init_pool, transaction
from scripts.migrate import apply_migrations

schema = ROOT / "database" / "schema.sql"


def main() -> None:
    settings = get_settings()
    init_pool(settings)
    try:
        with transaction() as conn:
            exists = fetch_one(
                conn,
                """
                SELECT 1 AS ok
                FROM information_schema.tables
                WHERE table_schema = 'public' AND table_name = 'content_drafts'
                """,
            )
            if not exists:
                conn.execute(schema.read_text(encoding="utf-8"))
                print("X Growth OS schema initialized.")
            else:
                print("Existing schema detected; base tables were left unchanged.")
        applied = apply_migrations()
        if applied:
            print("Applied migrations:")
            for name in applied:
                print("-", name)
        else:
            print("No pending migrations.")
    finally:
        close_pool()


if __name__ == "__main__":
    main()

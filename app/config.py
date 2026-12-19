from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse, urlunparse

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]


def load_environment() -> None:
    load_dotenv(ROOT_DIR / ".env", override=False)


def redact_database_url(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.password:
        return url
    netloc = parsed.netloc.replace(f":{parsed.password}", ":***")
    return urlunparse(parsed._replace(netloc=netloc))


@dataclass(frozen=True)
class Settings:
    database_url: str
    db_pool_min: int
    db_pool_max: int
    db_pool_timeout: float
    api_host: str
    api_port: int
    log_level: str
    timezone: str

    @property
    def redacted_database_url(self) -> str:
        return redact_database_url(self.database_url)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_environment()
    database_url = os.environ.get("DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError("DATABASE_URL is required")

    pool_min = int(os.environ.get("DB_POOL_MIN", "1"))
    pool_max = int(os.environ.get("DB_POOL_MAX", "10"))
    if pool_min < 1 or pool_max < pool_min:
        raise RuntimeError("DB_POOL_MIN/DB_POOL_MAX are invalid")

    return Settings(
        database_url=database_url,
        db_pool_min=pool_min,
        db_pool_max=pool_max,
        db_pool_timeout=float(os.environ.get("DB_POOL_TIMEOUT", "10")),
        api_host=os.environ.get("API_HOST", "127.0.0.1"),
        api_port=int(os.environ.get("API_PORT", "8000")),
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        timezone=os.environ.get("TIMEZONE", "UTC"),
    )


def reset_settings_cache() -> None:
    get_settings.cache_clear()

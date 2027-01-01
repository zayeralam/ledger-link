"""Environment-backed application configuration."""

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True, slots=True)
class Settings:
    """Runtime settings required by the backend foundation."""

    database_url: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load settings once per process."""
    return Settings(
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://ledgerlink:ledgerlink_dev_only@localhost:5432/ledgerlink",
        )
    )

"""Environment-backed application configuration."""

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True, slots=True)
class Settings:
    """Runtime settings required by the backend."""

    database_url: str
    jwt_secret: str
    jwt_issuer: str
    jwt_audience: str
    access_token_minutes: int


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load settings once per process."""
    return Settings(
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://ledgerlink:ledgerlink_dev_only@localhost:5432/ledgerlink",
        ),
        jwt_secret=os.getenv(
            "JWT_SECRET",
            "local-development-only-change-this-secret-before-deployment",
        ),
        jwt_issuer=os.getenv("JWT_ISSUER", "ledgerlink-api"),
        jwt_audience=os.getenv("JWT_AUDIENCE", "ledgerlink-client"),
        access_token_minutes=int(os.getenv("ACCESS_TOKEN_MINUTES", "30")),
    )

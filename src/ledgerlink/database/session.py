"""SQLAlchemy engine and session factory."""

from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from ledgerlink.config import get_settings


@lru_cache(maxsize=1)
def get_engine():
    """Create the process-wide engine without opening a connection."""
    return create_engine(get_settings().database_url, pool_pre_ping=True)


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Return the process-wide session factory."""
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_db():
    """Yield a database session and always close it."""
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()

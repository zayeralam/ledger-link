"""Operational health endpoints."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from ledgerlink import __version__
from ledgerlink.database.session import get_engine

router = APIRouter(tags=["health"])


@router.get("/health", summary="Check API liveness")
def health_check() -> dict[str, str]:
    """Return process liveness without claiming database readiness."""
    return {
        "status": "ok",
        "service": "ledgerlink-api",
        "version": __version__,
    }


@router.get("/ready", summary="Check API and database readiness")
def readiness_check() -> dict[str, str]:
    """Return readiness only when the configured database accepts a query."""
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database is not ready",
        ) from exc

    return {"status": "ready", "database": "ok"}

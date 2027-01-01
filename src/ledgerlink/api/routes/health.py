"""Operational health endpoint."""

from fastapi import APIRouter

from ledgerlink import __version__

router = APIRouter(tags=["health"])


@router.get("/health", summary="Check API liveness")
def health_check() -> dict[str, str]:
    """Return process liveness without claiming database readiness."""
    return {
        "status": "ok",
        "service": "ledgerlink-api",
        "version": __version__,
    }

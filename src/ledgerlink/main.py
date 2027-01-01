"""FastAPI application entry point."""

from fastapi import FastAPI

from ledgerlink import __version__
from ledgerlink.api.routes.auth import router as auth_router
from ledgerlink.api.routes.health import router as health_router
from ledgerlink.api.routes.organizations import router as organizations_router


def create_app() -> FastAPI:
    """Build and configure the LedgerLink API application."""
    application = FastAPI(
        title="LedgerLink API",
        description="API for the LedgerLink financial operations platform.",
        version=__version__,
        redoc_url=None,
    )
    application.include_router(health_router)
    application.include_router(auth_router)
    application.include_router(organizations_router)
    return application


app = create_app()

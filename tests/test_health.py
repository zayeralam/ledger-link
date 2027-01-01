"""Tests for operational health endpoints."""

from sqlalchemy import create_engine
from fastapi.testclient import TestClient

from ledgerlink.main import app

client = TestClient(app)


def test_health_endpoint_returns_liveness_and_version() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "ledgerlink-api",
        "version": "0.1.0",
    }


def test_readiness_endpoint_checks_database(monkeypatch) -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    monkeypatch.setattr("ledgerlink.api.routes.health.get_engine", lambda: engine)

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ok"}
    engine.dispose()


def test_openapi_document_is_available() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "LedgerLink API"

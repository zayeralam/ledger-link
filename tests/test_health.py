"""Tests for the operational health endpoint."""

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


def test_openapi_document_is_available() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "LedgerLink API"

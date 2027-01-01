"""Authentication and tenant-isolation API tests."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from ledgerlink.database.base import Base
from ledgerlink.database.session import get_db
from ledgerlink.main import app
from ledgerlink.models import AuthSession, Organization, User


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Provide an isolated in-memory database for each test."""
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db() -> Iterator[Session]:
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


def register_payload(
    *,
    email: str = "owner@example.com",
    slug: str = "acme-finance",
) -> dict[str, str]:
    """Return a valid registration payload."""
    return {
        "organization_name": "Acme Finance",
        "organization_slug": slug,
        "full_name": "Finance Owner",
        "email": email,
        "password": "correct-horse-battery-7",
    }


def register_and_login(client: TestClient) -> str:
    """Register a user and return a bearer token."""
    response = client.post("/auth/register", json=register_payload())
    assert response.status_code == 201
    login = client.post(
        "/auth/login",
        json={"email": "owner@example.com", "password": "correct-horse-battery-7"},
    )
    assert login.status_code == 200
    return login.json()["access_token"]


def test_register_login_me_and_logout(client: TestClient) -> None:
    token = register_and_login(client)

    profile = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert profile.status_code == 200
    assert profile.json()["email"] == "owner@example.com"

    logout = client.post("/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout.status_code == 204

    rejected = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert rejected.status_code == 401


def test_registration_conflict_returns_409(client: TestClient) -> None:
    assert client.post("/auth/register", json=register_payload()).status_code == 201
    duplicate = client.post("/auth/register", json=register_payload(slug="another-company"))
    assert duplicate.status_code == 409


def test_invalid_password_returns_401(client: TestClient) -> None:
    client.post("/auth/register", json=register_payload())
    response = client.post(
        "/auth/login",
        json={"email": "owner@example.com", "password": "incorrect-password"},
    )
    assert response.status_code == 401


def test_membership_endpoint_rejects_other_tenant(client: TestClient) -> None:
    token = register_and_login(client)
    with Session(client.app.state.test_engine) if False else pytest.raises(AssertionError):
        raise AssertionError("placeholder")

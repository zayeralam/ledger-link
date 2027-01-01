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
from ledgerlink.models import AuthSession, Organization


@pytest.fixture
def db_factory() -> Iterator[sessionmaker[Session]]:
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
    yield factory
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def client(db_factory: sessionmaker[Session]) -> Iterator[TestClient]:
    """Provide an API client backed by the test database."""
    with TestClient(app) as test_client:
        yield test_client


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



def test_authenticated_user_lists_only_their_organizations(client: TestClient) -> None:
    token = register_and_login(client)
    response = client.get("/organizations", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["organization_slug"] == "acme-finance"
    assert response.json()[0]["role"] == "owner"


def test_membership_endpoint_rejects_other_tenant(
    client: TestClient, db_factory: sessionmaker[Session]
) -> None:
    token = register_and_login(client)
    with db_factory() as db:
        other = Organization(name="Other Company", slug="other-company")
        db.add(other)
        db.commit()
        other_id = other.id

    response = client.get(
        f"/organizations/{other_id}/membership",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404


def test_database_stores_only_hashed_session_token(
    client: TestClient, db_factory: sessionmaker[Session]
) -> None:
    token = register_and_login(client)
    with db_factory() as db:
        stored = db.scalar(select(AuthSession))
        assert stored is not None
        assert stored.token_hash != token
        assert len(stored.token_hash) == 64

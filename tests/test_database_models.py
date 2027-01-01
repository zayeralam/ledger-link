"""Tests for identity model constraints and relationships."""

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ledgerlink.database.base import Base
from ledgerlink.models import Membership, Organization, User


@pytest.fixture
def session():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        yield db
    engine.dispose()


def test_organization_user_and_membership_persist(session: Session) -> None:
    organization = Organization(name="Acme Finance", slug="acme-finance")
    user = User(email="  FINANCE@EXAMPLE.COM ", full_name=" Finance Admin ")
    session.add(Membership(organization=organization, user=user, role="owner"))
    session.commit()

    saved_user = session.scalar(select(User).where(User.email == "finance@example.com"))
    saved_membership = session.scalar(select(Membership))

    assert saved_user is not None
    assert saved_user.full_name == "Finance Admin"
    assert saved_membership is not None
    assert saved_membership.organization.slug == "acme-finance"
    assert saved_membership.role == "owner"


def test_duplicate_membership_is_rejected(session: Session) -> None:
    organization = Organization(name="Acme", slug="acme")
    user = User(email="admin@example.com", full_name="Admin")
    session.add_all(
        [
            Membership(organization=organization, user=user, role="owner"),
            Membership(organization=organization, user=user, role="member"),
        ]
    )

    with pytest.raises(IntegrityError):
        session.commit()


def test_invalid_membership_role_is_rejected(session: Session) -> None:
    organization = Organization(name="Acme", slug="acme")
    user = User(email="admin@example.com", full_name="Admin")
    session.add(Membership(organization=organization, user=user, role="superuser"))

    with pytest.raises(IntegrityError):
        session.commit()


def test_case_insensitive_duplicate_email_is_rejected(session: Session) -> None:
    session.add_all(
        [
            User(email="owner@example.com", full_name="Owner One"),
            User(email="OWNER@example.com", full_name="Owner Two"),
        ]
    )

    with pytest.raises(IntegrityError):
        session.commit()

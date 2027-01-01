"""Authentication and organization membership services."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ledgerlink.models import AuthSession, Membership, Organization, User
from ledgerlink.security import (
    create_session_token,
    hash_password,
    hash_session_token,
    verify_password,
)

SESSION_TTL = timedelta(hours=12)


class AuthenticationError(Exception):
    """Raised when credentials or session tokens are invalid."""


class RegistrationConflict(Exception):
    """Raised when a registration conflicts with existing identity data."""


def register_user(
    db: Session,
    *,
    organization_name: str,
    organization_slug: str,
    full_name: str,
    email: str,
    password: str,
) -> tuple[User, Organization]:
    """Create a user, their organization, and owner membership atomically."""
    if not full_name.strip() or not organization_name.strip():
        raise ValueError("Names must not be blank")

    organization = Organization(name=organization_name.strip(), slug=organization_slug)
    user = User(
        email=email.strip().lower(),
        full_name=full_name.strip(),
        password_hash=hash_password(password),
    )
    try:
        db.add_all([organization, user])
        db.flush()
        db.add(Membership(organization=organization, user=user, role="owner"))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise RegistrationConflict("Email or organization slug is already registered") from exc

    db.refresh(user)
    db.refresh(organization)
    return user, organization


def issue_session(db: Session, *, email: str, password: str) -> tuple[str, datetime, User]:
    """Verify credentials and persist only a hash of the bearer token."""
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    if (
        user is None
        or user.password_hash is None
        or not verify_password(password, user.password_hash)
    ):
        raise AuthenticationError("Invalid email or password")

    token = create_session_token()
    expires_at = datetime.now(UTC) + SESSION_TTL
    db.add(
        AuthSession(
            user_id=user.id,
            token_hash=hash_session_token(token),
            expires_at=expires_at,
        )
    )
    db.commit()
    return token, expires_at, user


def resolve_session(db: Session, token: str) -> User:
    """Resolve a valid, non-revoked, unexpired bearer token."""
    now = datetime.now(UTC)
    session = db.scalar(
        select(AuthSession).where(
            AuthSession.token_hash == hash_session_token(token),
            AuthSession.revoked_at.is_(None),
            AuthSession.expires_at > now,
        )
    )
    if session is None:
        raise AuthenticationError("Invalid or expired session")

    user = db.get(User, session.user_id)
    if user is None:
        raise AuthenticationError("Invalid or expired session")
    return user


def revoke_session(db: Session, token: str) -> None:
    """Revoke a bearer token if it exists."""
    session = db.scalar(
        select(AuthSession).where(AuthSession.token_hash == hash_session_token(token))
    )
    if session is not None and session.revoked_at is None:
        session.revoked_at = datetime.now(UTC)
        db.commit()


def get_membership(db: Session, *, user_id: UUID, organization_id: UUID) -> Membership | None:
    """Return the user's membership in exactly the requested organization."""
    return db.scalar(
        select(Membership).where(
            Membership.user_id == user_id,
            Membership.organization_id == organization_id,
        )
    )

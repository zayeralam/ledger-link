"""Registration, login, logout, and authenticated identity routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from ledgerlink.api.dependencies import get_current_user, oauth2_scheme
from ledgerlink.database.session import get_db
from ledgerlink.models import User
from ledgerlink.schemas.auth import (
    LoginRequest,
    OrganizationResponse,
    RegisterRequest,
    RegistrationResponse,
    SessionResponse,
    UserResponse,
)
from ledgerlink.services.auth import (
    AuthenticationError,
    RegistrationConflict,
    issue_session,
    register_user,
    revoke_session,
)

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=RegistrationResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest, db: Annotated[Session, Depends(get_db)]
) -> RegistrationResponse:
    """Register a user and create their first organization."""
    try:
        user, organization = register_user(
            db,
            organization_name=payload.organization_name,
            organization_slug=payload.organization_slug,
            full_name=payload.full_name,
            email=str(payload.email),
            password=payload.password.get_secret_value(),
        )
    except RegistrationConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return RegistrationResponse(
        user=UserResponse.model_validate(user),
        organization=OrganizationResponse.model_validate(organization),
    )


@router.post("/login", response_model=SessionResponse)
def login(payload: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> SessionResponse:
    """Verify credentials and issue a 12-hour opaque bearer token."""
    try:
        token, expires_at, _user = issue_session(
            db,
            email=str(payload.email),
            password=payload.password.get_secret_value(),
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    return SessionResponse(access_token=token, expires_at=expires_at)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    """Revoke the current bearer token."""
    revoke_session(db, token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserResponse)
def me(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """Return the authenticated user's public profile."""
    return current_user

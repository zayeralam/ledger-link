"""Authentication API schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr


class RegisterRequest(BaseModel):
    """Create a user and their first organization."""

    organization_name: str = Field(min_length=1, max_length=200)
    organization_slug: str = Field(
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=2, max_length=100
    )
    full_name: str = Field(min_length=1, max_length=200)
    email: EmailStr
    password: SecretStr = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    """Authenticate an existing user."""

    email: EmailStr
    password: SecretStr = Field(min_length=1, max_length=128)


class SessionResponse(BaseModel):
    """Bearer token response."""

    access_token: str
    token_type: str = "bearer"
    expires_at: datetime


class UserResponse(BaseModel):
    """Public user identity."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    full_name: str


class MembershipResponse(BaseModel):
    """Organization membership visible to its authenticated user."""

    organization_id: UUID
    organization_name: str
    organization_slug: str
    role: str


class OrganizationResponse(BaseModel):
    """Public organization identity."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str


class RegistrationResponse(BaseModel):
    """New user and organization created by registration."""

    user: UserResponse
    organization: OrganizationResponse

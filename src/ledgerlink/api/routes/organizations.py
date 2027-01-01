"""Organization-scoped identity endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ledgerlink.api.dependencies import get_current_user, get_db, require_organization_membership
from ledgerlink.models import Membership, User
from ledgerlink.schemas.auth import MembershipResponse

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("/{organization_id}/membership", response_model=MembershipResponse)
def read_membership(
    organization_id: UUID,
    membership: Annotated[Membership, Depends(require_organization_membership)],
    db: Annotated[Session, Depends(get_db)],
) -> MembershipResponse:
    """Return membership details only to a user belonging to that organization."""
    return MembershipResponse(
        organization_id=membership.organization_id,
        organization_name=membership.organization.name,
        organization_slug=membership.organization.slug,
        role=membership.role,
    )

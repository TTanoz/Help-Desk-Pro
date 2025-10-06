from typing import Annotated, Literal
from datetime import datetime

from fastapi import APIRouter, Depends, Query, Response, status as FAstatus, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, require_role
from app.core.rbac import require_ticket_access
from app.models.enums import Priority, Status, Roles
from app.models.user import User
from app.schemas.ticket import (
    TicketCreate,
    TicketRead,
    TicketUpdate,
    TicketAssign,
    TicketTransition,
)
from app.schemas.common import ListResponse
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["Tickets"])

@router.get("/", response_model=ListResponse[TicketRead])
def list_tickets(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: Status | None = Query(None),
    priority: Priority | None = Query(None),
    assigned_to: int | None = Query(None),
    created_by: int | None = Query(None),
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
    q: str | None = Query(None, description="Filter by title (icontains)"),
    sort_by: Literal["id", "title", "created_at", "updated_at", "priority", "status"] = Query("created_at"),
    sort_dir: Literal["asc", "desc"] = Query("desc"),
):
    no_owner_filter = (created_by is None and assigned_to is None)

    if current_user.role == Roles.customer:
        if created_by is not None and created_by != current_user.id:
            raise HTTPException(
                status_code=FAstatus.HTTP_403_FORBIDDEN,
                detail="Customers can only view their own tickets."
            )
        created_by = current_user.id
        assigned_to = None

    elif current_user.role == Roles.agent:
        if assigned_to is None and created_by is None:
            assigned_to = current_user.id

    elif current_user.role == Roles.admin:
        if no_owner_filter:
            created_by = current_user.id

    return TicketService.list_tickets(
        db,
        skip=skip,
        limit=limit,
        status=status,
        priority=priority,
        assigned_to=assigned_to,
        created_by=created_by,
        date_from=date_from,
        date_to=date_to,
        q=q,
        sort_by=sort_by,
        sort_dir=sort_dir,
        with_comment_counts=True,
    )


@router.post("/", response_model=TicketRead, status_code=FAstatus.HTTP_201_CREATED)
def create_ticket(
    ticket_in: TicketCreate,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    t = TicketService.create_ticket(
        db,
        current_user=current_user,
        title=ticket_in.title,
        description=ticket_in.description,
        priority=ticket_in.priority,
        assigned_to=None,
    )
    response.headers["Location"] = f"/tickets/{t.id}"
    return t


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(
    ticket: Annotated[object, Depends(require_ticket_access("read"))],
):
    return ticket

@router.patch("/{ticket_id}", response_model=TicketRead)
def update_ticket_fields(
    ticket_id: int,
    body: TicketUpdate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[object, Depends(require_ticket_access("read"))],
):

    return TicketService.update_fields(
        db,
        ticket_id=ticket_id,
        title=body.title,
        description=body.description,
        priority=body.priority,
    )

@router.post("/{ticket_id}/assign", response_model=TicketRead, dependencies=[Depends(require_role("admin", "agent"))])
def assign_ticket(
    ticket_id: int,
    body: TicketAssign,
    db: Annotated[Session, Depends(get_db)],
    _ticket: Annotated[object, Depends(require_ticket_access("assign"))],
):
    from app.repositories.user_repo import UserRepository
    return TicketService.assign_ticket(
        db,
        ticket_id=ticket_id,
        assigned_to=body.assigned_to,
        get_user_by_id=UserRepository.get,
    )


@router.post("/{ticket_id}/transition", response_model=TicketRead, dependencies=[Depends(require_role("admin", "agent"))])
def transition_ticket(
    ticket_id: int,
    body: TicketTransition,
    db: Annotated[Session, Depends(get_db)],
    _ticket: Annotated[object, Depends(require_ticket_access("transition"))],
):
    return TicketService.transition_ticket(
        db,
        ticket_id=ticket_id,
        next_status=body.next_status,
    )

@router.delete("/{ticket_id}", status_code=FAstatus.HTTP_204_NO_CONTENT, dependencies=[Depends(require_role("admin"))])
def delete_ticket(
    ticket_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    TicketService.delete_ticket(db, ticket_id=ticket_id)
    return Response(status_code=FAstatus.HTTP_204_NO_CONTENT)

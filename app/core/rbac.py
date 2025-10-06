from typing import Literal, Annotated
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.models.ticket import Ticket
from app.models.enums import Roles
from app.deps import get_current_user

Action = Literal["read", "comment", "assign", "transition", "close"]


def get_ticket_or_404(db: Session, ticket_id: int) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return ticket


def can_user_access_ticket(user: User, ticket: Ticket, action: Action) -> bool:
    if user.role == Roles.admin:
        return True

    is_creator = ticket.created_by == user.id
    is_assigned = (ticket.assigned_to == user.id)

    if action in ("read", "comment"):
        if user.role == Roles.customer:
            return is_creator
        if user.role == Roles.agent:
            return is_assigned or is_creator
        return False

    if action == "assign":
        return user.role in (Roles.admin, Roles.agent)

    if action in ("transition", "close"):
        if user.role == Roles.agent:
            return is_assigned
        return False

    return False


def require_ticket_access(action: Action):
    def wrapper(
        ticket_id: int,
        db: Annotated[Session, Depends(get_db)],
        current_user: Annotated[User, Depends(get_current_user)],
    ) -> Ticket:
        ticket = get_ticket_or_404(db, ticket_id)
        if not can_user_access_ticket(current_user, ticket, action):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden for this ticket/action")
        return ticket

    return wrapper

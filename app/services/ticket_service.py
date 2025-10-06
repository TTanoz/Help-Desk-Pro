from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.user import User
from app.models.enums import Status, Priority, Roles
from app.repositories.ticket_repo import TicketRepository as Repo



ALLOWED_TRANSITIONS: dict[Status, set[Status]] = {
    Status.open: {Status.in_progress},
    Status.in_progress: {Status.resolved},
    Status.resolved: {Status.closed, Status.in_progress},
    Status.closed: set(),
}


class TicketService:
    @staticmethod
    def create_ticket(
        db: Session,
        *,
        current_user: User,
        title: str,
        description: str,
        priority: Priority,
        assigned_to: int | None = None,
    ) -> Ticket:
        if current_user.role == Roles.customer:
            assigned_to = None

        t = Repo.create(
            db,
            title=title,
            description=description,
            priority=priority,
            created_by=current_user.id,
            assigned_to=assigned_to,
            status=Status.open,
        )
        Repo.touch(db, t)
        db.commit()
        db.refresh(t)
        return t

    @staticmethod
    def get_ticket(db: Session, ticket_id: int) -> Ticket:
        t = Repo.get(db, ticket_id)
        if not t:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        return t

    @staticmethod
    def list_tickets(
        db: Session,
        *,
        skip: int = 0,
        limit: int = 50,
        status: Status | None = None,
        priority: Priority | None = None,
        assigned_to: int | None = None,
        created_by: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        q: str | None = None,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
        with_comment_counts: bool = True,
    ) -> dict:
        items, total = Repo.list(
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
        )

        if with_comment_counts and items:
            id_map = [t.id for t in items]
            counts = Repo.comments_count_map(db, id_map)
            for t in items:
                setattr(t, "comments_count", counts.get(t.id, 0))

        return {"items": items, "total": total, "skip": skip, "limit": limit}

    @staticmethod
    def update_fields(
        db: Session,
        *,
        ticket_id: int,
        title: str | None = None,
        description: str | None = None,
        priority: Priority | None = None,
    ) -> Ticket:
        t = TicketService.get_ticket(db, ticket_id)
        Repo.update_fields(db, t, title=title, description=description, priority=priority)
        Repo.touch(db, t)
        db.commit()
        db.refresh(t)
        return t

    @staticmethod
    def assign_ticket(
        db: Session,
        *,
        ticket_id: int,
        assigned_to: int | None,
        get_user_by_id,
    ) -> Ticket:
        t = TicketService.get_ticket(db, ticket_id)

        if assigned_to is not None:
            assignee = get_user_by_id(db, assigned_to)
            if not assignee:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignee not found")
            if assignee.role != Roles.agent:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Assignee must be an agent")

        Repo.assign(db, t, assigned_to=assigned_to)
        Repo.touch(db, t)
        db.commit()
        db.refresh(t)
        return t

    @staticmethod
    def transition_ticket(
        db: Session,
        *,
        ticket_id: int,
        next_status: Status,
    ) -> Ticket:
        t = TicketService.get_ticket(db, ticket_id)

        allowed = ALLOWED_TRANSITIONS.get(t.status, set())
        if next_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Illegal transition {t.status} -> {next_status}",
            )

        Repo.transition(db, t, status=next_status)
        Repo.touch(db, t)
        db.commit()
        db.refresh(t)
        return t

    @staticmethod
    def delete_ticket(db: Session, *, ticket_id: int) -> None:
        t = TicketService.get_ticket(db, ticket_id)
        Repo.delete(db, t)
        db.commit()

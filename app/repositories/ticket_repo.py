from typing import Literal, Sequence, Tuple, Iterable
from datetime import datetime

from sqlalchemy import select, func, asc, desc, and_
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.comment import Comment
from app.models.enums import Status, Priority


SortBy = Literal["id", "title", "created_at", "updated_at", "priority", "status"]
SortDir = Literal["asc", "desc"]


class TicketRepository:
    @staticmethod
    def get(db: Session, ticket_id: int) -> Ticket | None:
        return db.get(Ticket, ticket_id)

    @staticmethod
    def list(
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
        sort_by: SortBy = "created_at",
        sort_dir: SortDir = "desc",
    ) -> Tuple[Sequence[Ticket], int]:
        stmt = select(Ticket)
        cnt = select(func.count(Ticket.id))

        conds = []

        if status:
            conds.append(Ticket.status == status)
        if priority:
            conds.append(Ticket.priority == priority)
        if assigned_to is not None:
            conds.append(Ticket.assigned_to == assigned_to)
        if created_by is not None:
            conds.append(Ticket.created_by == created_by)
        if date_from:
            conds.append(Ticket.created_at >= date_from)
        if date_to:
            conds.append(Ticket.created_at < date_to)
        if q:
            like = f"%{q}%"
            conds.append(Ticket.title.ilike(like))

        if conds:
            stmt = stmt.where(and_(*conds))
            cnt = cnt.where(and_(*conds))

        order_col = {
            "id": Ticket.id,
            "title": Ticket.title,
            "created_at": Ticket.created_at,
            "updated_at": Ticket.updated_at,
            "priority": Ticket.priority,
            "status": Ticket.status,
        }[sort_by]
        order_fn = asc if sort_dir == "asc" else desc
        stmt = stmt.order_by(order_fn(order_col))

        stmt = stmt.offset(skip).limit(limit)

        items = db.execute(stmt).scalars().all()
        total = int(db.execute(cnt).scalar_one())
        return items, total

    @staticmethod
    def comments_count_map(db: Session, ticket_ids: Iterable[int]) -> dict[int, int]:

        if not ticket_ids:
            return {}
        sub = (
            select(Comment.ticket_id, func.count(Comment.id))
            .where(Comment.ticket_id.in_(list(ticket_ids)))
            .group_by(Comment.ticket_id)
        )
        rows = db.execute(sub).all()
        return {tid: int(c) for (tid, c) in rows}

    @staticmethod
    def create(
        db: Session,
        *,
        title: str,
        description: str,
        priority: Priority,
        created_by: int,
        assigned_to: int | None = None,
        status: Status = Status.open,
    ) -> Ticket:
        t = Ticket(
            title=title,
            description=description,
            priority=priority,
            created_by=created_by,
            assigned_to=assigned_to,
            status=status,
        )
        db.add(t)
        db.flush()
        return t

    @staticmethod
    def update_fields(
        db: Session,
        ticket: Ticket,
        *,
        title: str | None = None,
        description: str | None = None,
        priority: Priority | None = None,
    ) -> Ticket:
        if title is not None:
            ticket.title = title
        if description is not None:
            ticket.description = description
        if priority is not None:
            ticket.priority = priority
        db.flush()
        return ticket

    @staticmethod
    def assign(db: Session, ticket: Ticket, *, assigned_to: int | None) -> Ticket:
        ticket.assigned_to = assigned_to
        db.flush()
        return ticket

    @staticmethod
    def transition(db: Session, ticket: Ticket, *, status: Status) -> Ticket:
        ticket.status = status
        db.flush()
        return ticket

    @staticmethod
    def touch(db: Session, ticket: Ticket, *, when: datetime | None = None) -> Ticket:
        ticket.updated_at = (when or func.now())
        db.flush()
        return ticket

    @staticmethod
    def delete(db: Session, ticket: Ticket) -> None:
        db.delete(ticket)
        db.flush()
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.ticket import Ticket
from app.models.enums import Roles
from app.repositories.comment_repo import CommentRepository as Repo


class CommentService:
    @staticmethod
    def list_for_ticket(
        db: Session,
        *,
        ticket_id: int,
        skip: int = 0,
        limit: int = 50,
        sort_dir: str = "asc",
    ) -> dict:
        ticket = db.get(Ticket, ticket_id)
        if not ticket:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")

        items, total = Repo.list_by_ticket(
            db, ticket_id=ticket_id, skip=skip, limit=limit, sort_dir=("asc" if sort_dir == "asc" else "desc")
        )
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    @staticmethod
    def add_comment(
        db: Session,
        *,
        current_user: User,
        ticket_id: int,
        message: str,
    ):
        ticket = db.get(Ticket, ticket_id)
        if not ticket:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")

        if current_user.role == Roles.customer and ticket.created_by != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden for this ticket")

        c = Repo.create(db, ticket_id=ticket_id, user_id=current_user.id, message=str(message).strip())
        db.commit()
        db.refresh(c)
        return c

    @staticmethod
    def delete_comment(
        db: Session,
        *,
        current_user: User,
        comment_id: int,
    ) -> None:
        c = Repo.get(db, comment_id)
        if not c:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
        if not (current_user.role == Roles.admin or c.user_id == current_user.id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admin or comment owner can delete")

        Repo.delete(db, c)
        db.commit()
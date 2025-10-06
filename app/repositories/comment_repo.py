from typing import Sequence, Tuple, Literal
from sqlalchemy import select, func, asc, desc
from sqlalchemy.orm import Session

from app.models.comment import Comment


SortDir = Literal["asc", "desc"]


class CommentRepository:
    @staticmethod
    def get(db: Session, comment_id: int) -> Comment | None:
        return db.get(Comment, comment_id)

    @staticmethod
    def list_by_ticket(
        db: Session,
        *,
        ticket_id: int,
        skip: int = 0,
        limit: int = 50,
        sort_dir: SortDir = "asc",
    ) -> Tuple[Sequence[Comment], int]:
        stmt = select(Comment).where(Comment.ticket_id == ticket_id)
        cnt = select(func.count(Comment.id)).where(Comment.ticket_id == ticket_id)

        order_fn = asc if sort_dir == "asc" else desc
        stmt = stmt.order_by(order_fn(Comment.created_at)).offset(skip).limit(limit)

        items = db.execute(stmt).scalars().all()
        total = int(db.execute(cnt).scalar_one())
        return items, total

    @staticmethod
    def create(db: Session, *, ticket_id: int, user_id: int, message: str) -> Comment:
        c = Comment(ticket_id=ticket_id, user_id=user_id, message=message)
        db.add(c)
        db.flush()
        return c

    @staticmethod
    def delete(db: Session, comment: Comment) -> None:
        db.delete(comment)
        db.flush()

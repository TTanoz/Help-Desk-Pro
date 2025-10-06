from typing import Sequence, Tuple, Literal
from sqlalchemy import select, func, asc, desc
from sqlalchemy.orm import Session

from app.models.attachment import Attachment

SortDir = Literal["asc", "desc"]


class AttachmentRepository:
    @staticmethod
    def get(db: Session, attachment_id: int) -> Attachment | None:
        return db.get(Attachment, attachment_id)

    @staticmethod
    def list_by_ticket(
        db: Session,
        *,
        ticket_id: int,
        skip: int = 0,
        limit: int = 50,
        sort_dir: SortDir = "asc",
    ) -> Tuple[Sequence[Attachment], int]:
        stmt = select(Attachment).where(Attachment.ticket_id == ticket_id)
        cnt = select(func.count(Attachment.id)).where(Attachment.ticket_id == ticket_id)

        order_fn = asc if sort_dir == "asc" else desc
        stmt = stmt.order_by(order_fn(Attachment.uploaded_at)).offset(skip).limit(limit)

        items = db.execute(stmt).scalars().all()
        total = int(db.execute(cnt).scalar_one())
        return items, total

    @staticmethod
    def create(
        db: Session,
        *,
        ticket_id: int,
        uploaded_by: int,
        file_name: str,
        url: str,
    ) -> Attachment:
        a = Attachment(
            ticket_id=ticket_id,
            uploaded_by=uploaded_by,
            file_name=file_name.strip(),
            url=url.strip(),
        )
        db.add(a)
        db.flush()
        return a

    @staticmethod
    def delete(db: Session, attachment: Attachment) -> None:
        db.delete(attachment)
        db.flush()
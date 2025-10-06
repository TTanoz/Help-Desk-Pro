from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user
from app.core.rbac import require_ticket_access
from app.models.user import User

from app.models.ticket import Ticket
from app.repositories.attachment_repo import AttachmentRepository
from app.schemas.attachment import AttachmentCreate, AttachmentRead
from app.schemas.common import ListResponse

router = APIRouter(prefix="/tickets/{ticket_id}/attachments", tags=["Attachments"])


@router.get("/", response_model=ListResponse[AttachmentRead])
def list_attachments(
    ticket_id: int,
    db: Annotated[Session, Depends(get_db)],
    _ticket: Annotated[Ticket, Depends(require_ticket_access("read"))],
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    sort_dir: str = Query("asc", pattern="^(asc|desc)$"),
):
    items, total = AttachmentRepository.list_by_ticket(
        db,
        ticket_id=ticket_id,
        skip=skip,
        limit=limit,
        sort_dir=("asc" if sort_dir == "asc" else "desc"),
    )
    return {"items": items, "total": total, "skip": skip, "limit": limit}


@router.post("/", response_model=AttachmentRead, status_code=status.HTTP_201_CREATED)
def add_attachment(
    ticket_id: int,
    body: AttachmentCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    _ticket: Annotated[Ticket, Depends(require_ticket_access("comment"))],
):

    a = AttachmentRepository.create(
        db,
        ticket_id=ticket_id,
        uploaded_by=current_user.id,
        file_name=body.file_name.strip(),
        url=body.url.strip(),
    )
    db.commit()
    db.refresh(a)
    return a
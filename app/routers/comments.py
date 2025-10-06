from typing import Annotated
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user
from app.core.rbac import require_ticket_access
from app.models.user import User
from app.services.comment_service import CommentService
from app.schemas.comment import CommentCreate, CommentRead
from app.schemas.common import ListResponse

router = APIRouter(prefix="/tickets/{ticket_id}/comments", tags=["Comments"])

@router.get("/", response_model=ListResponse[CommentRead])
def list_comments(
    ticket_id: int,
    db: Annotated[Session, Depends(get_db)],
    _ticket: Annotated[object, Depends(require_ticket_access("read"))],
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    sort_dir: str = Query("asc", pattern="^(asc|desc)$"),
):
    return CommentService.list_for_ticket(
        db,
        ticket_id=ticket_id,
        skip=skip,
        limit=limit,
        sort_dir=sort_dir,
    )


@router.post("/", response_model=CommentRead, status_code=status.HTTP_201_CREATED)
def add_comment(
    ticket_id: int,
    body: CommentCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    _ticket: Annotated[object, Depends(require_ticket_access("comment"))],
):

    return CommentService.add_comment(
        db,
        current_user=current_user,
        ticket_id=ticket_id,
        message=body.message,
    )


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    ticket_id: int,
    comment_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    CommentService.delete_comment(
        db,
        current_user=current_user,
        comment_id=comment_id,
    )
    return {"detail": "Comment deleted successfully"}

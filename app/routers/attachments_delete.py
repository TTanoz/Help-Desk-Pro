from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user, require_role
from app.models.user import User
from app.repositories.attachment_repo import AttachmentRepository
from app.models.enums import Roles

del_router = APIRouter(prefix="/attachments", tags=["Attachments"])

@del_router.delete("/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attachment(
    attachment_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    a = AttachmentRepository.get(db, attachment_id)
    if not a:
        raise HTTPException(status_code=404, detail="Attachment not found")
    if current_user.role != Roles.admin:

        from app.core.rbac import can_user_access_ticket

        if not can_user_access_ticket(db, current_user, a.ticket_id, action="read"):
            raise HTTPException(status_code=403, detail="Forbidden to delete this attachment")

    AttachmentRepository.delete(db, a)
    db.commit()
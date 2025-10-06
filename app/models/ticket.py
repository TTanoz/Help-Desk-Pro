from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func, String, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import Priority, Status

class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(35), unique=True, index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", server_default="", index=True)
    status: Mapped[Status] = mapped_column(SAEnum(Status, name= "ticket_status", validate_strings = True), nullable=False, server_default=Status.open.value)
    priority: Mapped[Priority] = mapped_column(SAEnum(Priority, name= "ticket_priority", validate_strings = True), nullable=False, server_default=Priority.medium.value)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    assigned_to: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    creator = relationship(
        "User",
        back_populates="tickets_created",
        foreign_keys=[created_by],
        passive_deletes=True,
    )
    assignee = relationship(
        "User",
        back_populates="tickets_assigned",
        foreign_keys=[assigned_to],
        passive_deletes=True,
    )

    comments = relationship(
        "Comment",
        back_populates="ticket",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    attachments = relationship(
    "Attachment",
    back_populates="ticket",
    cascade="all, delete-orphan",
    passive_deletes=True,
)
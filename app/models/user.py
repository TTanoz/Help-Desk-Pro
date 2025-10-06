from datetime import datetime

from sqlalchemy import String, DateTime, func, Enum as SAEnum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import Roles

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(20),unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[Roles] = mapped_column(SAEnum(Roles, name= "user_roles", validate_strings = True), nullable=False, server_default=Roles.agent.value)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    must_change_password: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="0")

    tickets_created = relationship(
        "Ticket",
        back_populates="creator",
        foreign_keys="Ticket.created_by",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    tickets_assigned = relationship(
        "Ticket",
        back_populates="assignee",
        foreign_keys="Ticket.assigned_to",
        passive_deletes=True,
    )

    comments = relationship(
        "Comment",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    attachments_uploaded = relationship(
    "Attachment",
    back_populates="uploader",
    cascade="all, delete-orphan",
    passive_deletes=True,
)
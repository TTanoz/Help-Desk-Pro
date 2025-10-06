from datetime import datetime

from sqlalchemy import String, Integer, DateTime, func, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    correlation_id: Mapped[str | None] = mapped_column(String(64), index=True)

    user_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    ua: Mapped[str | None] = mapped_column(String(512), nullable=True)

    method: Mapped[str] = mapped_column(String(8), index=True)
    path: Mapped[str] = mapped_column(String(512), index=True)
    status: Mapped[int] = mapped_column(Integer, index=True)

    duration_ms: Mapped[float] = mapped_column()
    request_body: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    response_body: Mapped[dict | str | None] = mapped_column(JSONB, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    __table_args__ = (
        Index("ix_audit_logs_path_created", "path", "created_at"),
        Index("ix_audit_logs_user_created", "user_id", "created_at"),
    )